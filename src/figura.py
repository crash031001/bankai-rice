"""El ronin de la versión principal como SVG de 600x1020 (silueta en siluetas/ronin.json; ver docs/GUIA-SILUETAS.md).
Lo usan la ilustración de la terminal y la animación, así siempre son el mismo."""
import json, math, random, subprocess
from pathlib import Path

TINTA = "#0a080b"
SITIO = "translate(157 206) scale(1.5)"      # las sandalias pisan el suelo en y ≈ 890


def _suelo(A, P, T):
    """Loma con hierba susuki doblada por el mismo viento que mueve la ropa."""
    az = random.Random(12)
    alto = lambda x: 893 + 125 * (1 - math.exp(-((x - 300) / 640) ** 2)) + 5 * math.sin(x / 61) * min(1, abs(x - 300) / 160)
    s = ['<path d="M-800 1020 ' + " ".join(f"L{x} {alto(x):.1f}" for x in range(-800, 1401, 12)) + f' L1400 1020 Z" fill="{T}"/>',
         '<path d="M' + " L".join(f"{x} {alto(x) + 1:.1f}" for x in range(-800, 1401, 12)) + f'" fill="none" stroke="{A}" stroke-width="2" opacity=".55"/>']
    for i in range(230):
        x = az.uniform(-790, 1390)
        cerca = abs(x - 290) < 170
        h = az.uniform(10, 26) if cerca else az.uniform(30, 120) * (.6 + .4 * min(1, abs(x - 290) / 380))
        y, v, g = alto(x) + 5, h * az.uniform(.28, .62), 1 + h / 62
        px, py = x + v, y - h
        s.append(f'<path d="M{x - g:.1f} {y:.1f} Q{x + v * .18:.1f} {y - h * .62:.1f} {px:.1f} {py:.1f} Q{x + v * .3:.1f} {y - h * .55:.1f} {x + g:.1f} {y:.1f} Z" fill="{T}"/>')
        if h > 88:                               # la espiga: hebras finas que cuelgan a favor del viento
            for k in range(6):
                q = k / 6
                ex, ey, l = px - v * .42 * q, py + h * .30 * q, az.uniform(15, 27)
                s.append(f'<path d="M{ex:.1f} {ey:.1f} q{l * .5:.1f} {-l * .16:.1f} {l:.1f} {l * .30:.1f} q{-l * .55:.1f} {-l * .16:.1f} {-l * 1.05:.1f} {-l * .22:.1f}Z" fill="{T}"/>')
    return "".join(s)


def svg(acento="#e8919d", papel="#f4e8ea", roca=True, parte=None, ancho=600, corre=0):
    """parte: None (todo), "suelo", "pies", "cuerpo" (la ropa, que ondea) o "pelo". ancho: más de 600 añade aire a los lados. corre: mueve la figura."""
    capas = json.loads((Path(__file__).resolve().parent / "siluetas/ronin.json").read_text())["capas"]
    p = lambda n, color: f'<path fill-rule="evenodd" d="{capas[n]}" fill="{color}"/>'
    s = {"suelo": _suelo(acento, papel, TINTA) if roca else "",
         "pies": f'<g transform="{SITIO}">' + p("pies-papel", papel) + p("pies", TINTA) + "</g>",
         "cuerpo": f'<g transform="{SITIO}">' + p("cuerpo-papel", papel) + p("cuerpo", TINTA) + "</g>",
         "pelo": f'<g transform="{SITIO}">' + p("pelo", TINTA) + "</g>"}
    dentro = s[parte] if parte else "".join(s.values())
    x = (600 - ancho) / 2 - corre
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{ancho}" height="1020" viewBox="{x:g} 0 {ancho} 1020">{dentro}</svg>'


def halo(dibujo, destino, alto=420, radio=9):
    """La silueta difuminada de la que nace el aura (halo.frag usa solo su alfa)."""
    from PIL import Image, ImageFilter
    tmp = Path(destino).with_suffix(".tmp.png")
    try:
        subprocess.run(["rsvg-convert", "-h", str(alto), "-o", str(tmp)], input=dibujo.encode(), check=True)
        with Image.open(tmp) as im:
            a = im.convert("RGBA").getchannel("A").filter(ImageFilter.GaussianBlur(radio))
    finally:
        tmp.unlink(missing_ok=True)
    Image.merge("RGBA", (a, a, a, a)).save(destino)


def png(destino, ancho, acento, papel, corre=0):
    """Rasteriza a PNG (ancho en píxeles)."""
    subprocess.run(["rsvg-convert", "-w", str(ancho), "-o", str(destino)], input=svg(acento, papel, corre=corre).encode(), check=True)
