"""Ilustración original al estilo shōnen de espadas: presión espiritual, corte y 卍解."""
import math, random, sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import figura


def dibujar(c, destino):
    S = 3
    W, H = 600, 1020
    rgb = lambda h, a=255: (*bytes.fromhex(h[1:]), a)
    ac, papel = c["acento"], c["texto"]
    tinta = (12, 10, 14, 255)
    az = random.Random(13)
    P = lambda pts: [(x * S, y * S) for x, y in pts]

    marco = [(22, 34), (578, 8), (590, 990), (10, 1012)]
    destino.parent.mkdir(parents=True, exist_ok=True)
    im = Image.new("RGBA", (W * S, H * S), rgb(papel))
    d = ImageDraw.Draw(im)

    # líneas de concentración
    cx, cy = 300, 560
    for i in range(150):
        a = i / 150 * math.tau + az.uniform(-.015, .015)
        ini, ancho = az.uniform(260, 420), az.uniform(.004, .016)
        d.polygon(P([(cx + math.cos(a) * ini, cy + math.sin(a) * ini * 1.5),
                     (cx + math.cos(a - ancho) * 900, cy + math.sin(a - ancho) * 900),
                     (cx + math.cos(a + ancho) * 900, cy + math.sin(a + ancho) * 900)]), fill=tinta)

    # presión espiritual: lenguas de fuego (negro, acento, papel)
    def aura(escala, color):
        base = 912
        esc = lambda x, y: (300 + (x - 300) * escala, base - (base - y) * escala)
        def curva(p0, p1, p2, n=18):
            return [tuple((1 - t) ** 2 * p0[i] + 2 * (1 - t) * t * p1[i] + t * t * p2[i] for i in (0, 1))
                    for t in (k / n for k in range(n + 1))]
        # cada lengua de fuego: punta, punto de control de subida y de bajada, valle siguiente
        lenguas = [((62, 610), (60, 800), (150, 720), (150, 690)), ((88, 380), (175, 590), (110, 490), (182, 470)),
                   ((168, 190), (130, 380), (235, 300), (250, 330)), ((318, 70), (225, 260), (315, 190), (355, 300)),
                   ((452, 205), (380, 250), (400, 300), (422, 440)), ((532, 350), (455, 420), (520, 470), (452, 560)),
                   ((548, 630), (540, 500), (455, 700), (470, 760))]
        pts, actual = [], (118, base)
        for punta, sube, baja, valle in lenguas:
            pts += curva(actual, sube, punta) + curva(punta, baja, valle)
            actual = valle
        pts += curva(actual, (520, 830), (478, base))
        d.polygon(P([esc(*p) for p in pts]), fill=color)
    aura(1.16, tinta)
    aura(1.02, rgb(ac))
    aura(.72, rgb(papel))

    # corte diagonal
    d.polygon(P([(-10, 772), (610, 262), (610, 272), (-10, 800)]), fill=rgb(ac))
    d.polygon(P([(-10, 778), (610, 263), (-10, 792)]), fill=(255, 255, 255, 255))

    # el ronin (mismo dibujo que la animación)
    tmp = destino.with_suffix(".figura.png")
    figura.png(tmp, W * S, ac, papel, corre=42)          # que la cara no pise el título
    with Image.open(tmp) as f:
        im.alpha_composite(f.convert("RGBA"))
    tmp.unlink()
    d = ImageDraw.Draw(im)

    # ascuas
    for _ in range(70):
        x, y, r = az.uniform(30, 570), az.uniform(60, 860), az.uniform(2, 7)
        d.polygon(P([(x, y - r * 2), (x + r * .7, y), (x, y + r), (x - r * .7, y)]), fill=rgb(ac) if az.random() < .5 else tinta)

    # título en pincel
    pincel = ImageFont.truetype(str(AQUI / "fuentes/pincel.ttf"), 168 * S)
    for i, letra in enumerate("卍解"):
        d.text((112 * S, (138 + i * 166) * S), letra, font=pincel, fill=tinta, anchor="mm",
               stroke_width=8 * S, stroke_fill=rgb(papel))
    d.rectangle([x * S for x in (486, 56, 546, 116)], fill=rgb(ac), outline=tinta, width=3 * S)
    d.text((516 * S, 84 * S), "刃", font=ImageFont.truetype(str(AQUI / "fuentes/pincel.ttf"), 44 * S), fill=tinta, anchor="mm")

    # viñeta: recorte irregular con borde de tinta
    mascara = Image.new("L", im.size, 0)
    ImageDraw.Draw(mascara).polygon(P(marco), fill=255)
    salida = Image.new("RGBA", im.size, (0, 0, 0, 0))
    salida.paste(im, (0, 0), mascara)
    o = ImageDraw.Draw(salida)
    o.line(P(marco + marco[:2]), fill=tinta, width=9 * S, joint="curve")
    o.line(P(marco + marco[:2]), fill=rgb(ac), width=3 * S, joint="curve")
    destino.parent.mkdir(parents=True, exist_ok=True)
    salida.resize((W, H), Image.LANCZOS).save(destino)
