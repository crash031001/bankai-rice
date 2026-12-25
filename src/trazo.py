"""Piezas de la liberación mínima: el tajo de pincel, los pétalos y «Bankai» a pincel seco."""
import math, random
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

AQUI = Path(__file__).resolve().parent


def _rgb(h, a=255):
    return (*bytes.fromhex(h[1:]), a)


def tajo(destino, acento, papel):
    """Trazo horizontal de 2800x360: entra fino, carga en el último tercio y acaba en punta."""
    S = 2
    W, H = 2800 * S, 360 * S
    az = random.Random(12)

    def perfil(x):           # grosor relativo a lo largo del trazo
        return min(1, (x / .72) ** 1.6) if x < .72 else max(0, (1 - x) / .28) ** .7

    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(halo).polygon([(x / 100 * W, H / 2 - perfil(x / 100) * 60 * S) for x in range(101)] +
                                 [(x / 100 * W, H / 2 + perfil(x / 100) * 60 * S) for x in range(100, -1, -1)], fill=_rgb(acento, 190))
    im.alpha_composite(halo.filter(ImageFilter.GaussianBlur(24 * S)))
    d = ImageDraw.Draw(im)
    # cerdas del pincel: cada una empieza, se corta y acaba por su cuenta
    for _ in range(170):
        off = az.triangular(-1, 1, 0)
        a, b = az.uniform(0, .45) * abs(off), 1 - az.uniform(0, .25) * abs(off)
        fase, gros = az.uniform(0, 6.28), az.uniform(.8, 3.6) * S
        color = _rgb(acento, int(az.uniform(130, 255)))
        pts = []
        for i in range(141):
            x = a + (b - a) * i / 140
            y = H / 2 + off * perfil(x) * 52 * S + math.sin(x * 9 + fase) * 1.6 * S
            pts.append((x * W, y))
        d.line(pts, fill=color, width=max(1, int(gros)), joint="curve")
    # filo blanco
    for ancho, color in ((17, _rgb(papel)), (8, (255, 255, 255, 255))):
        d.polygon([(x / 200 * W, H / 2 - perfil(x / 200) * ancho * S) for x in range(201)] +
                  [(x / 200 * W, H / 2 + perfil(x / 200) * ancho * S) for x in range(200, -1, -1)], fill=color)
    # salpicaduras hacia la punta
    for _ in range(90):
        x = az.uniform(.45, .99)
        y = H / 2 + az.choice((-1, 1)) * (perfil(x) * 55 + az.expovariate(1 / 30)) * S
        r = az.uniform(1, 4.5) * S
        d.ellipse([x * W - r * 2.2, y - r * .7, x * W + r * 2.2, y + r * .7], fill=_rgb(acento, int(az.uniform(120, 240))))
    im.resize((W // S, H // S), Image.LANCZOS).save(destino)


def petalos(carpeta, acento, papel):
    """Tres pétalos de cerezo con su muesca."""
    for n, mezcla in enumerate((0, .35, .7)):
        a, p = bytes.fromhex(acento[1:]), bytes.fromhex(papel[1:])
        color = tuple(round(x + (y - x) * mezcla) for x, y in zip(a, p))
        S = 4
        L = 72 * S

        def forma(esc):
            pts = []
            for i in range(61):
                t = i / 60
                ancho = math.sin(math.pi * t) ** .8 * .40 * (0.55 + 0.45 * t)
                pts.append((t, ancho))
            arriba = [(x, -w) for x, w in pts]
            abajo = [(x, w) for x, w in reversed(pts)]
            borde = arriba + [(1.0, -.10), (.86, 0), (1.0, .10)] + abajo
            return [((.5 + (x - .5) * esc) * L, L / 2 + y * esc * L) for x, y in borde]

        cuerpo = Image.new("L", (L, L), 0)
        ImageDraw.Draw(cuerpo).polygon(forma(.92), fill=255)
        luz = Image.linear_gradient("L").rotate(90).resize((L, L))      # más claro hacia la punta
        claro = tuple(min(255, c + 45) for c in color)
        im = Image.composite(Image.new("RGB", (L, L), claro), Image.new("RGB", (L, L), color), luz).convert("RGBA")
        im.putalpha(cuerpo.filter(ImageFilter.GaussianBlur(S * .6)))
        im.resize((72, 72), Image.LANCZOS).save(Path(carpeta) / f"petalo-{n}.png")


def rotulo(destino, papel, texto="Bankai"):
    """«Bankai» escrito a pincel, con vetas de pincel seco y alguna gota."""
    fuente = ImageFont.truetype(str(AQUI / "fuentes/KaushanScript-Regular.ttf"), 300)
    x0, y0, x1, y1 = fuente.getbbox(texto)
    W, H = x1 - x0 + 120, y1 - y0 + 120
    mascara = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mascara).text((60 - x0, 60 - y0), texto, font=fuente, fill=255)
    az = random.Random(3)
    vetas = Image.new("L", (W, H), 255)
    v = ImageDraw.Draw(vetas)
    for _ in range(150):
        x, y, largo = az.uniform(-100, W), az.uniform(0, H), az.uniform(30, 170)
        v.line([(x, y), (x + largo, y - largo * .22)], fill=az.randint(0, 110), width=az.choice((1, 2, 2, 3)))
    mascara = ImageChops.multiply(mascara, vetas)
    d = ImageDraw.Draw(mascara)
    for _ in range(40):
        x, y, r = az.gauss(W * .86, W * .07), az.gauss(H * .7, H * .14), az.uniform(1, 5)
        d.ellipse([x - r, y - r, x + r, y + r], fill=az.randint(150, 255))
    im = Image.new("RGBA", (W, H), _rgb(papel, 0))
    im.putalpha(mascara)
    im.save(destino)


def crear(carpeta, acento, papel):
    tajo(Path(carpeta) / "trazo.png", acento, papel)
    petalos(carpeta, acento, papel)
    rotulo(Path(carpeta) / "rotulo.png", papel)
