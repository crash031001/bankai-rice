"""Colores propios para Dolphin (esquema KDE) y carpetas teñidas."""
import os, re, shutil, subprocess
from urllib.parse import unquote, urlparse
from pathlib import Path

H = Path.home()
ESQUEMA = H / ".local/share/color-schemes/BankaiRice.colors"
NOMBRE_ICONOS = "bankai-rice-iconos"
ICONOS = H / ".local/share/icons" / NOMBRE_ICONOS


def base_iconos():
    """Carpeta de iconos de partida para teñir (hace falta uno con carpetas en SVG escalable)."""
    for tema in ("kora-pgrey", "kora"):
        for raiz in (H / ".local/share/icons", Path("/usr/share/icons")):
            d = raiz / tema / "places/scalable"
            if (d / "folder.svg").exists():
                return d
    return None
RC = ["--file", "dolphinrc", "--group", "UiSettings", "--key", "ColorScheme"]


def esquema_actual():
    if not shutil.which("kreadconfig6"):
        return ""
    return subprocess.run(["kreadconfig6", *RC], capture_output=True, text=True).stdout.strip()


def _rgb(h):
    return tuple(bytes.fromhex(h[1:]))


def esquema(c):
    t = lambda h: ",".join(map(str, _rgb(h)))
    def grupo(nombre, fondo, texto=c["dol_texto"], alterno=None):
        sel = c["dol_seleccion"]
        claves = dict(BackgroundAlternate=alterno or fondo, BackgroundNormal=fondo, DecorationFocus=sel,
                      DecorationHover=sel, ForegroundActive=c["acento"], ForegroundInactive=c["texto_suave"],
                      ForegroundLink=c["acento"], ForegroundNegative=c["error"], ForegroundNeutral=c["terciario"],
                      ForegroundNormal=texto, ForegroundPositive=c["secundario"], ForegroundVisited=c["terciario"])
        return f"[{nombre}]\n" + "".join(f"{k}={t(v)}\n" for k, v in claves.items())
    r, g, b = _rgb(c["dol_seleccion"])
    sobre = c["fondo"] if 0.299 * r + 0.587 * g + 0.114 * b > 110 else "#f2eedc"
    partes = [
        grupo("Colors:View", c["dol_fondo"]),             # zona de archivos
        grupo("Colors:Window", c["dol_lateral"]),         # barra lateral y marco
        grupo("Colors:Header", c["dol_barra"]),           # barra de herramientas
        grupo("Colors:Header][Inactive", c["dol_barra"]),
        grupo("Colors:Button", c["panel"]),
        grupo("Colors:Selection", c["dol_seleccion"], sobre),
        grupo("Colors:Tooltip", c["panel"]),
        grupo("Colors:Complementary", c["dol_barra"]),
        f"[General]\nColorScheme=BankaiRice\nName=BankaiRice\n",
        "[WM]\n" + "".join(f"{k}={t(v)}\n" for k, v in dict(
            activeBackground=c["dol_barra"], activeForeground=c["dol_texto"],
            inactiveBackground=c["dol_barra"], inactiveForeground=c["texto_suave"]).items()),
    ]
    ESQUEMA.parent.mkdir(parents=True, exist_ok=True)
    ESQUEMA.write_text("\n".join(partes))


def _tenir(svg, color):
    """Cambia los tonos del cuerpo de la carpeta por el color elegido, respetando su sombreado."""
    base = _rgb(color)
    def nuevo(r, g, b):
        luz = 0.299 * r + 0.587 * g + 0.114 * b
        if luz > 215 or luz < 25:          # blancos y negros de los dibujos: intactos
            return None
        k = luz / 140
        if k <= 1:
            return tuple(round(v * (0.35 + 0.65 * k)) for v in base)
        return tuple(round(v + (255 - v) * min(1, k - 1) * 0.6) for v in base)
    def cambia_rgb(m):
        n = nuevo(*map(int, m.groups()))
        return m.group(0) if n is None else "rgb(%d,%d,%d)" % n
    def cambia_hex(m):
        n = nuevo(*bytes.fromhex(m.group(1)))
        return m.group(0) if n is None else "#%02x%02x%02x" % n
    svg = re.sub(r"rgb\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\)", cambia_rgb, svg)
    return re.sub(r"#([0-9a-fA-F]{6})\b", cambia_hex, svg)


def carpetas(color):
    base = base_iconos()
    if not base:
        return
    destino = ICONOS / "places/scalable"
    shutil.rmtree(ICONOS, ignore_errors=True)
    destino.mkdir(parents=True)
    for f in base.glob("*.svg"):
        if not f.name.startswith(("folder", "user-", "desktop", "inode")) or "trash" in f.name:
            continue
        if f.is_symlink() and "/" not in str(f.readlink()):
            (destino / f.name).symlink_to(f.readlink())
        else:
            (destino / f.name).write_text(_tenir(f.read_text(), color))
    # carpetas con icono propio puesto con otro tema ("default-folder-github", etc.)
    for f in (H / ".local/share/icons/Tela-circle-nord/scalable/places").glob("default-folder-*.svg"):
        equivalente = f.name.removeprefix("default-")
        if not (destino / equivalente).exists():
            equivalente = "folder.svg"
        if not (destino / f.name).exists():
            (destino / f.name).symlink_to(equivalente)
    (ICONOS / "index.theme").write_text(
        "[Icon Theme]\nName=Bankai Rice\nInherits=" + base.parents[1].name + ",breeze,hicolor\nDirectories=places/scalable\n\n"
        "[places/scalable]\nContext=Places\nSize=48\nMinSize=16\nMaxSize=512\nType=Scalable\n")


def olvidar_miniaturas():
    """Borra las miniaturas guardadas de CARPETAS (se regeneran solas con los iconos actuales)."""
    from PIL import Image
    for png in (H / ".cache/thumbnails").glob("*/*.png"):
        try:
            with Image.open(png) as im:
                uri = im.info.get("Thumb::URI", "")
            if uri.startswith("file://") and os.path.isdir(unquote(urlparse(uri).path)):
                png.unlink()
        except OSError:
            pass


def aplicar(c):
    if not shutil.which("kwriteconfig6"):
        return
    esquema(c)
    carpetas(c["dol_carpetas"])
    olvidar_miniaturas()
    subprocess.run(["kwriteconfig6", *RC, "BankaiRice"])


def quitar(anterior):
    if anterior is not None and shutil.which("kwriteconfig6"):
        subprocess.run(["kwriteconfig6", *RC, *([anterior] if anterior else ["--delete"])])
    ESQUEMA.unlink(missing_ok=True)
    shutil.rmtree(ICONOS, ignore_errors=True)
    olvidar_miniaturas()
