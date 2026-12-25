#!/bin/bash
# Pone o quita la animación japonesa de arranque. Pide tu contraseña y
# regenera la imagen de arranque (initramfs).
AQUI="$(cd "$(dirname "$0")" && pwd)"
T=/usr/share/plymouth/themes/japon-enso   # animación de arranque opcional
actual="$(plymouth-set-default-theme)"
fin() { echo; read -rp "Pulsa Enter para cerrar..."; exit "${1:-0}"; }
if [ "$actual" = japon-enso ]; then
    nuevo="$(cat "$T/anterior" 2>/dev/null || echo bgrt)"
    echo "Voy a QUITAR el arranque japonés y volver a «$nuevo»."
else
    nuevo=japon-enso
    echo "Voy a PONER el arranque japonés (ahora tienes «$actual»)."
fi
echo "Se regenera el initramfs de todos tus kernels. No apagues el equipo mientras tanto."
echo "Si el arranque fallara: en GRUB pulsa 'e', borra la palabra 'splash' y arranca con F10."
read -rp "¿Seguir? (s/N) " r; [[ $r == [sS] ]] || fin
if [ "$nuevo" = japon-enso ]; then
    sudo mkdir -p "$T" && sudo cp "$AQUI"/plymouth/japon-enso/* "$T"/ &&
        echo "$actual" | sudo tee "$T/anterior" >/dev/null || fin 1
fi
if sudo plymouth-set-default-theme -R "$nuevo"; then
    echo "Listo. Se verá en el próximo arranque."
else
    echo "Falló. Vuelvo a «$actual»."
    sudo plymouth-set-default-theme -R "$actual" || echo "ATENCIÓN: no apagues y revisa el error de arriba."
    fin 1
fi
fin
