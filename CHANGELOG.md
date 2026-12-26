# Changelog · Registro de cambios

This project follows [Semantic Versioning](https://semver.org/) ·
Este proyecto sigue [versionado semántico](https://semver.org/lang/es/).

## [1.4.0] - 2026-12-26

### Added · Añadido
- The swordsman of the classic animations has an aura: moving, still or off (`aura_figura`).
  El espadachín de las animaciones clásicas tiene aura: viva, quieta o sin ella (`aura_figura`).
- Illustration guide (`docs/GUIA-SILUETAS.md`), tracing tool (`herramientas/`) and `AGENTS.md`.
  Guía de ilustración (`docs/GUIA-SILUETAS.md`), herramienta de calco (`herramientas/`) y `AGENTS.md`.

### Changed · Cambiado
- New figures: a ronin in the main theme and Ichigo in Tensa Zangetsu. Cloth now waves in the wind.
  Figuras nuevas: un ronin en el tema principal e Ichigo en Tensa Zangetsu. La ropa ondea con el viento.
- New terminal art for Tensa Zangetsu: Ichigo in profile against the moon, and a cleaner info block.
  Lámina nueva de la terminal en Tensa Zangetsu: Ichigo de perfil ante la luna, y los datos más limpios.
- New scenery: a hill of susuki grass, and the ronin on the summit of the `luna` lock background.
  Escenario nuevo: una loma de hierba susuki, y el ronin en la cumbre del fondo de bloqueo `luna`.

### Fixed · Corregido
- No more dark blotches on the moon in the classic Tensa Zangetsu animation, perfectly round moon in the
  main one, and a slash that always ends in a point. Smoother `enso` and `luna` lock backgrounds.
  Sin manchas oscuras en la luna de la animación clásica de Tensa Zangetsu, luna perfectamente redonda en
  la principal y un tajo que siempre acaba en punta. Fondos de bloqueo `enso` y `luna` más suaves.

## [1.3.0] - 2026-12-26

### Added · Añadido
- "Bankai Rice Settings": one window for everything (Bankai, animation, speed, sound, name, bar, clock,
  lock background and effects), in English and Spanish. `tema.py ajuste` does the same from a terminal.
  "Bankai Rice Settings": una ventana para todo (Bankai, animación, velocidad, sonido, nombre, barra,
  reloj, fondo de bloqueo y efectos), en español e inglés. `tema.py ajuste` hace lo mismo en la terminal.
- Bankai packs: each one brings its own colors, name, lock wallpaper, window style, sound and
  animation. Switch with "Bankai Rice Settings" or `tema.py paquete NAME`.
  Paquetes de Bankai: cada uno trae colores, nombre, fondo de bloqueo, estilo de ventanas, sonido y
  animación. Se cambian con "Bankai Rice Settings" o `tema.py paquete NOMBRE`.
- First pack: Tensa Zangetsu (天鎖斬月). The original theme is now the pack `yozakura-issen`.
  Primer paquete: Tensa Zangetsu (天鎖斬月). El tema original pasa a ser el paquete `yozakura-issen`.
- Two animations for Tensa Zangetsu, each with its own sound: minimal (the chain is cut and the black
  moon opens onto the desktop) and classic (swordsman, eclipse and Getsuga). Choose in the selector's
  *Animación* tab or with `tema.py estilo`.
  Dos animaciones para Tensa Zangetsu, cada una con su sonido: mínima (se corta la cadena y la luna
  negra se abre al escritorio) y clásica (espadachín, eclipse y Getsuga). Se elige en la pestaña
  *Animación* del selector o con `tema.py estilo`.
- Packs can bring their own desktop clock, bar mark and terminal art. Tensa Zangetsu has all three.
  Los paquetes pueden traer su reloj, su marca para la barra y su imagen de terminal. Tensa Zangetsu
  trae los tres.
- Five bar designs for Tensa Zangetsu, and a *Barra* tab in the selector with previews: one click
  changes the design. `tema.py bankai` lists them and `bankai siguiente` goes to the next one.
  Cinco diseños de barra para Tensa Zangetsu y una pestaña *Barra* en el selector con vista previa:
  un clic cambia el diseño. `tema.py bankai` los enumera y `bankai siguiente` pasa al próximo.
- Tensa Zangetsu also gets its own notification sound, a workspace kanji cut by a slash and its own
  clock icons. New icons for everyone: `cadena`, `hoja`, `llama`. Each pack remembers its icons.
  Tensa Zangetsu tiene además su sonido de notificación, el kanji del espacio de trabajo partido de un
  tajo y sus iconos de reloj. Iconos nuevos para todos: `cadena`, `hoja`, `llama`. Cada paquete
  recuerda los suyos.
- Tensa Zangetsu lock screen redrawn as one scene: chain, black moon with the time inside, spiritual
  pressure and its reflection in the water.
  Bloqueo de Tensa Zangetsu redibujado como una sola escena: cadena, luna negra con la hora dentro,
  presión espiritual y su reflejo en el agua.
- Tensa Zangetsu's clock has an aura: still, moving or off (`aura_reloj`, `tema.py aura`, selector).
  El reloj de Tensa Zangetsu tiene aura: quieta, viva o sin ella (`aura_reloj`, `tema.py aura`, selector).
- Safe switching: packs are checked and rehearsed first, a failed or interrupted switch is undone,
  and your own tweaks are kept separately for each pack.
  Cambio seguro: se comprueba y ensaya antes, un cambio fallido o cortado se deshace, y tus retoques
  se guardan por separado en cada paquete.

### Fixed · Corregido
- Switching the theme on failed when a workspace had a name instead of a number.
  Activar el tema fallaba si algún espacio de trabajo tenía nombre en vez de número.
- The login animation could be cut short at 9 s while the desktop was still loading.
  La animación de entrada podía cortarse a los 9 s con el escritorio aún cargando.
- `monitor = DP-1` was read as `DP`, so the clock never moved to the chosen screen.
  `monitor = DP-1` se leía como `DP`, así que el reloj nunca iba a la pantalla elegida.

## [1.2.0] - 2026-12-26

Published together with 1.3.0 · Publicada junto con la 1.3.0.

### Changed · Cambiado
- At login the animation covers the screen from its first frame and holds, with everything written
  and petals falling, until the bar and wallpaper are ready (12 s at most). Then the slash plays whole.
  Al iniciar sesión la animación tapa la pantalla desde su primer fotograma y aguanta, con todo
  escrito y pétalos cayendo, hasta que están la barra y el fondo (12 s como mucho). Luego el tajo
  sale entero.

### Fixed · Corregido
- The desktop, or Hyprland's default wallpaper, no longer shows before the login animation.
  Ya no asoma el escritorio, ni el fondo de fábrica de Hyprland, antes de la animación de entrada.
- The cursor stays hidden on the black screen until the login animation ends (16 s safety limit).
  El cursor queda oculto sobre la pantalla en negro hasta que acaba la entrada (límite de 16 s).

## [1.1.0] - 2026-12-25

### Added · Añadido
- Choose the icons on the clock strip (`iconos.txt` or `tema.py iconos`): 12 built-in icons,
  any kanji or letter, or your own SVG/PNG.
  Elige los iconos de la tira del reloj (`iconos.txt` o `tema.py iconos`): 12 incluidos,
  cualquier kanji o letra, o tu propio SVG/PNG.

## [1.0.1] - 2026-12-25

### Changed · Cambiado
- New demo videos: both animations complete, at 60 fps, with sound (rendered frame by frame
  from the real animation).
  Videos de demostración nuevos: las dos animaciones completas, a 60 fps y con sonido
  (generados fotograma a fotograma desde la animación real).

## [1.0.0] - 2026-12-25

First public release · Primera versión pública.

### Added · Añadido
- One-click theme switch that restores your previous settings.
  Interruptor de un clic que devuelve tus ajustes anteriores.
- Liberation animation on unlock and login, `minimo` and `clasico` styles, synthesized sounds.
  Animación al desbloquear e iniciar sesión, estilos `minimo` y `clasico`, sonidos sintetizados.
- Color editor, hanging clock, lock screen with three generated wallpapers, four bar designs.
  Editor de colores, reloj colgante, bloqueo con tres fondos generados, cuatro diseños de barra.
- Kanji workspaces, window styling, Dolphin colors, Kitty cursor trail, fastfetch art,
  optional boot splash.
  Espacios en kanji, estilo de ventanas, colores de Dolphin, estela en Kitty, fastfetch,
  animación de arranque opcional.
- Installer with requirement check, and uninstaller.
  Instalador con comprobación de requisitos, y desinstalador.

[1.0.0]: https://github.com/crash031001/bankai-rice/releases/tag/v1.0.0
[1.0.1]: https://github.com/crash031001/bankai-rice/releases/tag/v1.0.1
[1.4.0]: https://github.com/crash031001/bankai-rice/releases/tag/v1.4.0
[1.3.0]: https://github.com/crash031001/bankai-rice/releases/tag/v1.3.0
[1.2.0]: https://github.com/crash031001/bankai-rice/commit/8387eb1
[1.1.0]: https://github.com/crash031001/bankai-rice/releases/tag/v1.1.0
