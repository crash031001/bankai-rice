"""Efectos 2, 3 y 4: estela en Kitty y avisar al reloj (viento y kanji) de si el tema está puesto."""
import json, re, subprocess
from pathlib import Path

H = Path.home()
from rutas import CONF, STATE
TXT = CONF / "efectos.txt"
ESTADO = STATE / "efectos.json"
KITTY = H / ".config/kitty/kitty.conf"
ESTELA = H / ".config/kitty/bankai-rice.conf"
GANCHO = "\n# Bankai Rice (solo si está activado)\nglobinclude bankai-rice*.conf\n"
TODOS = ("animacion", "sonido", "estela", "viento", "kanji", "aura", "transicion")


def opciones():
    """Lee efectos.txt, añadiendo las líneas que falten."""
    texto = TXT.read_text() if TXT.exists() else "; Efectos del tema japonés: cambia si por no para apagarlos.\n"
    hay = dict(re.findall(r"^[ \t]*(\w+)[ \t]*=[ \t]*([\w-]+)", texto, re.M))
    faltan = [k for k in TODOS if k not in hay]
    if faltan:
        TXT.write_text(texto.rstrip("\n") + "\n" + "".join(f"{k} = si\n" for k in faltan))
    return {k: hay.get(k, "si") != "no" for k in TODOS}


def opcion(clave, defecto=""):
    """Un ajuste con valor propio (estilo, velocidad, sonido…)."""
    m = re.search(rf"^[ \t]*{clave}[ \t]*=[ \t]*([\w-]+)", TXT.read_text(), re.M) if TXT.exists() else None
    return m[1] if m else defecto


def recargar_kitty():
    subprocess.run(["pkill", "-USR1", "-x", "kitty"])  # relee su configuración, no se cierra


def aplicar(c):
    """c = colores resueltos, o None para quitarlo todo."""
    ESTADO.parent.mkdir(parents=True, exist_ok=True)
    ESTADO.write_text(json.dumps({"activo": c is not None}))
    if c is not None and opciones()["estela"] and KITTY.exists():
        if "globinclude bankai-rice" not in KITTY.read_text():
            with KITTY.open("a") as f:
                f.write(GANCHO)
        ESTELA.write_text("# Generado por Bankai Rice: el cursor deja un tajo al saltar\n"
                          "cursor_trail 3\ncursor_trail_decay 0.1 0.45\n"
                          f"cursor_trail_start_threshold 2\ncursor_trail_color {c['acento']}\n")
    else:
        ESTELA.unlink(missing_ok=True)
    recargar_kitty()
