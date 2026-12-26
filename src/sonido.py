"""Sonidos de la liberación, sintetizados a medida y sincronizados con la partitura de Escena.qml.
templo: flauta, maderas, tambor y acero · taiko: solo tambores y acero · acero: metal y silencio."""
import wave
from pathlib import Path
import numpy as np

HZ = 44100
DIR = Path(__file__).resolve().parent / "sonidos"
VARIANTES = ("templo", "taiko", "acero")
VELOCIDADES = {"lenta": 1.0, "normal": 0.82, "rapida": 0.65}


def _ruido(n, semilla, bajo, alto):
    """Ruido limitado a una banda (filtro suave en frecuencia)."""
    x = np.random.default_rng(semilla).standard_normal(n)
    f = np.fft.rfftfreq(n, 1 / HZ)
    forma = 1 / (1 + (bajo / np.maximum(f, 1)) ** 4) / (1 + (f / alto) ** 4)
    y = np.fft.irfft(np.fft.rfft(x) * forma, n)
    return y / (np.abs(y).max() + 1e-9)


def _t(seg):
    return np.arange(int(seg * HZ)) / HZ


def viento(dur):
    t = _t(dur)
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5
    return _ruido(len(t), 1, 250, 900) * env * (0.7 + 0.3 * np.sin(2 * np.pi * 0.7 * t))


def flauta(dur, f0=293.66):
    """Nota tipo shakuhachi: entra por debajo, sube, vibra y sopla."""
    t = _t(dur)
    afina = 1 - 0.06 * np.exp(-t * 7)
    vibrato = 1 + 0.011 * np.sin(2 * np.pi * 5.2 * t) * np.clip((t - 0.35) * 2.5, 0, 1)
    fase = 2 * np.pi * np.cumsum(f0 * afina * vibrato) / HZ
    tono = np.sin(fase) + 0.28 * np.sin(2 * fase) + 0.16 * np.sin(3 * fase)
    soplo = _ruido(len(t), 2, 900, 3500) * (0.5 + 0.9 * np.exp(-t * 9))
    env = np.clip(t / 0.18, 0, 1) * np.clip((dur - t) / 0.5, 0, 1)
    return (tono * 0.6 + soplo * 0.35) * env


def madera(f=1150):
    t = _t(0.35)
    v = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * c) for k, a, c in ((1, .6, 30), (2.02, .35, 46), (3.13, .2, 70), (.5, .2, 24)))
    return v + _ruido(len(t), 3, 1500, 7000) * np.exp(-t * 300) * 0.6


def taiko(f=58, dur=1.8):
    t = _t(dur)
    frec = f * (1 + 1.1 * np.exp(-t * 28))
    fase = 2 * np.pi * np.cumsum(frec) / HZ
    cuerpo = np.sin(fase) * np.exp(-t * 3.0) + 0.45 * np.sin(1.59 * fase) * np.exp(-t * 7) + 0.25 * np.sin(2.31 * fase) * np.exp(-t * 11)
    parche = _ruido(len(t), 4, 60, 900) * np.exp(-t * 24) * 0.9
    return np.tanh((cuerpo + parche) * 1.6)


def rugido(dur):
    t = _t(dur)
    env = np.clip(t / 0.25, 0, 1) * np.exp(-np.clip(t - 0.5, 0, None) * 2.4)
    llama = 0.75 + 0.25 * _ruido(len(t), 6, 6, 22)
    return (_ruido(len(t), 5, 45, 320) + 0.35 * _ruido(len(t), 7, 500, 2200)) * env * llama


def acero(dur=1.9):
    """Silbido de la hoja y el metal que queda cantando."""
    t = _t(dur)
    sil = _ruido(len(t), 8, 2000, 9000) * np.exp(-((t - 0.07) / 0.045) ** 2)
    u = np.clip(t - 0.09, 0, None)
    canto = sum(a * np.sin(2 * np.pi * f * u) * np.exp(-u * c)
                for f, a, c in ((2093, .30, 2.6), (2103, .22, 2.4), (3322, .20, 3.4), (4978, .12, 4.8), (6645, .07, 7)))
    return sil * 1.1 + canto * np.clip(u * 600, 0, 1) * 0.55


def _reverb(x, semilla, cola=1.6, mezcla=0.28):
    t = _t(cola)
    ir = _ruido(len(t), semilla, 120, 5000) * np.exp(-t * 4.2)
    ir[: int(0.018 * HZ)] = 0
    n = len(x) + len(ir)
    y = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(ir, n), n)[: len(x)]
    return x * (1 - mezcla) + y / (np.abs(y).max() + 1e-9) * np.abs(x).max() * mezcla * 1.6


def koto(f, dur=1.6):
    """Cuerda pulsada (Karplus-Strong), como un koto."""
    n, p = int(dur * HZ), int(HZ / f)
    y = np.zeros(n)
    y[:p] = np.random.default_rng(int(f)).uniform(-1, 1, p)
    for i in range(p, n):
        y[i] = 0.996 * (0.62 * y[i - p] + 0.38 * y[i - p - 1])
    return y * np.clip((dur - _t(dur)) / 0.3, 0, 1)


def aspirar(dur):
    """El metal al revés: el aire que se recoge antes del golpe."""
    t = _t(dur)
    return (_ruido(len(t), 9, 800, 6000) * 0.6 + np.sin(2 * np.pi * (500 * t + 700 * t ** 3 / dur ** 2)) * 0.12) * (t / dur) ** 3


def hoja():
    """El tajo: aire que baja de agudo a grave, «shing» brillante y golpe sordo."""
    t = _t(2.2)
    sil = _ruido(len(t), 10, 3000, 12000) * np.exp(-((t - 0.035) / 0.028) ** 2) + _ruido(len(t), 13, 700, 3000) * np.exp(-((t - 0.075) / 0.045) ** 2)
    u = np.clip(t - 0.045, 0, None)
    shing = sum(a * np.sin(2 * np.pi * f * u) * np.exp(-u * c)
                for f, a, c in ((2637, .26, 3.0), (2651, .20, 2.7), (3951, .18, 3.8), (5274, .12, 4.6), (7040, .08, 6.5), (9397, .04, 9)))
    sordo = np.sin(2 * np.pi * np.cumsum(46 + 70 * np.exp(-u * 22)) / HZ) * np.exp(-u * 6.5)
    return sil * 1.3 + (shing * 0.7 + sordo * 0.9) * np.clip(u * 900, 0, 1)


def componer(nombre, velocidad, dur, pausa, partitura):
    """Para los paquetes: partitura(poner, f, taller) coloca sonidos en segundos de la animación."""
    if (DIR / f"{nombre}-{velocidad}-b.wav").exists():
        return
    f = VELOCIDADES[velocidad]
    total = np.zeros(int((dur * f + 1.6) * HZ))

    def poner(seg, onda, vol):
        i = max(0, int(seg * f * HZ))
        n = min(len(onda), len(total) - i)
        if n > 0:
            total[i:i + n] += onda[:n] * vol
    partitura(poner, f, globals())
    _guardar(total, f"{nombre}-{velocidad}", pausa * f)


def crear_minimo(velocidad):
    f = VELOCIDADES[velocidad]
    total = np.zeros(int((2.6 * f + 1.6) * HZ))

    def poner(seg, onda, vol):
        i = int(seg * f * HZ)
        n = min(len(onda), len(total) - i)
        total[i:i + n] += onda[:n] * vol

    # escala japonesa (in): re, mi bemol, sol, la, si bemol
    poner(0.22, koto(293.66), 0.34)        # 卍
    poner(0.44, koto(440.00), 0.34)        # 解
    poner(0.98, madera(1320), 0.34)        # sello
    poner(1.20 - 0.42 / f, aspirar(0.42), 0.34)
    poner(1.20, hoja(), 0.85)
    for k, nota in enumerate((587.33, 622.25, 783.99, 932.33, 880.00)):   # los pétalos
        poner(1.46 + k * 0.13, koto(nota, 1.4), 0.15 - k * 0.012)
    _guardar(total, f"minimo-{velocidad}", 1.08 * f)


def _guardar(total, nombre, pausa):
    izq, der = _reverb(total, 11), _reverb(total, 12)
    st = np.stack([izq, der], axis=1)
    st *= 0.89 / (np.abs(st).max() + 1e-9)
    st[-int(0.3 * HZ):] *= np.linspace(1, 0, int(0.3 * HZ))[:, None]
    DIR.mkdir(exist_ok=True)
    i, fundido = int(pausa * HZ), int(0.08 * HZ)
    antes = st[:i].copy()
    antes[-fundido:] *= np.linspace(1, 0, fundido)[:, None]
    for sufijo, trozo in (("", st), ("-a", antes), ("-b", st[i:])):
        with wave.open(str(DIR / f"{nombre}{sufijo}.wav"), "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(HZ)
            w.writeframes((trozo * 32767).astype("<i2").tobytes())


def crear(variante, velocidad):
    f = VELOCIDADES[velocidad]
    total = np.zeros(int((4.3 * f + 1.6) * HZ))

    def poner(seg, onda, vol):
        i = int(seg * f * HZ)
        n = min(len(onda), len(total) - i)
        total[i:i + n] += onda[:n] * vol

    # tiempos: los mismos de Escena.qml (invoca 1.15, golpe 2.20, corte 3.55)
    if variante == "templo":
        poner(0.00, viento(2.3 * f), 0.16)
        poner(0.30, flauta(1.75 * f), 0.26)
        poner(1.15, madera(1150), 0.45)
        poner(1.65, madera(1240), 0.55)
        poner(2.20, taiko(56, 2.0), 0.95)
        poner(2.29, rugido(1.6 * f), 0.42)
        poner(3.52, acero(), 0.55)
        poner(3.62, taiko(44, 1.2), 0.55)
    elif variante == "taiko":
        for seg, vol, nota in ((0.45, .30, 70), (1.15, .45, 68), (1.60, .50, 68), (1.88, .34, 92), (2.02, .42, 92)):
            poner(seg, taiko(nota, 0.9), vol)
        poner(2.20, taiko(50, 2.2), 1.0)
        poner(2.29, rugido(1.4 * f), 0.30)
        poner(3.52, acero(1.3), 0.40)
        poner(3.62, taiko(44, 1.4), 0.75)
    else:  # acero
        poner(0.45, acero(1.6) [::-1], 0.14)
        poner(1.15, madera(1900), 0.20)
        poner(2.10, acero(1.9), 0.55)
        poner(2.20, taiko(46, 1.6), 0.60)
        poner(3.52, acero(), 0.70)

    _guardar(total, f"{variante}-{velocidad}", 2.15 * f)


def crear_todos():
    for v in VARIANTES:
        for vel in VELOCIDADES:
            if not (DIR / f"{v}-{vel}-b.wav").exists():
                crear(v, vel)
    for vel in VELOCIDADES:
        if not (DIR / f"minimo-{vel}-b.wav").exists():
            crear_minimo(vel)
