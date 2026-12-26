"""Paquetes de Bankai: qué trae cada uno, si es válido y cómo pasar de uno a otro sin dejar nada a medias.

Los incluidos (junto al programa) pueden llevar código: animación, piezas y sonido.
Los tuyos (~/.config/bankai-rice/paquetes) solo llevan datos: nunca se ejecuta nada de ellos.
"""
import fcntl, importlib.util, json, os, re, sys, time
from contextlib import contextmanager
from pathlib import Path
from rutas import APP, CONF, STATE

INCLUIDOS = APP / "bankai"
PROPIOS = CONF / "paquetes"
GUARDADO = CONF / "por-paquete"            # tus retoques de cada paquete
ACTIVO = CONF / "paquete.txt"
DIARIO = STATE / "cambio.json"             # existe solo mientras se está cambiando
DE_FABRICA = "yozakura-issen"
# lo que cada paquete tiene por separado
ARCHIVOS = ("colores.txt", "bankai-nombre.txt", "fondo-bloqueo.txt", "bankai.txt", "iconos.txt")
ICONOS = "cafe musica codigo juego libro corazon luna sol flor gato espada estrella cadena hoja llama".split()     # los del reloj
ID = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
COLOR = re.compile(r"#[0-9a-fA-F]{6}")
VENTANAS = {"redondeo": (0, 30, 2), "hueco": (0, 40, 6), "margen": (0, 80, 14), "borde": (0, 10, 1), "ritmo": (1, 10, 4)}


class PaqueteInvalido(Exception):
    pass


def escribir(ruta, texto):
    """Escribe entero o nada: un corte de luz no deja el archivo a medias."""
    ruta.parent.mkdir(parents=True, exist_ok=True)
    tmp = ruta.with_name(f".{ruta.name}.{os.getpid()}")
    with open(tmp, "w") as f:
        f.write(texto); f.flush(); os.fsync(f.fileno())
    os.replace(tmp, ruta)


def _luz(h):
    v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = (x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v)
    return .2126 * r + .7152 * g + .0722 * b


def contraste(a, b):
    x, y = sorted((_luz(a), _luz(b)), reverse=True)
    return (x + .05) / (y + .05)


ESCENAS = {"minimo": "EscenaMinima.qml", "clasico": "Escena.qml"}     # las dos versiones de cada animación
COLORES_BARRA = ("primary", "on_primary", "secondary", "tertiary", "surface", "surface_container", "on_surface", "on_surface_variant")


def _diseno_valido(d):
    corto = lambda x, n: isinstance(x, str) and 0 < len(x) <= n and x.isprintable()
    return (isinstance(d, dict) and corto(d.get("nombre"), 24) and isinstance(d.get("piezas"), list) and 1 <= len(d["piezas"]) <= 5
            and all(isinstance(x, dict) and corto(x.get("texto"), 24) and x.get("color") in COLORES_BARRA
                    and x.get("letra", "mincho") in ("mincho", "pincel")
                    and all(x[k] in COLORES_BARRA for k in ("placa", "filo") if k in x) for x in d["piezas"]))


def leer(ident, claves_color=None):
    """Devuelve el paquete ya comprobado o lanza PaqueteInvalido con el motivo."""
    def mal(por):
        raise PaqueteInvalido(f"{ident}: {por}")
    if not isinstance(ident, str) or not ID.fullmatch(ident):
        mal("nombre no válido (minúsculas, números y guiones)")
    incluido = (INCLUIDOS / ident / "paquete.json").is_file()
    d = (INCLUIDOS if incluido else PROPIOS) / ident
    try:
        p = json.loads((d / "paquete.json").read_text())
    except FileNotFoundError:
        mal("no existe")
    except (ValueError, OSError) as e:
        mal(f"paquete.json no se puede leer ({e})")
    if not isinstance(p, dict) or p.get("formato") != 1:
        mal("formato desconocido: hace falta otra versión de Bankai Rice")
    for k in ("nombre", "lectura"):
        if not isinstance(p.get(k), str) or not 0 < len(p[k]) <= 40 or "\n" in p[k]:
            mal(f"falta «{k}» o no es un texto corto de una línea")
    col = p.setdefault("colores", {})
    if not isinstance(col, dict):
        mal("«colores» no es una lista de colores")
    for k, v in col.items():
        if claves_color is not None and k not in claves_color:
            mal(f"color desconocido: {k}")
        if v != "auto" and not (isinstance(v, str) and COLOR.fullmatch(v)):
            mal(f"el color «{k}» no es #rrggbb")
    ven = p.setdefault("ventanas", {})
    if not isinstance(ven, dict) or set(ven) - set(VENTANAS):
        mal("«ventanas» tiene ajustes desconocidos")
    for k, (lo, hi, base) in VENTANAS.items():
        v = ven.setdefault(k, base)
        if type(v) is not int or not lo <= v <= hi:
            mal(f"ventanas.{k} debe ser un entero entre {lo} y {hi}")
    f = p.setdefault("fondo", "luna")
    if f not in ("luna", "enso", "sakura") and not (f == "propio" and incluido):
        mal("fondo desconocido")
    a = p.setdefault("animacion", None)
    if a is not None:
        if not incluido:
            mal("los paquetes propios no pueden traer animación, solo datos")
        if not isinstance(a, dict) or set(a) != set(ESCENAS):
            mal("«animacion» necesita sus dos versiones: minimo y clasico")
        for estilo, archivo in ESCENAS.items():
            try:
                pausa, corte, fin = (float(a[estilo][k]) for k in ("pausa", "corte", "fin"))
            except (KeyError, TypeError, ValueError):
                mal(f"a la animación «{estilo}» le faltan tiempos")
            if not 0 < pausa <= corte < fin <= 6:
                mal(f"los tiempos de la animación «{estilo}» no tienen sentido")
            if not (d / archivo).is_file():
                mal(f"falta {archivo}")
        if not (d / "piezas.py").is_file():
            mal("falta piezas.py")
    for k, archivo in (("reloj", "Reloj.qml"), ("espacio", "Espacio.qml")):
        if p.setdefault(k, False) not in (True, False) or p[k] and not (incluido and (d / archivo).is_file()):
            mal(f"«{k}» solo puede ser true en un paquete incluido que traiga {archivo}")
    bl = p.setdefault("bloqueo", None)          # círculo del fondo propio donde va la hora: x en anchos, y y radio en altos
    if bl is not None and not (isinstance(bl, dict) and set(bl) == {"x", "y", "radio"}
                               and all(type(v) in (int, float) and .05 <= v <= .95 for v in bl.values())):
        mal("«bloqueo» debe llevar x, y y radio, cada uno entre 0.05 y 0.95")
    ic = p.setdefault("iconos", ["cafe", "musica", "codigo"])
    if not isinstance(ic, list) or len(ic) > 4 or not all(isinstance(x, str) and (x in ICONOS or len(x) == 1 and x.isprintable() and x != ";") for x in ic):
        mal("«iconos» debe ser una lista de hasta 4 iconos incluidos o letras")
    b = p.setdefault("barra", [])
    if not isinstance(b, list) or len(b) > 9 or not all(map(_diseno_valido, b)):
        mal("«barra» debe ser una lista de hasta 9 diseños: nombre y de 1 a 5 piezas con texto corto y colores del tema")
    t = p.setdefault("terminal", {})
    if not isinstance(t, dict) or t.setdefault("color", "yellow") not in ("red", "green", "yellow", "blue", "magenta", "cyan", "white") \
            or not isinstance(t.setdefault("lema", "tu espada está lista"), str) or len(t["lema"]) > 40 or not t["lema"].isprintable() or set("{}") & set(t["lema"] + p["nombre"]) \
            or t.setdefault("sobrio", False) not in (True, False):
        mal("«terminal» necesita un color ANSI y un lema corto, sin llaves")
    p.update(id=ident, carpeta=d, incluido=incluido)
    return p


def listar(claves_color=None):
    """(válidos, {id: motivo}) — uno roto no impide usar los demás."""
    buenos, malos = [], {}
    ids = {c.name for r in (INCLUIDOS, PROPIOS) if r.is_dir() for c in r.iterdir() if c.is_dir() and not c.name.startswith((".", "_"))}
    for i in sorted(ids, key=lambda x: (x != DE_FABRICA, x)):
        try:
            buenos.append(leer(i, claves_color))
        except PaqueteInvalido as e:
            malos[i] = str(e)
    return buenos, malos


def activo():
    """El paquete puesto. Si está dañado o ya no existe, el de fábrica: apagar el tema siempre debe funcionar."""
    try:
        return leer(ACTIVO.read_text().strip())
    except (OSError, PaqueteInvalido) as e:
        if ACTIVO.exists():
            print(f"aviso: {e}; uso el paquete de fábrica", file=sys.stderr)
        return leer(DE_FABRICA)


def piezas(p):
    """El módulo de Python de un paquete incluido (None si no trae)."""
    f = p["carpeta"] / "piezas.py"
    if not p["incluido"] or not f.is_file():
        return None
    spec = importlib.util.spec_from_file_location("piezas_" + p["id"].replace("-", "_"), f)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


@contextmanager
def cerrojo(espera=60):
    """Una sola orden a la vez: dos clics seguidos no se pisan."""
    with open(STATE / "cerrojo", "w") as f:
        limite = time.monotonic() + espera
        while True:
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.monotonic() > limite:
                    raise SystemExit("Otra orden de Bankai Rice sigue en marcha. Prueba en un momento.")
                time.sleep(.1)
        yield


def _foto():
    return {n: (CONF / n).read_text() if (CONF / n).exists() else None for n in (*ARCHIVOS, ACTIVO.name)}


def _volver(foto):
    for n, texto in foto.items():
        if n in (*ARCHIVOS, ACTIVO.name):
            (CONF / n).unlink(missing_ok=True) if texto is None else escribir(CONF / n, texto)


def recuperar():
    """Si el cambio anterior se cortó a medias, vuelve a como estaba. Devuelve si hizo falta."""
    if not DIARIO.exists():
        return False
    try:
        _volver(json.loads(DIARIO.read_text()))
    except (ValueError, AttributeError):
        pass            # el diario se escribe entero antes de tocar nada: si está roto, no se tocó nada
    DIARIO.unlink()
    return True


def texto_iconos(p):
    return ("; Iconos del reloj: uno por línea, hasta cuatro. Se ven al guardar.\n"
            "; Incluidos: " + " ".join(ICONOS) + "\n"
            "; También: un kanji o letra (侍), la ruta de una imagen (~/Imágenes/mi.svg) o \"ninguno\".\n"
            + "\n".join(p["iconos"] or ["ninguno"]) + "\n")


def cambiar(nuevo, colores_txt, aplicar):
    """Pone «nuevo». colores_txt: su colores.txt de fábrica. aplicar(): True si el escritorio lo aceptó.
    Si algo falla, devuelve los archivos y el escritorio a como estaban."""
    antes = _foto()
    viejo = activo()["id"]
    escribir(DIARIO, json.dumps(antes, ensure_ascii=False))
    defecto = {"colores.txt": colores_txt,
               "bankai-nombre.txt": f"; Nombre de tu Bankai: kanji en la primera línea, lectura en la segunda.\n{nuevo['nombre']}\n{nuevo['lectura']}\n",
               "iconos.txt": texto_iconos(nuevo),
               "bankai.txt": "1\n" if nuevo["barra"] else "4\n",
               "fondo-bloqueo.txt": "; Fondo de la pantalla de bloqueo con el tema puesto. Última línea:\n"
                                    "; propio (el del paquete, si trae) · luna · enso · sakura · seleccionado (el de Noctalia) · /ruta/a/tu/imagen\n"
                                    f"{nuevo['fondo']}\n"}
    try:
        for n in ARCHIVOS:
            if antes[n] is not None:
                escribir(GUARDADO / viejo / n, antes[n])
            mio = GUARDADO / nuevo["id"] / n
            escribir(CONF / n, mio.read_text() if mio.exists() else defecto[n])
        escribir(ACTIVO, nuevo["id"] + "\n")
        bien = aplicar()
    except BaseException:
        _volver(antes)
        DIARIO.unlink(missing_ok=True)
        aplicar()
        raise
    if not bien:
        _volver(antes)
        aplicar()
    DIARIO.unlink(missing_ok=True)
    return bien
