# Contributing · Colaborar

**Bugs · Fallos.** Open an issue with · Abre un *issue* con:
- your distro and the output of · tu distribución y la salida de
  `hyprctl version | head -1; noctalia --version; qs --version`
- the output of · la salida de `./install.sh --check`
- what you did, what you expected, what happened · qué hiciste, qué esperabas y qué pasó
- animation log · registro de la animación:
  `qs -p ~/.local/share/bankai-rice/liberacion/shell.qml log`

Remove personal data before pasting logs · Quita datos personales antes de pegar registros.

**Pull requests** are welcome in English or Spanish · son bienvenidos en español o inglés.
Keep every change reversible: whatever `activar` changes, `desactivar` must restore.
Todo cambio debe poder deshacerse: lo que `activar` modifique, `desactivar` lo tiene que devolver.

If you edit `aura.frag`, rebuild it · Si editas `aura.frag`, recompílalo:
`/usr/lib/qt6/bin/qsb --qt6 -o aura.frag.qsb aura.frag`
