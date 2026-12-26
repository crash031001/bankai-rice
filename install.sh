#!/usr/bin/env bash
# Bankai Rice — installer / instalador.   ./install.sh [--check]
# It never uses sudo and does not switch the theme on by itself.
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"
APP="$HOME/.local/share/bankai-rice"
MENU="$HOME/.local/share/applications"

falta=(); paquetes=()
pide() {   # comando  paquete-de-Arch
    command -v "$1" >/dev/null || { falta+=("$1"); paquetes+=("$2"); }
}
modulo() { # módulo-de-python  paquete
    python3 -c "import $1" 2>/dev/null || { falta+=("python: $1"); paquetes+=("$2"); }
}

echo "Bankai Rice $(cat "$AQUI/VERSION")"
echo "== Checking requirements / Comprobando requisitos"
pide hyprctl hyprland
pide noctalia noctalia
pide qs quickshell
pide python3 python
pide rsvg-convert librsvg
pide ffmpeg ffmpeg
pide pw-play pipewire
pide notify-send libnotify
pide fc-cache fontconfig
if command -v python3 >/dev/null; then
    modulo PIL python-pillow
    modulo numpy python-numpy
fi
if ((${#falta[@]})); then
    printf 'Missing / Falta: %s\n' "${falta[*]}"
    printf 'Arch / CachyOS:  sudo pacman -S --needed %s\n' "$(printf '%s\n' "${paquetes[@]}" | sort -u | tr '\n' ' ')"
    exit 1
fi
if [ ! -f "$HOME/.config/hypr/hyprland.lua" ]; then
    echo "Hyprland must use a Lua config (~/.config/hypr/hyprland.lua)."
    echo "Hyprland debe usar configuración en Lua. No se instala nada."
    exit 1
fi
noctalia msg status >/dev/null 2>&1 || { echo "Noctalia is not running / Noctalia no está en marcha."; exit 1; }
echo "OK"

echo "== Optional / Opcionales"
for par in "kitty:terminal effects / efectos de terminal" "fish:image in fastfetch / imagen en fastfetch" \
           "fastfetch:custom fetch" "dolphin:file manager colors / colores de Dolphin"; do
    command -v "${par%%:*}" >/dev/null && echo "  [x] ${par%%:*}" || echo "  [ ] ${par%%:*} — ${par#*:}"
done
python3 -c 'import gi; gi.require_version("Gtk","4.0"); from gi.repository import Gtk' 2>/dev/null \
    && echo "  [x] gtk4 (color editor / editor de colores)" || echo "  [ ] python-gobject gtk4 — color editor / editor de colores"
if [ -f /usr/share/icons/kora/places/scalable/folder.svg ] || [ -f "$HOME/.local/share/icons/kora/places/scalable/folder.svg" ] \
   || [ -f "$HOME/.local/share/icons/kora-pgrey/places/scalable/folder.svg" ]; then
    echo "  [x] kora icons (tinted folders / carpetas teñidas)"
else
    echo "  [ ] kora-icon-theme (AUR) — tinted folders / carpetas teñidas"
fi
[ "${1:-}" = "--check" ] && exit 0

echo "== Installing / Instalando en $APP"
if [ -f "$HOME/.local/state/bankai-rice/antes.json" ]; then
    echo "The theme is ON: switch it off before updating / Desactiva el tema antes de actualizar."
    echo "If that fails (1.1.0 or older), close any workspace that has a name instead of a number and retry."
    echo "Si falla (1.1.0 o anterior), cierra los espacios de trabajo que tengan nombre en vez de número y repite."
    exit 1
fi
mkdir -p "$APP" "$MENU"
cp -r "$AQUI"/src/. "$APP"/
cp "$AQUI/uninstall.sh" "$AQUI/VERSION" "$APP"/
chmod +x "$APP"/tema.py "$APP"/colores.py "$APP"/selector.py "$APP"/liberar.py "$APP"/arranque.sh "$APP"/uninstall.sh
python3 "$APP/tema.py" inicializar

acceso() { # archivo  nombre  comentario  icono  terminal  comando
    printf '[Desktop Entry]\nType=Application\nName=%s\nComment=%s\nIcon=%s\nTerminal=%s\nExec=%s\nCategories=Settings;\n' \
        "$2" "$3" "$4" "$5" "$6" > "$MENU/$1.desktop"
    chmod +x "$MENU/$1.desktop"
}
acceso bankai-rice "Bankai Rice" "Toggle the theme / Activar o desactivar" preferences-desktop-theme false "python3 $APP/tema.py alternar"
acceso bankai-rice-colores "Bankai Rice Colors" "Theme colors / Colores del tema" preferences-desktop-color false "python3 $APP/colores.py"
acceso bankai-rice-selector "Bankai Rice Settings" "Bankai, animation, bar, clock, lock screen and effects / Ajustes del tema" preferences-desktop-wallpaper false "python3 $APP/selector.py"
acceso bankai-rice-arranque "Bankai Rice Boot Splash" "Optional, asks for password / Opcional, pide contraseña" preferences-system true "bash $APP/arranque.sh"

cat <<FIN

Done / Listo.
  Toggle / Activar:   "Bankai Rice" in your app menu,  or   python3 $APP/tema.py
  Settings window / Ventana de ajustes:  "Bankai Rice Settings",  or   python3 $APP/selector.py
  Files / Archivos: ~/.config/bankai-rice/
  Remove / Quitar:    $APP/uninstall.sh
FIN
