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

## Bankai packs · Paquetes de Bankai

A pack is a folder with a `paquete.json` · Un paquete es una carpeta con un `paquete.json`:
`formato` (1), `nombre`, `lectura`, `descripcion`, `colores`, `fondo`, `ventanas`, `animacion`,
`barra` (up to · hasta 9 `{nombre, piezas: [{texto, color, letra?, placa?, filo?}]}`), `terminal` (`lema`, `color`, `sobrio`), `iconos`, `reloj`, `espacio`, `bloqueo` (`x`, `y`, `radio`: circle of the pack's own lock background
that holds the time, as fractions of its width and height).
See · Mira `src/bankai/tensa-zangetsu/`.

- **Your own, data only · Propio, solo datos:** `~/.config/bankai-rice/paquetes/my-pack/paquete.json`.
  Code is never run from there · Nunca se ejecuta código de ahí.
- **Included in the project, may have code · Incluido en el proyecto, puede llevar código:**
  `src/bankai/`, with `EscenaMinima.qml` (`minimo`, short) and `Escena.qml` (`clasico`, extended) (`t` in seconds; it must rest cleanly at `pausa`, be fully
  transparent at `fin`), `Reloj.qml` (needs `fecha`, `tema`, `iconos`, `zona`, `pulsado()`, `mecer()`,
  `respirar()`; nothing may animate at rest), `Espacio.qml` (`letra`, `fuente`, `tema`, `ir()`, `fin()`) and `piezas.py` (`crear`, optional `PARTITURAS`, `aviso`, `fondo`, `ilustrar`). It is reviewed before merging · Se revisa antes de aceptarlo.
- No screenshots, logos or audio from the anime. Silhouettes are traced and credited (`docs/GUIA-SILUETAS.md`) ·
  Sin capturas, logos ni audio del anime. Las siluetas se calcan y se acreditan: `docs/GUIA-SILUETAS.md`.

If you edit a `.frag`, rebuild it · Si editas un `.frag`, recompílalo:
`/usr/lib/qt6/bin/qsb --qt6 -o aura.frag.qsb aura.frag`
