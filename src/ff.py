"""fastfetch de Bankai Rice: ilustración estilo bankai con los colores del tema y los datos en capítulos."""
import json, sys
from pathlib import Path

H = Path.home()
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bankai

DIR = H / ".config/fastfetch"
CONFIG = DIR / "config.jsonc"
TEXTO = DIR / "bankai-rice-texto.jsonc"      # para terminales sin imágenes
IMAGEN = DIR / "bankai-rice.png"
FUNCION = H / ".config/fish/functions/fastfetch.fish"
MARCA = "# Bankai Rice"


def ilustrar(c, propia=None):
    """c = colores ya resueltos. propia: el dibujante del paquete, si trae."""
    (propia or bankai.dibujar)(c, IMAGEN)


def modulos_sobrios(p):
    """Para paquetes con ilustración propia: los datos cuelgan de una cadena que un tajo corta al final.
    El acento, solo donde importa: el tajo y las hojas que miden memoria, disco y batería."""
    rojo = p["terminal"]["color"]
    def suelto(texto):
        return {"type": "custom", "format": texto}
    hilo = suelto("{#90}│{#0}")
    def capitulo(nombre):
        return suelto(f"{{#90}}◯{{#0}}  {{#1}}{nombre}{{#0}}")
    def dato(tipo, nombre, **mas):
        return {"type": tipo, "key": f"│  {nombre}", **mas}
    pct = {"percent": {"type": ["bar", "num"]}}
    return [
        *["break"] * 5,                          # centrado junto a la lámina, que ya dice el nombre
        {"type": "title", "format": f"  {{#1;{rojo}}}╱{{#0}}  {{#1}}{{user-name}}{{#0}} {{#90}}en {{host-name}}{{#0}}"},
        suelto(f" {{#1;{rojo}}}╱{{#0}}   {{#90}}{p['terminal']['lema']}{{#0}}"),
        "break",
        capitulo("sistema"),
        dato("os", "distro", format="{pretty-name}"), dato("kernel", "kernel", format="{release}"),
        dato("packages", "paquetes"), dato("uptime", "encendido", format="{?days}{days} d {?}{hours} h {minutes} min"),
        hilo,
        capitulo("entorno"),
        dato("wm", "ventanas", format="{pretty-name} {version}"), dato("terminal", "terminal", format="{pretty-name}"),
        dato("shell", "shell", format="{pretty-name} {version}"),
        hilo,
        capitulo("poder"),
        dato("cpu", "cpu", format="{name}"), dato("gpu", "gpu", format="{name}", hideType="integrated"),
        dato("memory", "memoria", format="{percentage-bar}  {percentage}  {#90}{used} de {total}{#0}", **pct),
        dato("disk", "disco", folders="/", format="{size-percentage-bar}  {size-percentage}  {#90}{size-used} de {size-total}{#0}", **pct),
        dato("battery", "batería", format="{capacity-bar}  {capacity}", **pct),
        hilo,
        suelto(f"{{#1;{rojo}}}╱{{#0}}"),
        {"type": "colors", "symbol": "circle", "paddingLeft": 3},
    ]


def modulos(p):
    if p["terminal"].get("sobrio"):
        return modulos_sobrios(p)
    def capitulo(numero, nombre):
        return {"type": "custom", "format": f"{{#1;30;43}} {numero} {{#0}}{{#1}} {nombre} {{#0}}{{#33}}" + "━" * (30 - len(nombre)) + "╱╱╱{#0}"}
    def dato(tipo, nombre, **mas):
        return {"type": tipo, "key": f" ▸ {nombre}", **mas}
    barra = {"percent": {"type": ["bar", "num"]}}
    aire = ["break", "break"]
    return [
        "break",
        {"type": "title", "format": "{#1;33}卍解{#0}{#90}  ╱╱  {#0}{#1}{user-name}{#0}{#90} @ {#0}{host-name}"},
        {"type": "custom", "format": "{#90}「 " + p["terminal"]["lema"] + " 」{#0}"},
        *aire,
        capitulo("壱", "SISTEMA"),
        dato("os", "DISTRO", format="{pretty-name}"),
        dato("kernel", "KERNEL", format="{release}"),
        dato("packages", "PAQUETES"),
        dato("uptime", "EN GUARDIA"),
        *aire,
        capitulo("弐", "ENTORNO"),
        dato("wm", "VENTANAS", format="{pretty-name} {version}"),
        dato("terminal", "TERMINAL", format="{pretty-name}"),
        dato("shell", "SHELL", format="{pretty-name} {version}"),
        *aire,
        capitulo("参", "PODER"),
        dato("cpu", "CPU", format="{name}"),
        dato("gpu", "GPU", format="{name}", hideType="integrated"),
        dato("memory", "REIATSU", format="{used} / {total}  {percentage-bar}", **barra),
        dato("disk", "DISCO", folders="/", format="{size-used} / {size-total}  {size-percentage-bar}", **barra),
        dato("battery", "ENERGÍA", format="{capacity}  {capacity-bar}", **barra),
        *aire,
        {"type": "colors", "symbol": "diamond", "paddingLeft": 1},
    ]


def configs(p):
    sobrio = p["terminal"].get("sobrio")
    # sobrio: una hoja fina (lo lleno, en el acento; lo vacío, el hilo gris)
    barra = {"char": {"elapsed": "━", "total": "─"} if sobrio else {"elapsed": "▰", "total": "▱"}, "border": {"left": "", "right": ""},
             "color": {"elapsed": p["terminal"]["color"] if sobrio else "yellow", "total": "90"}, "width": 16 if sobrio else 10}
    comun = {
        "display": {"separator": "  ", "key": {"width": 17}, "color": {"keys": "90" if sobrio else p["terminal"]["color"], "output": "default"},
                    "bar": barra, **({"percent": {"color": {k: "default" for k in ("green", "yellow", "red")}}} if sobrio else {})},
        "modules": modulos(p),
    }
    imagen = {"logo": {"type": "kitty-direct", "source": str(IMAGEN), "width": 44, "height": 35,
                       "padding": {"top": 1, "left": 2, "right": 4}}, **comun}
    a, b = ("卍", "解") if not p["terminal"].get("sobrio") else (p["nombre"][:1], p["nombre"][-1:])
    katana = "\n".join(["                ╱╱", "              ╱╱", f"    {a}      ╱╱", f"    {b}    ╱╱", "        ╱╱", "    ━━╳╳━━", "    ▞▞", "  ▞▞"])
    texto = {"logo": {"type": "data", "source": katana, "color": {"1": p["terminal"]["color"]},
                      "padding": {"top": 2, "left": 2, "right": 4}}, **comun}
    DIR.mkdir(parents=True, exist_ok=True)
    for ruta, cfg in ((CONFIG, imagen), (TEXTO, texto)):
        ruta.write_text(json.dumps(cfg, ensure_ascii=False, indent=2))
    # en kitty va la ilustración; en otras terminales, la versión de texto
    if not FUNCION.exists() or FUNCION.read_text().startswith(MARCA):
        FUNCION.parent.mkdir(parents=True, exist_ok=True)
        FUNCION.write_text(f"""{MARCA}
function fastfetch
    if test "$TERM" = xterm-kitty; and not set -q TMUX; and not set -q HERDR_ENV; or test (count $argv) -gt 0
        command fastfetch $argv
    else
        command fastfetch --config {TEXTO}
    end
end
""")


def quitar():
    """Borra lo que puso el tema (la config original la restaura tema.py)."""
    for f in (TEXTO, IMAGEN):
        f.unlink(missing_ok=True)
    if FUNCION.exists() and FUNCION.read_text().startswith(MARCA):
        FUNCION.unlink()
