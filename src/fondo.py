"""Fondos de bloqueo japoneses, dibujados con los colores del tema.
Son de 2560x1440 con el borde de arriba y de abajo de un solo color: así, en una pantalla
16:10 las franjas de relleno (de ese mismo color) no se notan y nada se deforma."""
import math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = Path(__file__).resolve().parent
W, H, S = 2560, 1440, 2
NOMBRES = ("luna", "enso", "sakura")


def _mezcla(a, b, t):
    x, y = bytes.fromhex(a[1:]), bytes.fromhex(b[1:])
    return "#" + "".join(f"{round(i + (j - i) * t):02x}" for i, j in zip(x, y))


def borde(c):
    """Color de los bordes superior e inferior (y del relleno del bloqueo)."""
    return _mezcla(c["fondo"], "#000000", .22)


class Lienzo:
    def __init__(self, color):
        self.im = Image.new("RGBA", (W * S, H * S), self.rgb(color))

    @staticmethod
    def rgb(h, a=255):
        return (*bytes.fromhex(h[1:]), a)

    def capa(self, pintar, desenfoque=0, reducir=1):
        """pintar(dibujo, k): k convierte coordenadas de 2560x1440 a la capa."""
        k = S / reducir
        t = Image.new("RGBA", (int(W * k), int(H * k)), (0, 0, 0, 0))
        pintar(ImageDraw.Draw(t), k)
        if desenfoque:
            t = t.filter(ImageFilter.GaussianBlur(desenfoque * k))
        if reducir != 1:
            t = t.resize(self.im.size, Image.BILINEAR)
        self.im.alpha_composite(t)

    def guardar(self, destino):
        destino.parent.mkdir(parents=True, exist_ok=True)
        self.im.convert("RGB").resize((W, H), Image.LANCZOS).save(destino)


def _sello(l, c, x, y, letra, lado=78):
    def pinta(d, k):
        d.rounded_rectangle([x * k, y * k, (x + lado) * k, (y + lado) * k], 7 * k, fill=l.rgb(c["acento"], 235))
        f = ImageFont.truetype(str(AQUI / "fuentes/ShipporiMincho-Regular.ttf"), int(lado * .68 * k))
        d.text(((x + lado / 2) * k, (y + lado / 2) * k), letra, font=f, fill=l.rgb(borde(c)), anchor="mm")
    l.capa(pinta)


def _ronin(c, l, x, pies, alto):
    """El ronin del tema, lejano, recortado contra la luna. x: su centro; pies: dónde pisa."""
    import io, subprocess
    import figura
    k = alto * S / 668                     # la figura mide 668 de sus 1020 unidades
    dibujo = figura.svg(c["acento"], _mezcla(c["acento"], c["texto"], .55), roca=False)
    png = subprocess.run(["rsvg-convert", "-h", str(round(1020 * k))], input=dibujo.encode(), capture_output=True, check=True).stdout
    with Image.open(io.BytesIO(png)) as f:
        f = f.convert("RGBA")
        l.im.alpha_composite(f, (round(x * S - 300 * k), round(pies * S - 890 * k)))


def luna(c, l):
    fondo, acento, papel = borde(c), c["acento"], c["texto"]
    cx, cy, r = 900, 520, 260
    l.capa(lambda d, k: d.ellipse([(cx - r - 60) * k, (cy - r - 60) * k, (cx + r + 60) * k, (cy + r + 60) * k], fill=l.rgb(acento, 70)), 90, 4)
    l.capa(lambda d, k: d.ellipse([(cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k], fill=l.rgb(_mezcla(acento, papel, .25))))
    azar = random.Random(21)

    def monte(cumbres, color):
        pts, roca = [], 0
        for (ax, ay), (bx, by) in zip(cumbres, cumbres[1:]):
            for i in range(40):
                t = i / 40
                suave = (1 - math.cos(t * math.pi)) / 2
                roca = roca * .6 + azar.uniform(-2.6, 2.6)          # rugoso, pero sin peldaños
                pts.append((ax + (bx - ax) * t, ay + (by - ay) * (t * .6 + suave * .4) + roca))
        pts += [cumbres[-1], (W, H), (0, H)]
        l.capa(lambda d, k: d.polygon([(x * k, y * k) for x, y in pts], fill=l.rgb(color)))

    def niebla(y, alto, alfa):
        l.capa(lambda d, k: d.rectangle([-200 * k, y * k, (W + 200) * k, (y + alto) * k], fill=l.rgb(fondo, alfa)), 70, 4)

    monte([(0, 1010), (330, 880), (620, 960), (1050, 700), (1430, 930), (1850, 850), (2200, 960), (2560, 870)], _mezcla(fondo, papel, .17))
    _ronin(c, l, 1066, 709, 250)
    niebla(930, 160, 170)
    monte([(0, 1150), (260, 1040), (700, 1180), (1280, 1030), (1700, 1150), (2100, 1010), (2560, 1130)], _mezcla(fondo, papel, .09))
    niebla(1110, 160, 185)
    monte([(0, 1220), (420, 1300), (900, 1240), (1500, 1330), (2050, 1250), (2560, 1310)], _mezcla(fondo, "#000000", .25))
    l.capa(lambda d, k: d.rectangle([-200 * k, 1360 * k, (W + 200) * k, 1700 * k], fill=l.rgb(fondo)), 45, 4)
    _sello(l, c, 190, 190, "和")


def enso(c, l):
    fondo, acento, papel = borde(c), c["acento"], c["texto"]
    cx, cy, r = 960, 660, 370
    l.capa(lambda d, k: d.ellipse([(cx - 620) * k, (cy - 520) * k, (cx + 620) * k, (cy + 520) * k], fill=l.rgb(c["panel"], 120)), 190, 4)
    azar = random.Random(4)

    def trazo(d, k):
        ini, barrido = -1.9, 5.75
        cerdas = [(azar.uniform(-1, 1), azar.uniform(.25, 1), azar.uniform(0, 6.28), azar.uniform(.55, 1)) for _ in range(150)]
        for sesgo, alfa, fase, largo in cerdas:
            n = 620
            arranque = int(abs(sesgo) ** 2 * 26 + azar.uniform(0, 7))
            for i in range(arranque, int(n * min(1, largo + (1 - abs(sesgo)) * .45))):
                t = i / n
                ancho = 52 * min(1, .55 + t * 6) * (1 - .66 * t)
                rad = r + sesgo * ancho + math.sin(t * 5 + fase) * 2 + math.sin(t * 2.3) * 7
                a = ini + t * barrido
                g = (4.6 - 2.6 * t) * (1 - .4 * abs(sesgo)) * min(1, .45 + (i - arranque) / 14)
                x, y = cx + math.cos(a) * rad, cy + math.sin(a) * rad
                d.ellipse([(x - g) * k, (y - g) * k, (x + g) * k, (y + g) * k], fill=l.rgb(papel, int(255 * alfa * (1 - .35 * t))))
    l.capa(trazo, .8)                      # sin él, las cerdas quedan dentadas
    _sello(l, c, cx + 300, cy + 300, "間", 90)


def sakura(c, l):
    fondo, acento, papel = borde(c), c["acento"], c["texto"]
    l.capa(lambda d, k: d.ellipse([620 * k, 330 * k, 1100 * k, 810 * k], fill=l.rgb(_mezcla(fondo, papel, .11))), 2)
    rama = _mezcla(fondo, papel, .30)
    azar = random.Random(8)

    def bezier(p0, p1, p2, t):
        return tuple((1 - t) ** 2 * p0[i] + 2 * (1 - t) * t * p1[i] + t * t * p2[i] for i in (0, 1))

    ramas = [((-40, 250), (340, 300), (620, 520), 34, 9), ((250, 320), (420, 250), (640, 250), 15, 3),
             ((420, 405), (500, 560), (700, 640), 13, 3), ((620, 520), (780, 600), (930, 590), 9, 2),
             ((-40, 260), (80, 420), (250, 500), 16, 4)]

    def madera(d, k):
        for p0, p1, p2, g0, g1 in ramas:
            for i in range(420):
                t = i / 419
                x, y = bezier(p0, p1, p2, t)
                g = (g0 + (g1 - g0) * t) * (1 + .12 * math.sin(t * 23))
                d.ellipse([(x - g) * k, (y - g) * k, (x + g) * k, (y + g) * k], fill=l.rgb(rama))
    l.capa(madera)

    def petalo(d, k, x, y, largo, giro, color, alfa=255):
        pts = []
        for i in range(31):
            t = i / 30 * 2 * math.pi
            rad = (1 - math.cos(t)) / 2
            px, py = largo * rad * (1 - .14 * (abs(math.sin((t - math.pi) * 3)) < .5 and abs(t - math.pi) < .25)), largo * .42 * math.sin(t)
            pts.append(((x + px * math.cos(giro) - py * math.sin(giro)) * k, (y + px * math.sin(giro) + py * math.cos(giro)) * k))
        d.polygon(pts, fill=l.rgb(color, alfa))

    def flores(d, k):
        for p0, p1, p2, *_ in ramas:
            for t in [azar.uniform(.35, 1) for _ in range(5)] + [1.0]:
                x, y = bezier(p0, p1, p2, t)
                x += azar.uniform(-28, 28); y += azar.uniform(-28, 28)
                tam, g0 = azar.uniform(22, 44), azar.uniform(0, 6.28)
                col = _mezcla(acento, papel, azar.uniform(0, .5))
                for j in range(5):
                    petalo(d, k, x, y, tam, g0 + j * 1.2566, col, 240)
                d.ellipse([(x - tam * .16) * k, (y - tam * .16) * k, (x + tam * .16) * k, (y + tam * .16) * k], fill=l.rgb(_mezcla(acento, fondo, .45)))
    l.capa(flores)
    l.capa(lambda d, k: [petalo(d, k, x, y, t, g, acento, a) for x, y, t, g, a in
                         ((1010, 720, 30, .6, 220), (1180, 850, 24, 2.3, 180), (870, 900, 27, 4.0, 200), (1370, 1000, 19, 1.2, 140), (560, 850, 22, 5.2, 170))])
    _sello(l, c, 190, 1190, "春")


def dibujar(nombre, c, destino, propio=None):
    """propio: la función fondo(c, lienzo, borde) de un paquete."""
    l = Lienzo(borde(c))
    if propio:
        propio(c, l, borde(c))
    else:
        {"luna": luna, "enso": enso, "sakura": sakura}[nombre](c, l)
    l.guardar(Path(destino))
