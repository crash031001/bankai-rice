"""Piezas de Tensa Zangetsu: humo, eslabones, espadachín, sonido, fondo de bloqueo e imagen de la terminal."""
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
    noche = "#" + "".join(f"{int(int(c['tinta'][i:i + 2], 16) * .45):02x}" for i in (1, 3, 5))     # el mismo negro de las llamas
    for capa in ("forro", "cola", "cuerpo", "hoja"):
        (carpeta / f"figura-{capa}.svg").write_text(_figura(noche, c["papel"], c["acento"], (capa,)))
        if capa in ("cola", "cuerpo"):
            (carpeta / f"figura-{capa}-aro.svg").write_text(_figura(noche, c["papel"], c["acento"], (capa,), aro=True))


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


# ---------- ilustración de la terminal ----------
def _figura(tinta, papel, acento, capas=("forro", "cola", "cuerpo", "hoja"), aro=False):
    """Espadachín a contraluz (dibujo original): abrigo largo rasgado y una hoja negra, fina y muy larga. 600x1020.
    capas: las que mueve la animación por separado. aro: solo su contorno encendido, para ir detrás."""
    def p(d, relleno=tinta, trazo="none", ancho=0):
        if aro:
            relleno, trazo, ancho = ("none" if relleno == "none" else "url(#g)"), "url(#g)", ancho + 5
        return f'<path d="{d}" fill="{relleno}" stroke="{trazo}" stroke-width="{ancho}" stroke-linejoin="round" stroke-linecap="round"/>'
    # hacia los pies el contorno se apaga: ahí ya es humo
    luz = "" if not aro else (f'<defs><linearGradient id="g" gradientUnits="userSpaceOnUse" x1="0" y1="500" x2="0" y2="592">'
                              f'<stop offset="0" stop-color="{acento}"/><stop offset="1" stop-color="{acento}" stop-opacity="0"/></linearGradient></defs>')
    s = {"forro": [
        # el forro del abrigo asoma por detrás
        p("M284 452 C250 492 214 520 160 532 C176 540 190 542 204 541 C186 560 164 572 138 580 C172 586 204 578 230 562 "
          "C224 584 212 600 196 614 C236 606 264 580 284 540 Z", acento),
    ], "cola": [
        # faldones: tres jirones al viento
        p("M282 446 C252 480 212 506 150 516 C170 524 186 527 200 526 C178 548 150 560 118 564 C156 574 196 566 226 548 "
          "C218 574 200 594 176 608 C222 602 258 576 280 538 C280 566 274 592 262 618 C290 596 306 560 310 500 L308 446 Z"),
    ], "cuerpo": [
        # piernas, abiertas y firmes
        p("M280 456 L324 456 C330 500 340 552 352 612 L356 640 L326 640 C322 596 314 554 304 516 C298 556 288 600 280 640 L250 640 "
          "C258 580 270 516 280 456 Z"),
        p("M318 450 C336 484 346 530 344 582 C352 570 356 556 357 542 C366 566 368 588 364 610 C380 566 370 496 330 444 Z"),
        # torso ceñido, hombros y cuello alto
        p("M284 372 C268 376 256 382 250 392 C254 416 264 436 278 462 L328 462 C336 436 344 414 350 392 C344 382 334 376 318 372 "
          "L314 354 L288 354 Z"),
        # brazo izquierdo, suelto
        p("M252 388 C240 406 232 432 230 458 C227 472 224 484 220 494 L232 500 C240 484 250 462 256 440 C262 424 266 410 266 398 Z"),
        # brazo de la espada, separado del cuerpo
        p("M346 386 C362 400 374 422 382 446 C388 458 394 466 401 473 L391 484 C378 474 366 460 358 446 C348 430 340 414 336 402 Z"),
        # cabeza y pelo corto revuelto
        p("M301 304 C316 304 325 315 324 331 C323 346 316 358 304 361 C291 359 281 347 280 331 C279 315 288 304 301 304 Z"),
        p("M283 356 C277 350 273 343 272 335 C266 337 259 337 252 334 C260 331 265 327 268 321 C262 321 256 319 251 314 C260 314 267 311 272 306 "
          "C268 303 265 299 263 293 C271 298 279 299 286 296 C286 291 285 286 282 280 C291 284 297 289 301 295 C305 290 311 287 319 286 "
          "C315 291 314 295 315 299 C322 299 329 302 335 308 C329 308 326 309 324 312 C330 317 333 324 334 332 C330 329 327 328 325 329 "
          "C327 339 325 348 320 356 C308 361 294 361 283 356 Z"),
    ], "hoja": [
        # hoja: negra contra la luna; fuera de ella solo se le ve el filo
        p("M386 468 L395 461 L402 470 L393 477 Z"),
        p("M382 463 L406 482", "none", tinta, 7),
        p("M396 473 C438 534 486 604 531 676 C541 692 547 706 550 722 C538 712 528 700 519 686 C474 612 430 546 389 481 Z"),
        p("M399 477 C440 537 488 606 533 678 C542 693 547 707 550 722", "none", acento, 2.4),
        # la luna le perfila el brazo de la espada
        p("M344 385 C361 399 374 421 382 445 C387 456 393 464 399 471", "none", acento, 2),
    ]}
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 1020">{luz}{"".join(x for k in capas for x in s[k])}</svg>'


def ilustrar(c, destino):
    """Sin marco ni fondo: la luna, la figura y el vacío de la propia terminal."""
    import subprocess
    from PIL import ImageFont
    S, W, H = 2, 600, 1020
    noche, papel, rojo = c["term_fondo"], c["texto"], c["acento"]
    y, x = np.mgrid[0:H * S, 0:W * S] / float(S)
    cx, cy, r = 300., 400., 236.
    def grano(ancho, alto, semilla, caida):
        a = np.asarray(Image.fromarray(_nube(512, semilla, caida)).resize((ancho, alto), Image.BICUBIC), float) / 255
        return np.tile(a, (H * S // alto + 1, W * S // ancho + 1))[:H * S, :W * S]
    lengua, fibra = grano(500, 1500, 17, 2.2), grano(260, 900, 5, 1.8)
    d = np.hypot(x - cx, y - cy)
    luna = np.clip((r - d) * S * .5 + .5, 0, 1)
    # llamas negras que se comen la luna desde abajo, con el borde encendido
    altura = 612 - 105 * lengua - 34 * fibra + .0011 * (x - cx) ** 2
    comido = np.clip((y - altura) / 2.2, 0, 1)
    filo = np.exp(-((y - altura) / 3.2) ** 2) * luna
    tono = _rgb(papel) * (1 - .10 * np.clip((d / r) ** 3, 0, 1) - .025 * fibra)[..., None]
    col = tono * (1 - filo[..., None]) + _rgb(rojo) * filo[..., None]
    alfa = np.maximum(luna * (1 - comido), filo)
    im = Image.fromarray(np.dstack([np.clip(col, 0, 255), alfa * 255]).astype("uint8"), "RGBA")
    # la figura
    tmp = Path(destino).with_suffix(".figura.png")
    try:
        subprocess.run(["rsvg-convert", "-w", str(W * S), "-o", str(tmp)], input=_figura(noche, papel, rojo).encode(), check=True)
        with Image.open(tmp) as f:
            im.alpha_composite(f.convert("RGBA"))
    finally:
        tmp.unlink(missing_ok=True)
    # la cadena de la que cuelga la luna y el eslabón que se soltó
    with tempfile.TemporaryDirectory() as t:
        esl = []
        for n in (0, 1):
            eslabon(Path(t) / f"{n}.png", n, noche, papel, rojo)
            esl.append(Image.open(Path(t) / f"{n}.png").convert("RGBA").resize((50 * S, 25 * S), Image.LANCZOS))
    def poner(n, px, py, giro):
        e = esl[n % 2].rotate(giro, Image.BICUBIC, expand=True)
        im.alpha_composite(e, (int(px * S - e.width / 2), max(0, int(py * S - e.height / 2))))
    for i in range(5):
        poner(i, 300, 22 + 33 * i, 90)
    for n, px, py, giro in ((0, 292, 690, 78), (0, 322, 762, 24)):
        poner(n, px, py, giro)
    # el nombre, pequeño y con aire
    letra = ImageFont.truetype(str(Path(__file__).resolve().parents[2] / "fuentes/YujiSyuku-Regular.ttf"), 50 * S)
    g = ImageDraw.Draw(im)
    for i, k in enumerate("天鎖斬月"):
        g.text(((300 + (i - 1.5) * 82) * S, 880 * S), k, font=letra, fill=papel, anchor="mm")
    im.resize((W, H), Image.LANCZOS).save(destino)
