#!/usr/bin/env python3
"""Bankai Rice: interruptor del tema.  Uso: tema.py [alternar|activar|desactivar|aplicar|paquetes|paquete X|fondo X|bankai N|estilo minimo/clasico|iconos A B C|inicializar]

Al activar guarda una foto de lo que va a tocar en ~/.local/state/bankai-rice/antes.json
y al desactivar lo devuelve tal cual. Solo restaura esas claves: lo demás que cambies
mientras el tema está puesto se conserva.
"""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile, wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from PIL import Image
import dolphin, efectos, ff, figura, fondo, paquetes, sonido, trazo
from rutas import APP, CONF, STATE

H = Path.home()
AQUI = Path(__file__).resolve().parent
COLORES_TXT = CONF / "colores.txt"
ESTADO = STATE / "antes.json"
PALETA = H / ".config/noctalia/palettes/BankaiRice.json"
HYPR = H / ".config/hypr"
JAPON_LUA = HYPR / "bankai-rice.lua"
FASTFETCH = H / ".config/fastfetch/config.jsonc"
QT6CT = H / ".config/qt6ct/qt6ct.conf"  # lo usa el proceso que dibuja las miniaturas
GTK_INIS = [H / ".config/gtk-3.0/settings.ini", H / ".config/gtk-4.0/settings.ini"]
FUENTES = H / ".local/share/fonts/bankai-rice"
SONIDOS = H / ".local/share/sounds/bankai-rice"
KANJI = "一二三四五六七八九十"
ICONOS = dolphin.NOMBRE_ICONOS
RELOJ = APP / "reloj/shell.qml"
FUENTE = "Zen Kaku Gothic New"


def run(*a):
    if not shutil.which(a[0]):
        return ""   # programa opcional que no está instalado
    r = subprocess.run(a, capture_output=True, text=True)
    if r.returncode or r.stdout.startswith("error"):
        print("aviso:", " ".join(a), r.stdout, r.stderr, file=sys.stderr)
    return r.stdout.strip()


def avisar(texto):
    if shutil.which("notify-send"):
        subprocess.run(["notify-send", "-a", "Bankai Rice", "Bankai Rice", texto])


# ---------- ajustes de Noctalia (siempre con sus propias órdenes) ----------
def get(ruta):
    r = subprocess.run(["noctalia", "msg", "config-get", ruta], capture_output=True, text=True)
    out = r.stdout.strip()
    return None if r.returncode or out.startswith("error") or not out else out

def cset(ruta, valor):
    """valor: texto TOML, o un dato de Python que se convierte."""
    run("noctalia", "msg", "config-set", ruta, valor if isinstance(valor, str) else json.dumps(valor, ensure_ascii=False))

def orden_bloqueo():
    return re.findall(r"'([^']*)'|\"([^\"]*)\"", get("lockscreen_widgets.widget_order") or "")


# ---------- colores ----------
# (grupo, clave, nombre, valor de fábrica). "auto" = se calcula a partir de otros.
COLORES = [
    ("Acentos", "acento", "Acento principal", "#e8919d"),
    ("Acentos", "sobre_acento", "Texto encima del acento", "auto"),
    ("Acentos", "secundario", "Secundario", "#f2cdd0"),
    ("Acentos", "terciario", "Terciario", "#7e9cd8"),
    ("Acentos", "resalte", "Resalte al pasar el ratón", "auto"),
    ("Acentos", "error", "Avisos y errores", "#c34043"),
    ("Fondos y texto", "fondo", "Fondo de barras, paneles y apps", "#201a1f"),
    ("Fondos y texto", "panel", "Tarjetas y cápsulas", "#2d242b"),
    ("Fondos y texto", "texto", "Texto principal", "#f0e1e4"),
    ("Fondos y texto", "texto_suave", "Texto secundario", "#d9bfc4"),
    ("Fondos y texto", "borde", "Líneas y bordes", "#5e4a55"),
    ("Ventanas", "ventana_activa", "Borde de la ventana activa", "auto"),
    ("Ventanas", "ventana_inactiva", "Borde de las demás ventanas", "auto"),
    ("Dolphin (ciérralo y ábrelo para ver los cambios)", "dol_fondo", "Fondo de los archivos", "auto"),
    ("Dolphin (ciérralo y ábrelo para ver los cambios)", "dol_lateral", "Barra lateral", "auto"),
    ("Dolphin (ciérralo y ábrelo para ver los cambios)", "dol_barra", "Barra de herramientas", "auto"),
    ("Dolphin (ciérralo y ábrelo para ver los cambios)", "dol_texto", "Texto", "auto"),
    ("Dolphin (ciérralo y ábrelo para ver los cambios)", "dol_seleccion", "Selección y resalte", "auto"),
    ("Dolphin (ciérralo y ábrelo para ver los cambios)", "dol_carpetas", "Carpetas", "auto"),
    ("Terminal", "term_fondo", "Fondo de la terminal", "auto"),
    ("Terminal", "term_texto", "Texto de la terminal", "auto"),
    ("Terminal", "term_cursor", "Cursor", "auto"),
    ("Terminal", "term_seleccion", "Selección", "#2d4f67"),
]
for _n, _nombre, _a, _b in (("negro", "Negro", "#090618", "#727169"), ("rojo", "Rojo", "#c34043", "#e82424"),
                            ("verde", "Verde", "#76946a", "#98bb6c"), ("amarillo", "Amarillo", "auto", "auto"),
                            ("azul", "Azul", "#7e9cd8", "#7fb4ca"), ("magenta", "Magenta", "#957fb8", "#938aa9"),
                            ("cian", "Cian", "#6a9589", "#7aa89f"), ("blanco", "Blanco", "#c8c093", "#dcd7ba")):
    COLORES.append(("Terminal: 16 colores", f"ansi_{_n}", _nombre, _a))
    COLORES.append(("Terminal: 16 colores", f"ansi_{_n}_claro", f"{_nombre} brillante", _b))
BASE = {c: v for _, c, _, v in COLORES}
PAQUETE = paquetes.activo()
FABRICA = {**BASE, **PAQUETE["colores"]}     # los colores de fábrica son los del paquete puesto
HEX = re.compile(r"#?([0-9a-fA-F]{6})")

def mezcla(a, b, t):
    x, y = (bytes.fromhex(c[1:]) for c in (a, b))
    return "#" + "".join(f"{round(i + (j - i) * t):02x}" for i, j in zip(x, y))

def leer_colores(archivo=COLORES_TXT):
    elegidos = dict(FABRICA)
    if archivo.exists():
        for l in archivo.read_text().splitlines():
            m = re.match(r"\s*(\w+)\s*=\s*(auto|#?[0-9a-fA-F]{6})\b", l)
            if m and m.group(1) in FABRICA:
                v = m.group(2).lower()
                elegidos[m.group(1)] = v if v == "auto" else "#" + v.lstrip("#")
    return elegidos

def texto_colores(col):
    lineas = ["; Colores de Bankai Rice. Formato: nombre = #rrggbb  (o \"auto\").",
              "; Tras editar a mano: abre \"Colores del tema\" y pulsa \"Aplicar\"."]
    grupo = None
    for g, c, nombre, _ in COLORES:
        if g != grupo:
            grupo = g
            lineas += ["", f"; --- {g} ---"]
        lineas.append(f"{c:<18} = {col[c]:<8} ; {nombre}")
    return "\n".join(lineas) + "\n"

def escribir_colores(col, archivo=COLORES_TXT):
    paquetes.escribir(archivo, texto_colores(col))

def resolver(col):
    """Sustituye cada "auto" por su color real."""
    c = dict(col)
    def auto(clave, valor):
        if c[clave] == "auto":
            c[clave] = valor
    r, g, b = bytes.fromhex(c["acento"][1:])
    auto("sobre_acento", c["fondo"] if 0.299 * r + 0.587 * g + 0.114 * b > 110 else "#f2eedc")
    auto("resalte", mezcla(c["acento"], "#ffffff", .2))
    auto("ventana_activa", c["acento"])
    auto("ventana_inactiva", c["fondo"])
    for clave, origen in (("dol_fondo", "fondo"), ("dol_lateral", "fondo"), ("dol_barra", "fondo"),
                          ("dol_texto", "texto"), ("dol_seleccion", "acento"), ("dol_carpetas", "acento")):
        auto(clave, c[origen])
    auto("term_fondo", c["fondo"])
    auto("term_texto", c["texto"])
    auto("term_cursor", c["acento"])
    auto("ansi_amarillo", c["acento"])
    auto("ansi_amarillo_claro", mezcla(c["acento"], "#ffffff", .25))
    return c

def escribir_paleta(c):
    nombres = dict(zip(("black", "red", "green", "yellow", "blue", "magenta", "cyan", "white"),
                       ("negro", "rojo", "verde", "amarillo", "azul", "magenta", "cian", "blanco")))
    dark = dict(primary=c["acento"], on_primary=c["sobre_acento"], secondary=c["secundario"], on_secondary=c["fondo"],
                tertiary=c["terciario"], on_tertiary=c["fondo"], error=c["error"], on_error="#f2eedc",
                surface=c["fondo"], on_surface=c["texto"], surface_container=c["panel"],
                on_surface_variant=c["texto_suave"], outline_variant=c["borde"],
                hover=c["resalte"], on_hover=c["sobre_acento"],
                terminal=dict(background=c["term_fondo"], foreground=c["term_texto"], cursor=c["term_cursor"],
                              cursor_text=c["term_fondo"], selection_bg=c["term_seleccion"], selection_fg=c["term_texto"],
                              normal={en: c[f"ansi_{es}"] for en, es in nombres.items()},
                              bright={en: c[f"ansi_{es}_claro"] for en, es in nombres.items()}))
    PALETA.parent.mkdir(parents=True, exist_ok=True)
    PALETA.write_text(json.dumps({"version": 2, "dark": dark}, indent=2))

def aura_lua(c):
    return ('-- aura de presión espiritual en la ventana activa (quieta: no gasta al redibujar)\n'
            'hl.config({ decoration = { shadow = { enabled = true, range = 24, render_power = 3, '
            f'color = "rgba({c["ventana_activa"][1:]}70)", color_inactive = "rgba(00000055)" }} }} }})\n')

def preparar_liberacion(c, bloqueo_info):
    """Colores, figura y fondo que usa la animación que espera cargada."""
    d = AQUI / "liberacion"
    papel = mezcla(c["texto"], "#ffffff", .3)
    for parte in ("pies", "cuerpo", "pelo"):
        (d / f"figura-{parte}.svg").write_text(figura.svg(c["acento"], papel, parte=parte, ancho=900))
    (d / "figura-suelo.svg").write_text(figura.svg(c["acento"], papel, parte="suelo", ancho=2200))
    (d / "figura-cola.svg").unlink(missing_ok=True)      # de versiones anteriores
    figura.halo(figura.svg(c["acento"], papel, roca=False, ancho=900), d / "figura-halo.png")
    trazo.crear(d, c["acento"], papel)
    cfg = {"acento": c["acento"], "tinta": mezcla(c["fondo"], "#000000", .35), "papel": papel, "base": c["fondo"], **bloqueo_info}
    if PAQUETE["reloj"]:
        cfg["reloj"] = PAQUETE["id"]
    if PAQUETE["espacio"]:
        cfg["espacio"] = PAQUETE["id"]
    if PAQUETE["animacion"]:
        cfg["propia"] = {"id": PAQUETE["id"], **PAQUETE["animacion"]}
        preparar_piezas(PAQUETE, cfg)
    paquetes.escribir(d / "config.json", json.dumps(cfg, ensure_ascii=False))

def preparar_piezas(p, cfg):
    """Imágenes y sonidos de la animación de un paquete, con sus colores."""
    m = paquetes.piezas(p)
    m.crear(p["carpeta"] / "gen", cfg)
    for estilo, partitura in getattr(m, "PARTITURAS", {}).items():
        a = p["animacion"][estilo]
        for vel in sonido.VELOCIDADES:
            sonido.componer(f"{p['id']}-{estilo}", vel, a["fin"], a["pausa"], partitura)

# Al encender, el cursor no se ve hasta que termina la entrada (lo devuelve shell.qml).
# Solo si Hyprland acaba de nacer: así recargar la configuración nunca lo esconde.
CURSOR_LUA = """-- al encender, sin cursor suelto sobre negro: vuelve al acabar la entrada (o a los 16 s, pase lo que pase)
local function recien_nacido()
    local f, u = io.open("/proc/self/stat"), io.open("/proc/uptime")
    if not f or not u then return false end
    local s, ahora, n, nacio = f:read("a"), u:read("n"), 0, nil
    f:close(); u:close()
    for campo in (s:match("^.*%) (.*)$") or ""):gmatch("%S+") do
        n = n + 1
        if n == 20 then nacio = tonumber(campo) / 100 end
    end
    return nacio ~= nil and ahora ~= nil and ahora - nacio < 2
end
if recien_nacido() then
    hl.config({ cursor = { invisible = true } })
    hl.on("hyprland.start", function()
        hl.timer(function() hl.config({ cursor = { invisible = false } }) end, { timeout = 16000, type = "oneshot" })
    end)
end
"""

def lua_japon(c):
    return lua_ventanas() + CURSOR_LUA + ('-- la liberación del Bankai aparece sin fundido y espera cargada\n'
                  'hl.layer_rule({ name = "bankai", match = { namespace = "^bankai$" }, no_anim = true })\n'
                  f'hl.on("hyprland.start", function() hl.exec_cmd("env BANKAI_ENTRADA=1 qs -n -d -p {AQUI / "liberacion/shell.qml"}") end)\n'
                  f'hl.on("hyprland.start", function() hl.exec_cmd("qs -n -d -p {RELOJ}") end)\n'
                  '-- al encender no asoma el fondo de fábrica de Hyprland\n'
                  'hl.config({ misc = { disable_hyprland_logo = true, disable_splash_rendering = true, force_default_wallpaper = 0, '
                  f'background_color = "rgb({fondo.borde(c)[1:]})" }} }})\n') + ('-- bordes de ventana\nhl.config({ general = { col = { '
                  f'active_border = "rgb({c["ventana_activa"][1:]})", inactive_border = "rgb({c["ventana_inactiva"][1:]})"'
                  ' } } })\n') + (aura_lua(c) if efectos.opciones()["aura"] else "")

def aplicar_paleta():
    c = resolver(leer_colores())
    antes = json.loads(ESTADO.read_text())
    if "dolphin" not in antes:  # anotar el esquema que tenía Dolphin antes de cambiarlo
        antes["dolphin"] = dolphin.esquema_actual()
        paquetes.escribir(ESTADO, json.dumps(antes, ensure_ascii=False, indent=2))
    if "qt6ct_iconos" not in antes and dolphin.base_iconos():
        antes["qt6ct_iconos"] = ini_linea(QT6CT, "icon_theme")
        paquetes.escribir(ESTADO, json.dumps(antes, ensure_ascii=False, indent=2))
    if dolphin.base_iconos():
        ini_poner(QT6CT, "icon_theme", ICONOS)
    dolphin.aplicar(c)
    escribir_paleta(c)
    if shutil.which("fastfetch"):
        ff.configs(PAQUETE)
        ff.ilustrar(c, getattr(paquetes.piezas(PAQUETE), "ilustrar", None))
    centro = re.findall(r"""['"]([^'"]+)['"]""", get(f"bar.{barra()}.center") or "")
    if centro and all(w.startswith("bankai") for w in centro):     # si has puesto ahí otra cosa, es tuya
        cset(f"bar.{barra()}.center", crear_bankai())
    tema_sonido = crear_sonido()
    if "bankai-rice" in (get("audio.sound_theme") or ""):     # si has elegido otro, se queda
        cset("audio.sound_theme", json.dumps(tema_sonido))
    efectos.aplicar(c)
    preparar_liberacion(c, poner_fondo(c))
    colocar_bloqueo(antes)
    JAPON_LUA.write_text(lua_japon(c))
    run("noctalia", "msg", "color-scheme-set", "custom", "BankaiRice")
    run("noctalia", "msg", "templates-apply")


# ---------- piezas del tema ----------
LUA = """-- Generado por Bankai Rice. Se borra al desactivarlo.
hl.config({
    general = { gaps_in = 6, gaps_out = 14, border_size = 1 },
    decoration = { rounding = 2 },
})
-- movimiento suave y sin rebote
hl.curve("ma", { type = "bezier", points = { {0.22, 1}, {0.36, 1} } })
hl.animation({ leaf = "global",              enabled = true, speed = 4, bezier = "ma" })
hl.animation({ leaf = "windows",             enabled = true, speed = 4, bezier = "ma", style = "popin 94%" })
hl.animation({ leaf = "workspaces",          enabled = true, speed = 5, bezier = "ma", style = "slidefade 15%" })
hl.animation({ leaf = "specialWorkspaceIn",  enabled = true, speed = 4, bezier = "ma", style = "fade" })
hl.animation({ leaf = "specialWorkspaceOut", enabled = true, speed = 4, bezier = "ma", style = "fade" })
-- nombres en kanji (también tras reiniciar)
for i, k in ipairs({ "一", "二", "三", "四", "五", "六", "七", "八", "九", "十" }) do
    hl.workspace_rule({ workspace = tostring(i), default_name = k })
end
"""
GANCHO = ('\n-- Bankai Rice (solo si está activado)\n'
          'if io.open(os.getenv("HOME") .. "/.config/hypr/bankai-rice.lua") then require("bankai-rice") end\n')

def lua_ventanas():
    """La forma y el ritmo de las ventanas los marca el paquete (enteros ya comprobados)."""
    v, s = PAQUETE["ventanas"], LUA
    for de, a in (("gaps_in = 6", f"gaps_in = {v['hueco']}"), ("gaps_out = 14", f"gaps_out = {v['margen']}"),
                  ("border_size = 1", f"border_size = {v['borde']}"), ("rounding = 2", f"rounding = {v['redondeo']}"),
                  ("speed = 5", f"speed = {v['ritmo'] + 1}"), ("speed = 4", f"speed = {v['ritmo']}")):
        s = s.replace(de, a)
    return s

def _json(*a):
    try:
        return json.loads(run(*a, "-j"))
    except ValueError:
        return []

def monitores():
    """(nombre, ancho, alto) en píxeles lógicos."""
    res = []
    for m in _json("hyprctl", "monitors"):
        w, h = round(m["width"] / m["scale"]), round(m["height"] / m["scale"])
        res.append((m["name"], h, w) if m.get("transform", 0) % 2 else (m["name"], w, h))
    return res

def barra():
    """La primera barra activada de Noctalia."""
    nombres = re.findall(r"'([^']+)'", get("bar.order") or "") or ["default"]
    return next((n for n in nombres if get(f"bar.{n}.enabled") != "false"), nombres[0])

def renombrar(kanji=True):
    for w in _json("hyprctl", "workspaces"):
        i = w.get("id")          # los que tienen nombre propio no llevan número
        if isinstance(i, int) and 1 <= i <= len(KANJI):
            nombre = KANJI[i - 1] if kanji else str(i)
            run("hyprctl", "dispatch", f'hl.dsp.workspace.rename({{ workspace = {i}, name = "{nombre}" }})')

def crear_sonido():
    """El aviso de las notificaciones: el del paquete o, si no trae, una campanilla fūrin. Devuelve el nombre del tema.
    Cada paquete tiene el suyo: al cambiar de nombre, Noctalia no se queda con el sonido anterior."""
    aviso = getattr(paquetes.piezas(PAQUETE), "aviso", None)
    nombre = f"bankai-rice-{PAQUETE['id']}" if aviso else "bankai-rice"
    destino = SONIDOS.with_name(nombre) / "stereo/message-new-instant.oga"
    paquetes.escribir(destino.parents[1] / "index.theme",
        f"[Sound Theme]\nName={nombre}\nInherits=freedesktop\nDirectories=stereo\n\n[stereo]\nOutputProfile=stereo\n")
    destino.parent.mkdir(exist_ok=True)
    onda = aviso(vars(sonido)) if aviso else campanilla()
    onda = onda * .30 / (abs(onda).max() + 1e-9)
    wav, listo = destino.with_name("base.wav"), destino.with_name("nuevo.oga")
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sonido.HZ)
        w.writeframes((onda.repeat(2) * 32767).astype("<i2").tobytes())
    run("ffmpeg", "-loglevel", "error", "-y", "-i", str(wav), str(listo))
    if listo.exists():
        listo.replace(destino)
    wav.unlink()
    return nombre

def campanilla():
    import numpy as np
    t = sonido._t(1.6)
    return sum(a * np.exp(-t * c) * np.sin(2 * np.pi * f * t)
               for f, a, c in ((2093, .5, 3.2), (3146, .25, 4.5), (4409, .12, 6), (2101, .2, 2.6))) * np.clip(t * 400, 0, 1)

def instalar_fuentes():
    FUENTES.mkdir(parents=True, exist_ok=True)
    nuevas = [f for f in (AQUI / "fuentes").glob("*.ttf") if not (FUENTES / f.name).exists()]
    for f in nuevas:
        shutil.copy(f, FUENTES / f.name)
    if nuevas:
        run("fc-cache", "-f", str(FUENTES))

def bloqueo(originales):
    """Pantalla de bloqueo: hora en vertical, fecha y sello 時; o la hora dentro del círculo que marque el fondo del paquete.
    Las cajas de clave no se tocan."""
    logins = [w for w in originales if w.startswith("lockscreen-login-box@")]
    circulo = PAQUETE["bloqueo"] if fondo_elegido() == "propio" else None
    nuevos = []
    for salida, ancho, alto in monitores():
        placa = {"background": True, "background_color": "surface", "background_opacity": 0.82, "background_radius": 6.0}
        piezas = [("hora", ancho - 190, 300, 200, 300, {"format": "{:%H}\n{:%M}", "color": "on_surface", "shadow": True, **placa}),
                  ("fecha", ancho - 190, 490, 208, 48, {"format": "{:%m月%d日}", "color": "on_surface", "shadow": True, **placa}),
                  ("sello", ancho - 190, 570, 64, 64, {"format": "時", "color": "on_primary", "background_color": "primary",
                                                       "background_opacity": 0.95, "background_radius": 6.0, "shadow": False})]
        if circulo:      # el fondo se ve entero (sin recortar) y centrado en cada pantalla
            e = min(ancho / fondo.W, alto / fondo.H)
            x = ancho / 2 + (circulo["x"] - .5) * fondo.W * e
            y, r = alto / 2 + (circulo["y"] - .5) * fondo.H * e, circulo["radio"] * fondo.H * e
            libre = {"background": False, "shadow": False}
            piezas = [("hora", x, y - .06 * r, 1.36 * r, .62 * r, {"format": "{:%H:%M}", "color": "on_surface", **libre}),
                      ("fecha", x, y + .44 * r, .80 * r, .22 * r, {"format": "{:%m月%d日}", "color": "on_surface_variant", **libre})]
        for nom, cx, cy, w, h, ajustes in piezas:
            wid = f"japon-{nom}-{salida}"
            nuevos.append(wid)
            t = f"lockscreen_widgets.widget.{wid}"
            for k, v in (("type", "clock"), ("output", salida), ("cx", round(float(cx), 1)), ("cy", round(float(cy), 1)),
                         ("box_width", round(float(w), 1)), ("box_height", round(float(h), 1)), ("rotation", 0.0),
                         ("placement_width", float(ancho)), ("placement_height", float(alto)), ("enabled", True)):
                cset(f"{t}.{k}", json.dumps(v, ensure_ascii=False))
            comunes = {"background_padding": 8.0, "center_text": True, "font_family": "Shippori Mincho"}
            for k, v in {**comunes, **ajustes}.items():
                cset(f"{t}.settings.{k}", json.dumps(v, ensure_ascii=False))
    for w in originales:
        if w not in logins:
            cset(f'lockscreen_widgets.widget."{w}".enabled', "false")
    cset("lockscreen_widgets.widget_order", logins + nuevos)
    return nuevos


def colocar_bloqueo(antes):
    """Coloca la hora del bloqueo cuando cambian el fondo, el paquete o las pantallas (si no, respeta lo que hayas movido)."""
    como = json.loads(json.dumps([PAQUETE["bloqueo"] if fondo_elegido() == "propio" else None, monitores()]))
    if antes.get("bloqueo_como") == como:
        return
    nuevos, viejos = bloqueo(antes["bloqueo_orden"]), antes.get("bloqueo_japon", [])
    for w in viejos:
        if w not in nuevos:
            cset(f"lockscreen_widgets.widget.{w}.enabled", "false")
    antes["bloqueo_japon"] = nuevos + [w for w in viejos if w not in nuevos]
    antes["bloqueo_como"] = como
    paquetes.escribir(ESTADO, json.dumps(antes, ensure_ascii=False, indent=2))


# ---------- banda "Bankai" en el centro de la barra (donde iba la hora) ----------
FONDO_TXT = CONF / "fondo-bloqueo.txt"

def fondo_elegido():
    if not FONDO_TXT.exists():
        FONDO_TXT.write_text("; Fondo de la pantalla de bloqueo con el tema puesto. Última línea:\n"
                             "; propio (el del paquete, si trae) · luna · enso · sakura · seleccionado (el de Noctalia) · /ruta/a/tu/imagen\n"
                             f"{PAQUETE['fondo']}\n")
    lineas = [l.strip() for l in FONDO_TXT.read_text().splitlines() if l.strip() and not l.startswith(";")]
    return lineas[-1] if lineas else "luna"

def ruta_fondo(n, c, codigo):
    """Dónde se guarda un fondo ya dibujado: el nombre cambia con los colores y con el código que lo pinta."""
    clave = hashlib.sha1((n + c["fondo"] + c["acento"] + c["texto"] + c["panel"] + str(codigo.stat().st_mtime)).encode()).hexdigest()[:8]
    return CONF / "fondos" / f"{n}-{clave}.png"

def poner_fondo(c):
    """Pone el fondo del bloqueo y devuelve lo que la animación necesita para calcarlo."""
    n = fondo_elegido()
    propio = None
    if n == "propio":
        propio = getattr(paquetes.piezas(PAQUETE), "fondo", None)
        n = PAQUETE["id"] if propio else "luna"
    if n in fondo.NOMBRES or propio:
        codigo = PAQUETE["carpeta"] / "piezas.py" if propio else AQUI / "fondo.py"
        ruta = ruta_fondo(n, c, codigo)
        if not ruta.exists():
            fondo.dibujar(n, c, ruta, propio)
        for viejo in ruta.parent.glob(f"{n}-????????.png"):
            if viejo != ruta:
                viejo.unlink()
        # nítido y sin velo: los bordes de la imagen son del mismo color que el relleno
        info = {"fondo": str(ruta), "estirar": False, "relleno": fondo.borde(c), "velo": 0.0}
    else:
        sel = run("noctalia", "msg", "wallpaper-get") if n == "seleccionado" else os.path.expanduser(n)
        # con desenfoque, Noctalia estira la imagen a toda la pantalla: la animación hace igual
        info = {"fondo": sel if Path(sel).is_file() else "", "estirar": True, "relleno": "#000000", "velo": 0.3}
    if info["fondo"]:
        cset("lockscreen.wallpaper", json.dumps(info["fondo"], ensure_ascii=False))
    cset("lockscreen.blur_intensity", "0.1" if info["estirar"] else "0.0")
    cset("lockscreen.tint_intensity", str(info["velo"]))
    cset("wallpaper.fill_color", json.dumps("" if info["estirar"] else info["relleno"]))
    return info

BANKAI_TXT = CONF / "bankai.txt"   # clave del diseño elegido (ver disenos)
_BASE = {"type": "custom_button", "show_glyph": False, "scale": 1.4, "interactive": False}  # sin hover ni clic
BANKAI = {
    # 1 · Banda: bloque del color de acento
    "1": {"bankai": {"label": "╱╱  卍解 BANKAI  ╱╱", "font_family": "Yuji Syuku", "font_weight": 800,
                     "color": "on_primary", "capsule": True, "capsule_fill": "primary",
                     "capsule_radius": 3.0, "capsule_padding": 14.0}},
    # 2 · Sello y firma: hanko cuadrado y nombre espaciado
    "2": {"bankai2_sello": {"label": "卍解", "font_family": "Shippori Mincho", "font_weight": 800,
                            "color": "on_primary", "capsule": True, "capsule_fill": "primary",
                            "capsule_radius": 2.0, "capsule_padding": 8.0},
          "bankai2": {"label": "B  A  N  K  A  I", "font_family": "Shippori Mincho", "font_weight": 500,
                      "color": "on_surface"}},
    # 3 · Tinta: corchetes japoneses sobre placa oscura
    "3": {"bankai3": {"label": "「  卍 解  」", "font_family": "Shippori Mincho", "font_weight": 700,
                      "color": "primary", "capsule": True, "capsule_fill": "surface_container",
                      "capsule_border": "primary", "capsule_radius": 0.0, "capsule_padding": 18.0}},
    # 4 · Zanpakutō: el texto forma una espada; va en tres piezas solo para darle color a cada una
    "4": {nombre: {"label": texto, "font_family": "Shippori Mincho", "font_weight": 700, "color": color}
          for nombre, texto, color in (("bankai4_mango", "▰▰▰▰┃", "primary"),
                                       ("bankai4", "卍解 BANKAI", "on_surface"),
                                       ("bankai4_hoja", "━━━━━━━━━╸", "primary"))},
}

ESTILOS = {"minimo": "Mínima: corta y sobria", "clasico": "Clásica: extendida, con el espadachín"}
AURAS = {"quieta": "Quieta: se dibuja una vez y no gasta", "viva": "Viva: se mueve mientras el escritorio está despejado",
         "no": "Sin aura"}
AURAS_FIGURA = {"viva": "Viva: arde detrás de la figura", "quieta": "Quieta: un halo que no se mueve", "no": "Sin aura"}
NOMBRES_BANKAI = {"1": "Banda", "2": "Sello y firma", "3": "Tinta", "4": "Zanpakutō"}

def disenos(p):
    """{clave: (nombre, widgets)}: los del paquete van del 1 en adelante; los clásicos están siempre."""
    propios = {}
    for n, d in enumerate(p["barra"], 1):
        w = {}
        for i, x in enumerate(d["piezas"]):
            w[f"bankai_{p['id'].replace('-', '_')}_{n}_{i}"] = a = {
                "label": x["texto"], "color": x["color"],
                "font_weight": 400 if x.get("letra") == "pincel" else 700,     # el pincel en negrita se empasta
                "font_family": "Yuji Syuku" if x.get("letra") == "pincel" else "Shippori Mincho"}
            if "placa" in x or "filo" in x:
                a.update(capsule=True, capsule_fill=x.get("placa", "surface_container"), capsule_radius=0.0, capsule_padding=14.0)
            if "filo" in x:
                a["capsule_border"] = x["filo"]
        propios[str(n)] = (d["nombre"], w)
    return {**propios, **{("clasico-" if propios else "") + k: (NOMBRES_BANKAI[k], w) for k, w in BANKAI.items()}}

def bankai_elegido(p=PAQUETE):
    n = BANKAI_TXT.read_text().strip() if BANKAI_TXT.exists() else ""
    return n if n in disenos(p) else "1" if p["barra"] else "4"

def crear_bankai():
    """Crea los widgets del diseño elegido y devuelve el valor para el centro de la barra."""
    diseno = disenos(PAQUETE)[bankai_elegido()][1]
    for nombre, ajustes in diseno.items():
        for k, v in {**_BASE, **ajustes}.items():
            cset(f"widget.{nombre}.{k}", json.dumps(v, ensure_ascii=False))
    return json.dumps(list(diseno))


# ---------- activar / desactivar ----------
# (ruta, valor japonés, valor de fábrica si no existía)
CLAVES = [("bar.@.center", None, "['clock']"),     # @ = tu barra
          ("lockscreen_widgets.enabled", "true", "true"),
          ("shell.font_family", json.dumps(FUENTE), '""'),
          ("widget.workspaces.show_labels", "true", "true"),
          ("widget.workspaces.label_source", '"name"', '"id"'),
          ("audio.sound_theme", '"bankai-rice"', '"freedesktop"'),
          # bloqueo con el fondo que tengas seleccionado en Noctalia (no el animado)
          ("lockscreen.wallpaper", None, '""'),
          ("lockscreen.blur_intensity", None, "0.5"),
          ("lockscreen.tint_intensity", None, "0.3"),
          ("wallpaper.fill_color", None, "''"),
          # liberación del Bankai al entrar al escritorio y al desbloquear
          # la animación espera cargada: se coloca al bloquear y arranca al desbloquear
          ("hooks.started", json.dumps([f"python3 {AQUI / 'liberar.py'} servir"]), "[]"),
          ("hooks.session_locked", json.dumps([f"sh -c 'qs -p {AQUI / 'liberacion/shell.qml'} ipc call bankai preparar || python3 {AQUI / 'liberar.py'} servir'"]), "[]"),
          ("hooks.session_unlocked", json.dumps([f"qs -p {AQUI / 'liberacion/shell.qml'} ipc call bankai liberar madera"]), "[]"),
          # el fondo del bloqueo entra como tinta que se derrite
          ("lockscreen.transition", '["melt"]', '["fade", "wipe", "disc", "stripes", "zoom", "honeycomb"]')]

def gs(clave):
    return run("gsettings", "get", "org.gnome.desktop.interface", clave).strip("'")

def gs_set(clave, v):
    run("gsettings", "set", "org.gnome.desktop.interface", clave, v)

def ini_linea(p, clave):
    if p.exists():
        m = re.search(rf"^{clave}=(.*)$", p.read_text(), re.M)
        return m.group(1) if m else None

def ini_poner(p, clave, v):
    if p.exists() and v is not None:
        p.write_text(re.sub(rf"^{clave}=.*$", f"{clave}={v}", p.read_text(), flags=re.M))

def foto():
    orden = ["".join(x) for x in orden_bloqueo()]
    return {
        "esquema": run("noctalia", "msg", "color-scheme-get").split(maxsplit=1),
        "claves": {r: get(r) or fabrica for r, _, fabrica in [(x.replace("@", barra()), v, f) for x, v, f in CLAVES]},
        "bloqueo_orden": orden,
        "bloqueo_activos": {w: get(f'lockscreen_widgets.widget."{w}".enabled') or "true" for w in orden},
        "gs": {k: gs(k) for k in ("icon-theme", "font-name")},
        "kde_iconos": run("kreadconfig6", "--file", "kdeglobals", "--group", "Icons", "--key", "Theme"),
        "gtk": {str(p): ini_linea(p, "gtk-icon-theme-name") for p in GTK_INIS},
        "fastfetch": FASTFETCH.read_text() if FASTFETCH.exists() else None,
    }

def inicializar():
    """Crea los ajustes del usuario la primera vez."""
    if not COLORES_TXT.exists():
        escribir_colores(dict(FABRICA))
    for nombre, texto in (
        ("efectos.txt", "; Efectos de Bankai Rice: si / no\nanimacion = si\n; sonido: templo · taiko · acero · no\nsonido = templo\n"
                        "estela = si\nviento = si\nkanji = si\naura = si\ntransicion = si\n; velocidad: lenta · normal · rapida\nvelocidad = normal\n"
                        "; estilo de la liberación: minimo · clasico\nestilo = minimo\n; monitor del reloj colgante (vacío = la pantalla del portátil)\nmonitor =\n"),
        ("bankai-nombre.txt", f"; Nombre de tu Bankai: kanji en la primera línea, lectura en la segunda.\n{PAQUETE['nombre']}\n{PAQUETE['lectura']}\n"),
        ("iconos.txt", paquetes.texto_iconos(PAQUETE)),
        ("bankai.txt", "1\n" if PAQUETE["barra"] else "4\n")):
        if not (CONF / nombre).exists():
            (CONF / nombre).write_text(texto)
    fondo_elegido()

def elegir_iconos(lista):
    """Escribe los adornos del reloj. Acepta nombres incluidos, un kanji/letra, rutas o "ninguno"."""
    archivo = CONF / "iconos.txt"
    if not lista:
        print(archivo.read_text(), end="")
        return
    validos = []
    for x in lista:
        ruta = Path(os.path.expanduser(x))
        if x in paquetes.ICONOS or x == "ninguno" or len(x) == 1:
            validos.append(x)
        elif ruta.is_file():
            validos.append(str(ruta.resolve()))
        else:
            sys.exit(f"«{x}» no es un icono incluido, un carácter ni una imagen que exista.")
    if len(validos) > 4:
        sys.exit("Como máximo cuatro iconos.")
    cabecera = [l for l in archivo.read_text().splitlines() if l.startswith(";")]
    archivo.write_text("\n".join(cabecera + validos) + "\n")

def reloj(encender):
    if not shutil.which("qs"):
        return
    subprocess.run(["qs", "-p", str(RELOJ), "kill"], capture_output=True)
    if encender:
        subprocess.run(["qs", "-n", "-d", "-p", str(RELOJ)], capture_output=True)

def activar():
    hl = HYPR / "hyprland.lua"
    if not hl.exists():
        raise SystemExit("Se necesita Hyprland configurado en Lua (~/.config/hypr/hyprland.lua).")
    copias = STATE / "copias"
    copias.mkdir(exist_ok=True)
    for f in (hl, H / ".config/kitty/kitty.conf"):
        if f.exists() and not (copias / f.name).exists():
            shutil.copy(f, copias / f.name)
    instalar_fuentes()
    if not ESTADO.exists():  # nunca pisar la foto original
        ESTADO.parent.mkdir(parents=True, exist_ok=True)
        paquetes.escribir(ESTADO, json.dumps(foto(), ensure_ascii=False, indent=2))
    antes = json.loads(ESTADO.read_text())
    if 'require("bankai-rice")' not in hl.read_text():
        with hl.open("a") as f:
            f.write(GANCHO)
    centro = crear_bankai()
    for ruta, valor, _ in CLAVES:
        if ruta == "bar.@.center":
            ruta, valor = f"bar.{barra()}.center", centro
        if ruta == "lockscreen.transition":
            poner_transicion()
            continue
        if valor is None:  # lo pone poner_fondo() junto con la paleta
            continue
        cset(ruta, valor)
    if dolphin.base_iconos():     # carpetas teñidas (si hay un tema de iconos compatible)
        gs_set("icon-theme", ICONOS)
        run("kwriteconfig6", "--file", "kdeglobals", "--group", "Icons", "--key", "Theme", ICONOS)
        for p in GTK_INIS:
            ini_poner(p, "gtk-icon-theme-name", ICONOS)
    gs_set("font-name", f"{FUENTE} 10")
    aplicar_paleta()
    run("hyprctl", "reload")
    renombrar()
    reloj(True)
    subprocess.Popen([sys.executable, str(AQUI / "liberar.py"), "ver"], start_new_session=True)
    avisar("Activado")

def desactivar():
    a = json.loads(ESTADO.read_text())
    JAPON_LUA.unlink(missing_ok=True)
    run("noctalia", "msg", "color-scheme-set", *a["esquema"])
    for ruta, valor in a["claves"].items():
        cset(ruta, valor)
    for w in a.get("bloqueo_japon", []):
        cset(f"lockscreen_widgets.widget.{w}.enabled", "false")
    for w, v in a["bloqueo_activos"].items():
        cset(f'lockscreen_widgets.widget."{w}".enabled', v)
    if a["bloqueo_orden"]:
        cset("lockscreen_widgets.widget_order", a["bloqueo_orden"])
    run("noctalia", "msg", "templates-apply")
    for k, v in a["gs"].items():
        gs_set(k, v)
    if a["kde_iconos"]:
        run("kwriteconfig6", "--file", "kdeglobals", "--group", "Icons", "--key", "Theme", a["kde_iconos"])
    for p, v in a["gtk"].items():
        ini_poner(Path(p), "gtk-icon-theme-name", v)
    ff.quitar()
    efectos.aplicar(None)
    subprocess.run([sys.executable, str(AQUI / "liberar.py"), "parar"])
    ini_poner(QT6CT, "icon_theme", a.get("qt6ct_iconos"))
    dolphin.quitar(a.get("dolphin"))
    if a["fastfetch"] is None:
        FASTFETCH.unlink(missing_ok=True)
    else:
        FASTFETCH.write_text(a["fastfetch"])
    reloj(False)
    run("hyprctl", "reload")
    renombrar(kanji=False)
    ESTADO.unlink()
    avisar("Desactivado: tu tema de siempre")


def elegir_bankai(n):
    """Sin nada, enumera los diseños; «siguiente» pasa al próximo."""
    todos, puesto = disenos(PAQUETE), bankai_elegido()
    if not n:
        for k, (nombre, w) in todos.items():
            print("●" if k == puesto else "○", f"{k:<10} {nombre:<14}", " ".join(x["label"].strip() for x in w.values()))
        return
    if n == "siguiente":
        claves = list(todos)
        n = claves[(claves.index(puesto) + 1) % len(claves)]
    if n not in todos:
        sys.exit("Ese diseño no existe. Elige: " + ", ".join(todos) + " o siguiente.")
    if ESTADO.exists() and subprocess.run(["noctalia", "msg", "status"], capture_output=True).returncode:
        sys.exit("No se ha cambiado nada: Noctalia no responde.")
    paquetes.escribir(BANKAI_TXT, n + "\n")
    if ESTADO.exists():
        cset(f"bar.{barra()}.center", crear_bankai())
    print(f"Barra: {todos[n][0]}" + ("" if ESTADO.exists() else ". Se verá al activar el tema."))


def poner_transicion():
    """Cómo aparece el bloqueo: con la animación encendida, al instante (ella ES la transición); si no, tinta o lo que tuvieras."""
    op = efectos.opciones()
    antes = json.loads(ESTADO.read_text())["claves"]
    cset("lockscreen.transition", "[]" if op["animacion"] else '["melt"]' if op["transicion"] else antes["lockscreen.transition"])

def _ajustar(clave, opciones, n, titulo):
    """Enseña o cambia un ajuste de efectos.txt; las capas lo leen al guardar."""
    puesto = efectos.opcion(clave)
    puesto = puesto if puesto in opciones else next(iter(opciones))
    if not n:
        for k, texto in opciones.items():
            print("●" if k == puesto else "○", f"{k:<8} {texto}")
        return
    if n not in opciones:
        sys.exit("Elige: " + " o ".join(opciones) + ".")
    f = CONF / "efectos.txt"
    s, veces = re.subn(rf"(?m)^[ \t]*{clave}[ \t]*=.*$", f"{clave} = {n}", f.read_text())
    paquetes.escribir(f, s if veces else s.rstrip("\n") + f"\n{clave} = {n}\n")
    print(f"{titulo}: {opciones[n]}")

def elegir_estilo(n=""):
    """La versión de la animación: minimo (corta) o clasico (extendida)."""
    _ajustar("estilo", ESTILOS, n, "Animación")

def elegir_aura(n=""):
    """El aura del reloj del escritorio, en los Bankai que la traen."""
    _ajustar("aura_reloj", AURAS, n, "Aura del reloj")


_SI_NO = {"si": "sí", "no": "no"}
AJUSTES = {      # clave de efectos.txt: (título, valores); el primero es el de fábrica
    "animacion": ("Animación del Bankai", _SI_NO), "sonido": ("Sonido", {"templo": "Templo", "taiko": "Taiko", "acero": "Acero", "no": "Sin sonido"}),
    "velocidad": ("Velocidad", {"normal": "Normal", "lenta": "Lenta", "rapida": "Rápida"}),
    "estilo": ("Animación", ESTILOS), "aura_reloj": ("Aura del reloj", AURAS), "aura_figura": ("Aura del espadachín", AURAS_FIGURA),
    "viento": ("Movimiento del reloj", _SI_NO), "kanji": ("Kanji del espacio de trabajo", _SI_NO),
    "estela": ("Estela del cursor en Kitty", _SI_NO), "aura": ("Aura de la ventana activa", _SI_NO),
    "transicion": ("Transición de tinta al bloquear", _SI_NO), "monitor": ("Monitor del reloj", None)}

def ajustar(clave="", n=""):
    """Cualquier ajuste de efectos.txt, comprobado y aplicado al momento."""
    if clave not in AJUSTES:
        for k, (titulo, op) in AJUSTES.items():
            print(f"{k:<11} {efectos.opcion(k) or '-':<9} {titulo}" + (f" ({' · '.join(op)})" if op else " (nombre de la pantalla o auto)"))
        if clave:
            sys.exit(f"«{clave}» no es un ajuste.")
        return
    titulo, op = AJUSTES[clave]
    if clave == "monitor":
        op = {"auto": "la del portátil", **{m: m for m, *_ in monitores()}}
    _ajustar(clave, op, n, titulo)
    if not n or not ESTADO.exists():      # lo demás lo leen las capas solas al guardar
        return
    if clave in ("animacion", "transicion"):
        poner_transicion()
    elif clave == "estela":
        efectos.aplicar(resolver(leer_colores()))
    elif clave == "aura":
        JAPON_LUA.write_text(lua_japon(resolver(leer_colores())))
        run("hyprctl", "reload")
        renombrar()

def elegir_fondo(n):
    propio = os.path.expanduser(n)
    if n not in (*fondo.NOMBRES, "propio", "seleccionado"):
        try:
            Image.open(propio).verify()
        except Exception:
            sys.exit(f"«{n}» no es un fondo incluido ni una imagen que se pueda abrir.")
        n = str(Path(propio).resolve())
    fondo_elegido()
    lineas = FONDO_TXT.read_text().rstrip("\n").splitlines()
    paquetes.escribir(FONDO_TXT, "\n".join([l for l in lineas if l.startswith(";")] + [n]) + "\n")
    aplicar()
    print("Fondo de bloqueo cambiado." if ESTADO.exists() else "Fondo elegido. Se verá al activar el tema.")

def elegir_nombre(nombre="", lectura=""):
    """El nombre que escribe la animación. Sin nada, vuelve el del paquete."""
    nombre, lectura = nombre.strip() or PAQUETE["nombre"], lectura.strip() or ("" if nombre.strip() else PAQUETE["lectura"])
    if len(nombre) > 12 or len(lectura) > 40 or not (nombre + lectura).isprintable() or nombre.startswith(";") or lectura.startswith(";"):
        sys.exit("El nombre admite hasta 12 caracteres y la lectura hasta 40.")
    paquetes.escribir(CONF / "bankai-nombre.txt", f"; Nombre de tu Bankai: kanji en la primera línea, lectura en la segunda.\n{nombre}\n{lectura}\n")
    print(f"Nombre: {nombre} {lectura}".rstrip())


def cambiar_paquete(ident):
    """Comprueba y prepara el paquete antes de tocar nada; si luego falla, vuelve al anterior."""
    try:
        nuevo = paquetes.leer(ident, BASE)
    except paquetes.PaqueteInvalido as e:
        sys.exit(f"No se ha cambiado nada. {e}")
    if nuevo["id"] == PAQUETE["id"]:
        print(f"«{nuevo['id']}» ya es el paquete puesto.")
        return
    puesto = ESTADO.exists()
    if puesto and subprocess.run(["noctalia", "msg", "status"], capture_output=True).returncode:
        sys.exit("No se ha cambiado nada: Noctalia no responde.")
    try:     # lo que más puede fallar (dibujar, sintetizar) se ensaya aparte
        with tempfile.TemporaryDirectory() as tmp:
            m, c = paquetes.piezas(nuevo), resolver({**BASE, **nuevo["colores"]})
            if m:
                m.crear(tmp, {"acento": c["acento"], "tinta": c["fondo"], "papel": c["texto"]})
            if hasattr(m, "aviso"):
                m.aviso(vars(sonido))
            if hasattr(m, "ilustrar"):
                m.ilustrar(c, Path(tmp) / "terminal.png")
            if nuevo["fondo"] == "propio":
                ruta = ruta_fondo(nuevo["id"], c, nuevo["carpeta"] / "piezas.py")
                if not ruta.exists():        # queda guardado: el cambio de verdad ya no lo dibuja otra vez
                    fondo.dibujar(nuevo["id"], c, Path(tmp) / "fondo.png", m.fondo)
                    ruta.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy(Path(tmp) / "fondo.png", ruta.with_suffix(".parte"))
                    ruta.with_suffix(".parte").replace(ruta)
    except Exception as e:
        sys.exit(f"No se ha cambiado nada. {ident} no se pudo preparar: {e}")

    def en_limpio():     # otro proceso: relee el paquete puesto desde cero
        return not puesto or subprocess.run([sys.executable, __file__, "aplicar"], env={**os.environ, "BANKAI_DENTRO": "1"}, timeout=90).returncode == 0
    if not paquetes.cambiar(nuevo, texto_colores({**BASE, **nuevo["colores"]}), en_limpio):
        avisar("No se pudo cambiar de Bankai: sigues con el anterior")
        sys.exit("El escritorio no aceptó el cambio: se ha vuelto al paquete anterior.")
    print(f"Paquete: {nuevo['nombre']} ({nuevo['id']})" + ("" if puesto else ". Se verá al activar el tema."))
    if puesto:
        subprocess.Popen([sys.executable, str(AQUI / "liberar.py"), "ver"], start_new_session=True)

def ver_paquetes():
    buenos, malos = paquetes.listar(BASE)
    for p in buenos:
        print("●" if p["id"] == PAQUETE["id"] else "○", f"{p['id']:<18} {p['nombre']}  {p['lectura']}")
    for i, por in malos.items():
        print("✗", por)


def aplicar():
    """Vuelve a aplicar colores.txt si el tema está puesto."""
    if ESTADO.exists():
        aplicar_paleta()
        run("hyprctl", "reload")
        renombrar()


def main():
    inicializar()
    orden = sys.argv[1] if len(sys.argv) > 1 else "alternar"
    if orden == "inicializar":
        sys.exit(0)
    if orden == "fondo":
        if len(sys.argv) < 3:
            sys.exit("Uso: tema.py fondo propio|luna|enso|sakura|seleccionado|/ruta/imagen")
        elegir_fondo(sys.argv[2])
        sys.exit(0)
    if orden == "paquetes":
        ver_paquetes()
        sys.exit(0)
    if orden == "paquete":
        if len(sys.argv) < 3:
            sys.exit("Uso: tema.py paquete NOMBRE   (tema.py paquetes los enumera)")
        cambiar_paquete(sys.argv[2])
        sys.exit(0)
    if orden == "iconos":
        elegir_iconos(sys.argv[2:])
        sys.exit(0)
    if orden == "estilo":
        elegir_estilo(sys.argv[2] if len(sys.argv) > 2 else "")
        sys.exit(0)
    if orden == "ajuste":
        ajustar(*sys.argv[2:4])
        sys.exit(0)
    if orden == "nombre":
        elegir_nombre(*sys.argv[2:4])
        sys.exit(0)
    if orden == "aura":
        elegir_aura(sys.argv[2] if len(sys.argv) > 2 else "")
        sys.exit(0)
    if orden == "bankai":
        elegir_bankai(sys.argv[2] if len(sys.argv) > 2 else "")
        sys.exit(0)
    if orden == "alternar":
        orden = "desactivar" if ESTADO.exists() else "activar"
    if orden == "desactivar" and not ESTADO.exists():
        sys.exit("El tema no está activado.")
    try:
        {"activar": activar, "desactivar": desactivar, "aplicar": aplicar}[orden]()
    except Exception as e:
        avisar(f"Falló al {orden}: {e}")
        raise


if __name__ == "__main__":
    if os.environ.get("BANKAI_DENTRO") or sys.argv[1:2] in (["paquetes"], ["inicializar"]):
        main()        # lo llama otra orden que ya tiene el turno, o solo lee
    else:
        with paquetes.cerrojo():
            if paquetes.recuperar():      # el último cambio se cortó a medias: empezar de nuevo con lo de antes
                print("aviso: el último cambio de paquete quedó a medias; se ha deshecho", file=sys.stderr)
                os.execv(sys.executable, [sys.executable, __file__, *sys.argv[1:]])
            main()
