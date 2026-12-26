#!/usr/bin/env bash
# Bankai Rice — uninstaller / desinstalador.   uninstall.sh [--purge]
set -euo pipefail
APP="$HOME/.local/share/bankai-rice"
ESTADO="$HOME/.local/state/bankai-rice"
if [ -f "$ESTADO/antes.json" ]; then
    echo "== Restoring your desktop / Devolviendo tu escritorio"
    python3 "$APP/tema.py" desactivar
fi
command -v qs >/dev/null && { qs -p "$APP/reloj/shell.qml" kill 2>/dev/null || true; qs -p "$APP/liberacion/shell.qml" kill 2>/dev/null || true; }
# quita solo las líneas que añadimos
quitar_gancho() { # archivo  patrón-de-la-línea
    [ -f "$1" ] || return 0
    sed -i "/Bankai Rice (solo si/d; /$2/d" "$1"
    sed -i -e :a -e '/^\n*$/{$d;N;ba' -e '}' "$1"
}
quitar_gancho "$HOME/.config/hypr/hyprland.lua" 'require("bankai-rice")'
quitar_gancho "$HOME/.config/kitty/kitty.conf" '^globinclude bankai-rice'
rm -f "$HOME/.local/share/applications"/bankai-rice*.desktop "$HOME/.config/noctalia/palettes/BankaiRice.json"
rm -rf "$HOME/.local/share/fonts/bankai-rice" "$HOME/.local/share/sounds"/bankai-rice* "$APP"
command -v fc-cache >/dev/null && fc-cache -f >/dev/null
if [ "${1:-}" = "--purge" ]; then
    rm -rf "$HOME/.config/bankai-rice" "$ESTADO"
else
    echo "Your settings are kept in ~/.config/bankai-rice (use --purge to delete)."
fi
echo "Uninstalled / Desinstalado."
