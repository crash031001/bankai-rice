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


def ilustrar(c):
    """c = colores ya resueltos."""
    bankai.dibujar(c, IMAGEN)


def modulos():
    def capitulo(numero, nombre):
        return {"type": "custom", "format": f"{{#1;30;43}} {numero} {{#0}}{{#1}} {nombre} {{#0}}{{#33}}" + "━" * (30 - len(nombre)) + "╱╱╱{#0}"}
    def dato(tipo, nombre, **mas):
        return {"type": tipo, "key": f" ▸ {nombre}", **mas}
    barra = {"percent": {"type": ["bar", "num"]}}
    aire = ["break", "break"]
    return [
        "break",
        {"type": "title", "format": "{#1;33}卍解{#0}{#90}  ╱╱  {#0}{#1}{user-name}{#0}{#90} @ {#0}{host-name}"},
        {"type": "custom", "format": "{#90}「 tu espada está lista 」{#0}"},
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


def configs():
    comun = {
        "display": {"separator": "  ", "key": {"width": 17}, "color": {"keys": "yellow", "output": "default"},
                    "bar": {"char": {"elapsed": "▰", "total": "▱"}, "border": {"left": "", "right": ""},
                            "color": {"elapsed": "yellow", "total": "90"}, "width": 10}},
        "modules": modulos(),
    }
    imagen = {"logo": {"type": "kitty-direct", "source": str(IMAGEN), "width": 44, "height": 35,
                       "padding": {"top": 1, "left": 2, "right": 4}}, **comun}
    katana = "\n".join(["                ╱╱", "              ╱╱", "    卍      ╱╱", "    解    ╱╱", "        ╱╱", "    ━━╳╳━━", "    ▞▞", "  ▞▞"])
    texto = {"logo": {"type": "data", "source": katana, "color": {"1": "yellow"},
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
