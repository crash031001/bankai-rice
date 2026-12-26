"""Piezas de Tensa Zangetsu: humo, eslabones, espadachín, sonido, fondo de bloqueo e imagen de la terminal."""
import json, math, random, tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import figura            # de src/: el halo del aura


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
    noche = "#" + "".join(f"{int(int(c['tinta'][i:i + 2], 16) * .45):02x}" for i in (1, 3, 5))     # el mismo negro de las llamas
    for capa in CAPAS:
        (carpeta / f"figura-{capa}.svg").write_text(_figura(noche, c["acento"], (capa,)))
        if capa in ("cola", "cuerpo"):
            (carpeta / f"figura-{capa}-aro.svg").write_text(_figura(noche, c["acento"], (capa,), aro=True))
    figura.halo(_figura(noche, c["acento"], ("cola", "cuerpo")), carpeta / "figura-halo.png")


# ---------- sonido ----------
def _tintineo(t, az, nota):
    """Un eslabón contra otro: parciales metálicos, secos."""
    x = t["_t"](.32)
    return sum(a * np.sin(2 * np.pi * nota * k * x) * np.exp(-x * d)
               for k, a, d in ((1, .5, 26), (1.51, .35, 34), (2.76, .3, 48), (4.1, .16, 70))) + t["_ruido"](len(x), int(nota), 2500, 9000) * np.exp(-x * 190) * .5


def _pasa(t, dur, centro=.62):
    """Algo muy grande cruza: aire que sube y se va."""
    n = int(dur * t["HZ"])
    u = np.linspace(0, 1, n)
    return t["_ruido"](n, 41, 90, 700) * np.exp(-((u - centro) / .20) ** 2) + .6 * t["_ruido"](n, 43, 900, 5200) * np.exp(-((u - centro - .08) / .13) ** 2)


def minimo(poner, f, t):
    """Cadena que baja, dos notas, silencio, un corte limpio y la luna que se abre."""
    az = np.random.default_rng(7)
    for i in range(7):
        poner(.04 + .36 * (i / 7) ** .8, _tintineo(t, az, az.uniform(1000, 1700)), .07)
    poner(.44, _tintineo(t, az, 760), .22)                  # se tensa con el peso de la luna
    poner(.40, t["koto"](146.83, 1.6), .26)
    poner(.68, t["koto"](220.00, 1.4), .20)
    poner(1.14 - .20 / f, t["aspirar"](.20), .22)
    poner(1.14, t["hoja"](), .60)
    for i in range(4):
        poner(1.22 + .07 * i, _tintineo(t, az, az.uniform(1300, 2400)), .08)
    poner(1.40, t["taiko"](42, 1.4), .38)
    poner(1.38, _pasa(t, .78 * f), .62)


def clasico(poner, f, t):
    """Viento, 卍 y 解 en madera, la cadena que corre y se tensa, el golpe, el nombre, silencio y el Getsuga."""
    az = np.random.default_rng(7)
    x = t["_t"](2.2 * f)
    poner(0, t["viento"](2.2 * f), .14)
    poner(.35, np.sin(2 * np.pi * 73.4 * x) * np.sin(np.pi * x / x[-1]) ** 2, .16)     # la luna: un grave apenas audible
    poner(1.12, t["madera"](1050), .42)
    poner(1.42, t["madera"](1170), .50)
    for i in range(15):                                     # la cadena corre
        poner(1.58 + .34 * (i / 15) ** .8, _tintineo(t, az, az.uniform(900, 1700)), .06 + .09 * i / 15)
    for nota, vol in ((620, .34), (845, .24), (1240, .16)):  # y se tensa de golpe
        poner(1.94, _tintineo(t, az, nota), vol)
    poner(2.30, t["taiko"](52, 2.0), .92)                   # se parte
    poner(2.30, t["hoja"](), .34)
    poner(2.39, t["rugido"](1.1 * f), .40)
    for i in range(13):
        poner(2.40 + .06 * i + az.uniform(0, .03), _tintineo(t, az, az.uniform(1100, 2500)), .11 * (1 - i / 15))
    for k in range(4):                                      # cada kanji del nombre
        poner(2.56 + k * .13, t["madera"](780 + 90 * k), .15)
    poner(3.44 - .22 / f, t["aspirar"](.22), .32)
    poner(3.44, t["hoja"](), .74)                           # desaparece
    poner(3.56, _pasa(t, .80 * f), .92)                     # y el Getsuga cruza
    poner(3.60, t["taiko"](44, 1.4), .50)


def aviso(t):
    """Notificación: dos eslabones que se rozan y uno que se posa. Corto y sin estridencias."""
    az = np.random.default_rng(3)
    y = np.zeros(int(.75 * t["HZ"]))
    for seg, nota, vol in ((0, 1480, .55), (.075, 1110, .8), (.19, 830, 1.0)):
        x, i = _tintineo(t, az, nota), int(seg * t["HZ"])
        y[i:i + len(x)] += x[:len(y) - i] * vol
    x = t["_t"](.55)                                        # el metal que queda cantando, muy bajo
    y[int(.19 * t["HZ"]):][:len(x)] += .22 * np.sin(2 * np.pi * 830 * x) * np.exp(-x * 7) * np.clip(x * 200, 0, 1)
    return y


PARTITURAS = {"minimo": minimo, "clasico": clasico}


# ---------- fondo de la pantalla de bloqueo ----------
def _toma(a, x, y):
    """Lee la imagen a en coordenadas con decimales (bilineal, con los bordes repetidos)."""
    h, w = a.shape
    x, y = np.clip(x, 0, w - 1.01), np.clip(y, 0, h - 1.01)
    i, j = x.astype("int32"), y.astype("int32")
    u, v = (x - i).astype("float32"), (y - j).astype("float32")
    return (a[j, i] * (1 - u) + a[j, i + 1] * u) * (1 - v) + (a[j + 1, i] * (1 - u) + a[j + 1, i + 1] * u) * v


def _borroso(a, radio):
    """Desenfoque de una capa de luz (0..1), calculado en pequeño: es muy suave y va rápido."""
    k = max(1, int(radio // 3.5))
    im = Image.fromarray(np.clip(a * 255, 0, 255).astype("float32"), "F")
    chico = im.resize((im.width // k, im.height // k), Image.BOX)
    x = np.asarray(chico)
    n = max(1, int(radio / k * 3))
    g = (np.exp(-(np.arange(-n, n + 1) / (radio / k)) ** 2 / 2)).astype("float32"); g /= g.sum()
    for _ in (0, 1):                 # una pasada por cada eje
        p = np.pad(x, ((n, n), (0, 0)), "edge")
        x = sum(g[i] * p[i:i + x.shape[0]] for i in range(2 * n + 1)).T
    return np.asarray(Image.fromarray(x.astype("float32"), "F").resize(im.size, Image.BICUBIC)) / 255


def _aura(W, H, cx, cy, r):
    """Presión espiritual: hilos que nacen en el filo de la luna, se despegan y suben ondulando.
    Cada punto retrocede por la corriente y suma la luz que encuentra en el filo."""
    k = 3
    w, h = W // k, H // k
    x0, x1, y1 = int(cx - 2.6 * r) // k, int(cx + 2.6 * r) // k, int(cy + 1.5 * r) // k      # fuera de aquí no llega
    y, x = np.mgrid[0:y1, x0:x1].astype("float32") * k
    remolino = Image.fromarray(_nube(512, 12, 2.6).astype("float32"), "F").resize((w, w), Image.BICUBIC)
    gy, gx = np.gradient(_borroso(np.asarray(remolino)[:h] / 255, 28 / k))        # con decimales: si no, sale granulado
    fuerza = np.hypot(gx, gy).mean() * 2 + 1e-9
    gx, gy = gx / fuerza, gy / fuerza
    ang = np.linspace(0, 2 * np.pi, 2048, endpoint=False)
    az = np.random.default_rng(9)
    brasa = sum(np.sin(ang * f + az.uniform(0, 6.28)) / f ** .35 for f in (5, 9, 14, 23, 37, 58, 91, 140))
    brasa = np.clip((brasa - brasa.min()) / np.ptp(brasa) * 1.5 - .45, 0, 1) ** 1.7
    luz = np.zeros(x.shape, "float32")
    px, py = x.copy(), y.copy()
    pasos, tramo = 64, 7.
    for i in range(pasos):
        dx, dy = px - cx, py - cy
        d = np.hypot(dx, dy) + 1e-3
        a = (np.arctan2(dy, dx) / (2 * np.pi) % 1 * 2048).astype("int32") % 2048
        luz += np.exp(-((d - r) / 10) ** 2) * brasa[a] * (.55 - .45 * dy / d) * (1 - i / pasos) ** 1.6
        sube = min(1, .25 + i / 26)
        vx = dx / d * .75 * (1 - .5 * sube) - _toma(gy, px / k, py / k) * .6
        vy = dy / d * .75 * (1 - .5 * sube) + _toma(gx, px / k, py / k) * .6 - sube
        px -= vx * tramo; py -= vy * tramo
    luz *= np.hypot(x - cx, y - cy) > r - 6
    luz *= np.clip((x - x0 * k) / 90, 0, 1) * np.clip((x1 * k - x) / 90, 0, 1) * np.clip((y1 * k - y) / 60, 0, 1)
    entera = np.zeros((h, w), "float32")
    entera[:y1, x0:x1] = luz
    luz = entera
    luz = _borroso((luz / np.percentile(luz, 99.5)).astype("float32"), 1.2)
    luz = luz / (1 + .35 * luz ** 2)                                              # sin manchas quemadas
    return np.asarray(Image.fromarray(luz.astype("float32"), "F").resize((W, H), Image.BICUBIC)).clip(0, 1.3)


def fondo(c, l, borde):
    """La cadena es el cerrojo: baja por el centro, sostiene la luna negra (dentro va la hora, ver «bloqueo» en
    paquete.json) y entra en el agua justo donde se escribe la clave. Al desbloquear, la animación la corta."""
    W, H = 2560, 1440
    noche, rojo, papel = _rgb(borde), _rgb(c["acento"]), _rgb(c["texto"])
    brasa = rojo * .55 + papel * .45
    y, x = np.mgrid[0:H, 0:W].astype("float32")
    cx, cy, r, agua, toca = 1280., 500., 300., 948., 1130.      # agua: horizonte · toca: donde entra la cadena
    def grano(ancho, alto, semilla, caida):
        a = np.asarray(Image.fromarray(_nube(512, semilla, caida)).resize((ancho, alto), Image.BICUBIC), "float32") / 255
        return np.tile(a, (H // alto + 1, W // ancho + 1))[:H, :W]
    az = np.random.default_rng(4)

    # ---- la luz, por capas (0..1) ----
    d = np.hypot(x - cx, y - cy) - r
    lado = .72 + .28 * np.cos(np.arctan2(y - cy, x - cx) + .9)                    # el filo no brilla igual en todas partes
    filo = np.exp(-(d / 2.3) ** 2) * lado
    aura = _aura(W, H, cx, cy, r)
    humo = grano(2560, 1500, 5, 2.1)
    fuera = np.clip(d, 0, None)
    halo = np.exp(-fuera / 250) * .16 * (.6 + .8 * humo) + np.exp(-fuera / 42) * .30
    chispas = np.zeros((H, W), "float32")
    for _ in range(90):                                                           # ascuas que se lleva la corriente
        a = az.uniform(-np.pi, 0) if az.random() < .8 else az.uniform(0, np.pi)
        lejos = az.exponential(120)
        ex, ey = cx + math.cos(a) * (r + lejos) + az.normal(0, 16), cy + math.sin(a) * (r + lejos * .8) - lejos * .35
        g, f = az.uniform(.8, 2.1), az.uniform(.25, 1) * math.exp(-lejos / 420)
        if 60 < ey < agua - 20:
            m = int(g * 5) + 2; i, j = int(ex), int(ey)
            chispas[j - m:j + m, i - m:i + m] += f * np.exp(-(((x[j - m:j + m, i - m:i + m] - ex) / g) ** 2 + ((y[j - m:j + m, i - m:i + m] - ey) / (g * 1.7)) ** 2))
    arriba = np.clip((y - 20) / 230, 0, 1) ** 1.4                                 # el borde de la imagen, de un solo color
    luz = (halo + aura * .62) * arriba
    viva = (filo + np.clip(aura - .55, 0, 1) * .55 + chispas) * arriba
    resplandor = _borroso(viva, 14) * 1.1 + _borroso(viva, 60) * 1.5

    # ---- el agua: refleja lo de arriba, movido por las ondas ----
    hondo = np.clip(y - agua, 0, None)
    vetas = grano(2560, 130, 17, 1.6)
    plano = np.hypot((x - cx) / 3.9, y - toca)
    pend = np.hypot((x - cx) / 3.9 ** 2, y - toca) / (plano + 1e-3) + 1e-6        # para que la línea mida igual por todos lados
    cresta, vaiven = np.zeros((H, W), "float32"), np.zeros((H, W), "float32")
    for i, rad in enumerate((40, 66, 98, 137, 184, 240, 306)):
        e = (plano - rad) / pend
        parte = .35 + .65 * np.clip(vetas * 1.6 - .2, 0, 1)
        cresta += np.exp(-(e / (1.1 + .16 * i)) ** 2) * .74 ** i * parte
        vaiven += np.exp(-(e / 16) ** 2) * np.sign(e) * .8 ** i
    rx = x + (vetas - .5) * (14 + hondo * .34) + vaiven * 9
    ry = agua - hondo / .60 + (vetas - .5) * 26 + vaiven * 14
    espejo = lambda m: _toma(m, rx, ry)
    en_agua = np.clip((y - agua) / 2, 0, 1)
    pie = np.clip((H - 30 - y) / 300, 0, 1) ** 1.2
    cielo = 1 - en_agua
    luz_agua = (espejo(luz) * .62 + espejo(resplandor) * .45) * (.55 + .75 * vetas) * pie
    viva_agua = espejo(viva) * .42 * (.3 + vetas) * pie
    cerca = np.exp(-((x - cx) / 900) ** 2)

    # ---- se compone ----
    im = np.ones((H, W, 3), "float32") * noche
    def suma(m, color):
        nonlocal im
        im = im + m[..., None] * color
    def tapa(m, color):
        nonlocal im
        im = im * (1 - m[..., None]) + m[..., None] * color
    tapa(en_agua * np.clip((H - y) / 170, 0, 1), noche * .55)
    suma(luz * cielo + luz_agua * en_agua, rojo)
    suma((resplandor * cielo) * .55, rojo)
    suma(np.clip(aura - .5, 0, 1) * .55 * arriba * cielo, brasa)
    # la luna: negra y entera; el aura solo le asoma por dentro del filo
    dentro = np.clip(.5 - d, 0, 1)
    tapa(dentro, noche * .26)
    suma(dentro * (np.exp(d.clip(None, 0) / 13) * .30 + np.exp(d.clip(None, 0) / 60) * .07) * lado, rojo)
    tapa(np.clip(filo * 1.05, 0, 1), brasa * 1.08)
    suma(chispas * cielo * arriba, brasa)
    suma(viva_agua * en_agua, brasa)
    suma(cresta * (.24 + .52 * cerca) * en_agua * pie ** .6, rojo * .8 + papel * .12)
    bruma = np.exp(-((y - agua) / (16 + 40 * humo)) ** 2) * cerca ** 1.5          # sin raya: el horizonte se pierde en bruma
    suma(bruma * (.10 + .16 * humo), rojo)
    im += az.uniform(-.9, .9, (H, W, 1)) * np.clip(np.minimum(y, H - y) / 60, 0, 1)[..., None]      # sin bandas de color
    im = np.where(im > 200, 200 + (255 - 200) * (1 - np.exp(-(im - 200) / 55)), im)                  # las luces no se queman
    l.im.paste(Image.fromarray(np.clip(im + .5, 0, 255).astype("uint8")).convert("RGBA").resize(l.im.size, Image.BICUBIC))

    # ---- la cadena, tensa y a plomo: nace de la oscuridad de arriba y se hunde abajo ----
    S = l.im.width / W
    with tempfile.TemporaryDirectory() as tmp:
        es = []
        for t in (0, 1):
            eslabon(Path(tmp) / f"{t}.png", t, borde, c["texto"], c["acento"])
            es.append(Image.open(Path(tmp) / f"{t}.png").convert("RGBA").resize((int(72 * S), int(36 * S)), Image.LANCZOS).rotate(-90, expand=True))
    cadena = Image.new("RGBA", (int(80 * S), l.im.height), (0, 0, 0, 0))
    for ini, sentido, cuantos in ((cy - r - 24, -1, 5), (cy + r + 24, 1, 7)):
        for i in range(cuantos):
            alto = int((ini + sentido * 48 * i) * S - es[0].height / 2)
            if alto >= 0:
                cadena.alpha_composite(es[i % 2], (int(40 * S - es[i % 2].width / 2), alto))
    yy = np.arange(l.im.height) / S
    vis = np.clip((yy - 24) / 130, 0, 1) * np.clip((toca + 4 - yy) / 60, 0, 1)
    ca = np.asarray(cadena, "float32").copy()
    junto = np.exp(-np.abs(np.abs(yy - cy) - r) / 70)[:, None, None]              # cerca de la luna toma su luz
    ca[..., :3] = np.clip(ca[..., :3] * (.75 + .35 * junto) + rojo * .34 * junto, 0, 255)
    ca[..., 3] *= vis[:, None]
    cadena = Image.fromarray(ca.astype("uint8"))
    sitio = (int((cx - 40) * S), 0)
    aro = Image.new("RGBA", cadena.size, tuple(int(v) for v in rojo) + (0,))      # y lleva su propia aura
    aro.putalpha(cadena.getchannel("A").filter(ImageFilter.GaussianBlur(7 * S)).point(lambda v: int(v * .55)))
    l.im.alpha_composite(aro, sitio)
    l.im.alpha_composite(cadena, sitio)


# ---------- ilustración de la terminal ----------
CAPAS = ("forro", "cola", "cuerpo", "hoja")


def _figura(tinta, acento, capas=CAPAS, aro=False, marco="-60 -40 820 520", sitio=""):
    """Ichigo en Bankai, de espaldas, a contraluz (silueta en ichigo.json; ver docs/GUIA-SILUETAS.md).
    capas: las que la animación mueve por separado. aro: solo su contorno encendido, para ir detrás."""
    d = json.loads((Path(__file__).resolve().parent / "ichigo.json").read_text())["capas"]
    borde = ' stroke="url(#r)" stroke-width="3.4" stroke-linejoin="round"' if aro else ""
    p = lambda capa, relleno, extra="": f'<path fill-rule="evenodd" d="{d[capa]}" fill="{relleno}"{extra}/>'
    s = {"forro": p("forro", acento, ' transform="translate(-5 9)"'),      # asoma entre los jirones
         "cola": p("cola", "url(#r)" if aro else tinta, borde),
         "cuerpo": p("cuerpo", "url(#r)" if aro else tinta, borde),
         "hoja": f'<path d="M165 229 L163 227.2 L42.5 345.5 L44 346 Z" fill="{acento}"/>'}
    # el contorno se apaga hacia los pies: ahí ya es humo
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{marco}"><defs><linearGradient id="r" gradientUnits="userSpaceOnUse" '
            f'x1="0" y1="250" x2="0" y2="400"><stop offset="0" stop-color="{acento}"/><stop offset="1" stop-color="{acento}" stop-opacity="0"/>'
            f'</linearGradient></defs><g transform="{sitio}">{"".join(s[k] for k in capas)}</g></svg>')


DESVIO = 'transform="translate(5 6)"'
FILO = 'stroke="url(#b)" stroke-width="3"'


def ilustrar(c, destino):
    """Lámina para la terminal: Ichigo de perfil ante la luna de su aura, con la hoja y la mano recortadas en luz.
    Opaca a propósito: en una terminal translúcida, el negro sin fondo se pierde. Un solo tajo le corta la esquina."""
    import io, subprocess
    from PIL import ImageFont
    S, W, H = 2, 600, 1020
    noche = "#" + "".join(f"{int(int(c['term_fondo'][i:i + 2], 16) * .55):02x}" for i in (1, 3, 5))
    papel, rojo = c["texto"], c["acento"]
    y, x = np.mgrid[0:H * S, 0:W * S].astype("float32") / S
    cx, cy, r = 296., 706., 252.
    def grano(ancho, alto, semilla, caida):
        a = np.asarray(Image.fromarray(_nube(512, semilla, caida)).resize((ancho, alto), Image.BICUBIC), "float32") / 255
        return np.tile(a, (H * S // alto + 1, W * S // ancho + 1))[:H * S, :W * S]
    fibra, nube = grano(260, 900, 5, 1.8), grano(1400, 1100, 17, 2.4)
    d = np.hypot(x - cx, y - cy)
    luna = np.clip((r - d) * S * .5 + .5, 0, 1)
    halo = np.exp(-np.clip(d - r, 0, None) / 62) * (1 - luna)
    luz = np.clip(.40 * halo * (.55 + .9 * nube) + .95 * _aura((W + 800) * S, (H + 120) * S, (cx + 400) * S, cy * S, r * S)[:H * S, 400 * S:(400 + W) * S] * (1 - luna), 0, 1)
    col = _rgb(noche) * (1 - luz[..., None]) + _rgb(rojo) * luz[..., None]
    cara = _rgb(papel) * (1 - .13 * np.clip((d / r) ** 3, 0, 1) - .05 * fibra - .05 * nube)[..., None]
    col = col * (1 - luna[..., None]) + cara * luna[..., None]
    # humo del color de la noche: sube desde abajo y se come el pie de la luna
    humo = np.clip((y - 985 + 90 * nube + 24 * fibra) / 80, 0, 1)[..., None]
    col = col * (1 - .93 * humo) + _rgb(noche) * .93 * humo
    col += np.random.default_rng(3).uniform(-1.6, 1.6, (H * S, W * S, 1))                  # sin bandas en los oscuros
    im = Image.fromarray(np.clip(col, 0, 255).astype("uint8"), "RGB").convert("RGBA")

    # la figura; detrás, la luz que asoma por la mano y la hoja, y el forro rojo entre los jirones
    figura_ = json.loads((Path(__file__).resolve().parent / "ichigo-perfil.json").read_text())["capas"]["figura"]
    p = lambda color, extra="": f'<path fill-rule="evenodd" d="{figura_}" fill="{color}" {extra}/>'
    dibujo = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><defs>'
              f'<clipPath id="j"><path d="M400 285H640V432H400Z"/></clipPath>'
              f'<linearGradient id="b" gradientUnits="userSpaceOnUse" x1="50" y1="0" x2="300" y2="0"><stop offset="0" stop-color="{rojo}"/>'
              f'<stop offset="1" stop-color="{rojo}" stop-opacity="0"/></linearGradient></defs>'
              f'<g transform="translate(-22 572) scale(.985)">'
              f'<g clip-path="url(#j)">{p(rojo, DESVIO)}</g>'
              f'<path d="M108 384H156V408L420 405L560 397L604 388L600 396L560 404L420 412L156 418V438H108Z" fill="{papel}"/>'
              f'{p("none", FILO)}{p(noche)}</g></svg>')
    png = subprocess.run(["rsvg-convert", "-w", str(W * S)], input=dibujo.encode(), capture_output=True, check=True).stdout
    with Image.open(io.BytesIO(png)) as f:
        im.alpha_composite(f.convert("RGBA"))

    # la cadena de la que cuelga la luna
    with tempfile.TemporaryDirectory() as t:
        esl = []
        for n in (0, 1):
            eslabon(Path(t) / f"{n}.png", n, noche, papel, rojo)
            esl.append(Image.open(Path(t) / f"{n}.png").convert("RGBA").resize((50 * S, 25 * S), Image.LANCZOS))
    for i in range(15):
        e = esl[i % 2].rotate(90, Image.BICUBIC, expand=True)
        im.alpha_composite(e, (int(cx * S - e.width / 2), max(0, int((-24 + 33 * i) * S - e.height / 2))))

    # el nombre, en vertical, y su lectura
    fuentes = Path(__file__).resolve().parents[2] / "fuentes"
    letra = ImageFont.truetype(str(fuentes / "YujiSyuku-Regular.ttf"), 96 * S)
    g = ImageDraw.Draw(im)
    for i, k in enumerate("天鎖斬月"):
        g.text((508 * S, (92 + i * 100) * S), k, font=letra, fill=papel, anchor="mm")
    chica = ImageFont.truetype(str(fuentes / "YujiSyuku-Regular.ttf"), 15 * S)
    tira = Image.new("RGBA", (700 * S, 24 * S), (0, 0, 0, 0)); gt = ImageDraw.Draw(tira); px = 0
    for k in "TENSA ZANGETSU":
        gt.text((px, 12 * S), k, font=chica, fill=rojo, anchor="lm"); px += gt.textlength(k, font=chica) + 6.5 * S
    tira = tira.crop((0, 0, int(px), 24 * S)).rotate(-90, expand=True)
    im.alpha_composite(tira, (430 * S, 60 * S))

    # un solo tajo: la esquina, cortada y apenas desplazada; por la rendija se ve la terminal
    def zona(puntos):
        z = Image.new("L", im.size, 0); ImageDraw.Draw(z).polygon([(a * S, b * S) for a, b in puntos], fill=255); return z
    salida = Image.new("RGBA", im.size, (0, 0, 0, 0))
    salida.paste(im, (0, 0), zona([(0, 262), (178, 8), (592, 8), (592, 1020), (0, 1020)]))
    esquina = Image.new("RGBA", im.size, (0, 0, 0, 0))
    esquina.paste(im, (0, 0), zona([(0, 254), (172, 8), (0, 8)]))
    salida.alpha_composite(esquina)
    g = ImageDraw.Draw(salida)
    g.polygon([(a * S, b * S) for a, b in ((-2, 262), (178, 5), (181, 8), (1, 266))], fill=rojo)
    salida.resize((W, H), Image.LANCZOS).save(destino)
