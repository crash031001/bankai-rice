"""Piezas de la animación de Tensa Zangetsu: el ruido del humo y los eslabones de la cadena."""
import math, random, tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def _nube(n, semilla, caida):
    """Ruido fractal que se repite sin costura (filtrado en frecuencia)."""
    az = np.random.default_rng(semilla)
    fx, fy = np.meshgrid(np.fft.fftfreq(n) * n, np.fft.fftfreq(n) * n)
    f = np.hypot(fx, fy); f[0, 0] = 1
    esp = np.fft.fft2(az.standard_normal((n, n))) / f ** caida
    esp[0, 0] = 0
    x = np.fft.ifft2(esp).real
    orden = x.ravel().argsort().argsort().reshape(n, n) / (n * n - 1)     # reparte los valores por igual
    return (orden * 255).astype("uint8")


def ruido(destino, n=512):
    a, b = _nube(n, 5, 1.7), _nube(n, 17, 2.35)
    Image.fromarray(np.dstack([a, b, np.zeros_like(a)])).save(destino)


def _rgb(h):
    return np.array(list(bytes.fromhex(h[1:])), float)


def eslabon(destino, tipo, tinta, papel, acento):
    """Acero negro: luz fría arriba y un reflejo del acento abajo. 0 = de frente, 1 = de canto."""
    W, H, S = 192, 96, 4
    m = Image.new("L", (W * S, H * S), 0)
    d = ImageDraw.Draw(m)
    if tipo == 0:
        d.rounded_rectangle([6 * S, 16 * S, (W - 6) * S, (H - 16) * S], 32 * S, fill=255)
        d.rounded_rectangle([28 * S, 36 * S, (W - 28) * S, (H - 36) * S], 12 * S, fill=0)
    else:
        d.rounded_rectangle([10 * S, 38 * S, (W - 10) * S, (H - 38) * S], 10 * S, fill=255)
    # relieve: la silueta desenfocada hace de altura
    alto = np.asarray(m.filter(ImageFilter.GaussianBlur(6 * S)), float) / 255
    gy, gx = np.gradient(alto)
    fuerza = np.abs(gy).max() + 1e-9
    arriba, abajo = np.clip(gy / fuerza, 0, 1) ** 1.6, np.clip(-gy / fuerza, 0, 1) ** 1.6
    base = _rgb(tinta) * .5 + _rgb(papel) * .10
    col = base + arriba[..., None] * _rgb(papel) * .72 + abajo[..., None] * _rgb(acento) * .55
    im = Image.fromarray(np.clip(col, 0, 255).astype("uint8")).convert("RGBA")
    im.putalpha(m)
    im.resize((W, H), Image.LANCZOS).save(destino)


def crear(carpeta, c):
    """c: tinta, papel y acento ya resueltos."""
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    ruido(carpeta / "ruido.png")
    for n in (0, 1):
        eslabon(carpeta / f"eslabon-{n}.png", n, c["tinta"], c["papel"], c["acento"])


# ---------- sonido ----------
def partitura(poner, f, t):
    """Eslabones que corren y se tensan, un zumbido que crece, silencio, corte y el paso de la hoja."""
    hz, ruido_, seg = t["HZ"], t["_ruido"], t["_t"]
    az = np.random.default_rng(7)

    def tintineo(nota):
        x = seg(.32)
        return sum(a * np.sin(2 * np.pi * nota * k * x) * np.exp(-x * d)
                   for k, a, d in ((1, .5, 26), (1.51, .35, 34), (2.76, .3, 48), (4.1, .16, 70))) + ruido_(len(x), int(nota), 2500, 9000) * np.exp(-x * 190) * .5
    for i in range(15):                                     # la cadena corre
        poner(.03 + .36 * (i / 15) ** .8, tintineo(az.uniform(900, 1700)), .05 + .09 * i / 15)
    for nota, vol in ((620, .34), (845, .24), (1240, .16)):  # y se tensa de golpe
        poner(.40, tintineo(nota), vol)
    for k in range(4):                                      # cada kanji, un golpe de madera
        poner(.48 + k * .12, t["madera"](780 + 90 * k), .13)
    x = seg(1.2 * f)                                        # presión: grave, apenas audible
    poner(.42, (np.sin(2 * np.pi * 49 * x) + .6 * np.sin(2 * np.pi * 73.8 * x) + .5 * ruido_(len(x), 31, 40, 240)) * np.sin(np.pi * np.clip(x / x[-1], 0, 1)) ** 2, .20)
    poner(1.30 - .24 / f, t["aspirar"](.24), .30)
    poner(1.30, t["hoja"](), .72)
    poner(1.31, t["taiko"](44, 1.5), .55)
    for i in range(13):                                     # los eslabones caen
        poner(1.40 + .06 * i + az.uniform(0, .03), tintineo(az.uniform(1100, 2500)), .10 * (1 - i / 15))
    n = int(.95 * f * hz)                                   # el Getsuga cruza: aire que sube y se va
    u = np.linspace(0, 1, n)
    paso = ruido_(n, 41, 90, 700) * np.exp(-((u - .62) / .20) ** 2) + .6 * ruido_(n, 43, 900, 5200) * np.exp(-((u - .70) / .13) ** 2)
    poner(1.60, paso, .85)


# ---------- fondo de la pantalla de bloqueo ----------
def fondo(c, l, borde):
    """Luna negra: casi todo vacío, un eclipse descentrado, la cadena rota y las llamas al pie."""
    W, H = 2560, 1440
    noche, rojo, papel = _rgb(borde), _rgb(c["acento"]), _rgb(c["texto"])
    k = 2
    y, x = np.mgrid[0:H // k, 0:W // k] * float(k)
    cx, cy, r = 930., 610., 330.
    disco = np.hypot(x - cx, y - cy) - r
    hueco = np.hypot(x - cx + 110, y - cy + 62) - r * .93
    luna = np.maximum(disco, -hueco)
    def grano(sx, sy, semilla, caida):
        a = np.asarray(Image.fromarray(_nube(512, semilla, caida)).resize((int(512 * sx), int(512 * sy)), Image.BICUBIC), float) / 255
        return np.tile(a, (H // k // a.shape[0] + 1, W // k // a.shape[1] + 1))[:H // k, :W // k]
    n1, n2 = grano(1.1, 3.2, 17, 2.2), grano(.7, 1.7, 5, 1.75)
    im = np.ones((H // k, W // k, 3)) * noche
    def suma(m, color):
        nonlocal im
        im = im + m[..., None] * color
    def tapa(m, color):
        nonlocal im
        im = im * (1 - m[..., None]) + m[..., None] * color
    fuera = np.clip(luna, 0, None)
    borde_v = np.clip(np.minimum(y, H - y) / 210, 0, 1) ** 1.5             # arriba y abajo, un solo color
    suma(np.exp(-fuera / 210) * .17 * borde_v, rojo)
    suma(np.exp(-fuera / 55) * (.10 + .75 * n2 ** 2) * borde_v, rojo)
    tapa(np.clip(.5 - luna / 3, 0, 1), noche * .28)
    tapa(np.exp(-(luna / 3.6) ** 2) * .95, rojo * .55 + papel * .45)
    h = y - (1010 - 150 * np.clip(np.abs(x - cx) / 1100, 0, 1)) + (n1 * .68 + n2 * .32 - .5) * 640
    tapa(np.clip(h / 40, 0, 1) * .96, noche * .42)
    suma((np.exp(-(h / 4.5) ** 2) * (.25 + .6 * n2) + np.exp(-np.abs(h) / 46) * .10) * np.clip((H - y - 60) / 230, 0, 1), rojo)
    tapa(np.clip((y - (H - 200)) / 180, 0, 1) ** 1.3, noche)               # se apaga antes del borde
    capa = Image.fromarray(np.clip(im, 0, 255).astype("uint8")).convert("RGBA").resize(l.im.size, Image.BICUBIC)
    l.im.paste(capa)
    # la cadena, ya cortada, cuelga de una esquina
    S = l.im.width / W
    az = random.Random(11)
    with tempfile.TemporaryDirectory() as tmp:
        es = []
        for t in (0, 1):
            eslabon(Path(tmp) / f"{t}.png", t, borde, c["texto"], c["acento"])
            es.append(Image.open(Path(tmp) / f"{t}.png").convert("RGBA"))
    paso, px, py, aire = 50., -30., 150., 100       # el aire permite que nazca fuera de la imagen
    colgada = Image.new("RGBA", (l.im.width + int(2 * aire * S), l.im.height + int(2 * aire * S)), (0, 0, 0, 0))
    for i in range(15):
        a = .20 + .052 * i + (.0 if i < 13 else az.uniform(.2, .6))        # curva de peso
        pieza = es[i % 2].resize((int(76 * S), int(38 * S)), Image.LANCZOS).rotate(-math.degrees(a), expand=True, resample=Image.BICUBIC)
        colgada.alpha_composite(pieza, (int((px + aire) * S - pieza.width / 2), int((py + aire) * S - pieza.height / 2)))
        px += paso * math.cos(a); py += paso * math.sin(a)
    l.im.alpha_composite(colgada.crop((int(aire * S), int(aire * S), int(aire * S) + l.im.width, int(aire * S) + l.im.height)))
