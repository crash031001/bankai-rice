"""Dónde vive cada cosa. El programa se instala en una carpeta y tus ajustes van aparte."""
from pathlib import Path

H = Path.home()
APP = Path(__file__).resolve().parent            # ~/.local/share/bankai-rice
CONF = H / ".config/bankai-rice"                 # ajustes del usuario (sobreviven a actualizar)
STATE = H / ".local/state/bankai-rice"           # foto de tu escritorio antes de activar
CONF.mkdir(parents=True, exist_ok=True)
STATE.mkdir(parents=True, exist_ok=True)
