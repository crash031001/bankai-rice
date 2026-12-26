# 卍解 Bankai Rice

[English](README.md) · **Español** · versión 1.2.0 · [Cambios](CHANGELOG.md) · [Colaborar](CONTRIBUTING.md) · MIT

Un tema japonés, inspirado en las liberaciones de espada, para **Hyprland + Noctalia**, con un
interruptor: lo activas y cambia todo el aspecto; lo desactivas y tu escritorio vuelve a como estaba.

![animación de liberación](docs/img/liberation-minimal.webp)

▶ [Ver con sonido (MP4, 1920×1200, 60 fps)](docs/video/liberation-minimal.mp4)

## Qué incluye

- **Animación de liberación** al desbloquear o iniciar sesión: tinta, 卍解, un tajo de pincel,
  pétalos de cerezo, y la pantalla se parte y deja ver tu escritorio. Dos estilos:

  | Mínima (por defecto) · `estilo = minimo` | Clásica · `estilo = clasico` |
  |---|---|
  | ![Mínima (por defecto)](docs/img/liberation-minimal.webp) | ![Clásica](docs/img/liberation-classic.webp) |
  | [Ver con sonido](docs/video/liberation-minimal.mp4) | [Ver con sonido](docs/video/liberation-classic.mp4) |

- **Tema de colores** con editor gráfico (ventanas, barra, terminal, Dolphin, carpetas).
- **Reloj colgante** (*tanzaku*) en el escritorio; con un clic abre el calendario. Pétalos al viento.
- **Pantalla de bloqueo** con hora en vertical, fecha y sello, y tres fondos generados:

  | luna | enso | sakura |
  |---|---|---|
  | ![luna](docs/img/wallpaper-luna.png) | ![enso](docs/img/wallpaper-enso.png) | ![sakura](docs/img/wallpaper-sakura.png) |

- **Banda Bankai** en el centro de la barra (varios diseños por Bankai).

  ![diseños de barra](docs/img/bar-designs.png)

- Espacios de trabajo en kanji, ventanas estilo *shōji*, animaciones suaves, aura en la ventana
  activa, estela de katana en Kitty, fastfetch con ilustración propia, campanilla *fūrin* en las
  notificaciones y animación de arranque opcional.

## Requisitos

Está hecho para una combinación concreta. **No funciona en KDE, GNOME ni configuraciones con waybar.**

| Necesario | Notas |
|---|---|
| Hyprland **configurado en Lua** (`~/.config/hypr/hyprland.lua`) | no admite hyprlang |
| [Noctalia](https://noctalia.dev) **v5** | en marcha |
| Quickshell (`qs`) | 0.3 o posterior |
| Python 3 con Pillow y NumPy | |
| librsvg, ffmpeg, PipeWire, libnotify, fontconfig | |

```bash
sudo pacman -S --needed hyprland noctalia quickshell python python-pillow python-numpy \
  librsvg ffmpeg pipewire libnotify fontconfig
```

Opcionales, cada uno activa una función: `kitty` (estela del cursor), `fish` + `fastfetch`
(ilustración), `dolphin` (colores del gestor de archivos), `python-gobject gtk4` (editor de colores),
`kora-icon-theme` del AUR (carpetas teñidas).

**Probado en:** CachyOS, Hyprland 0.57.2, Noctalia 5.8.0, Quickshell 0.3.2. Otras versiones pueden
funcionar, pero no se han probado.

## Instalación

```bash
git clone https://github.com/crash031001/bankai-rice.git
cd bankai-rice
./install.sh --check   # solo comprueba los requisitos
./install.sh           # sin sudo; no activa nada
```

Después abre **Bankai Rice** en el menú de aplicaciones (o ejecuta
`python3 ~/.local/share/bankai-rice/tema.py`). Al abrirlo otra vez se desactiva.
Cierra sesión una vez para que se carguen las tipografías nuevas.

**Actualizar:** desactiva el tema, `git pull` y vuelve a ejecutar `./install.sh`. Tus ajustes se conservan.

## Personalizar

Abre **Bankai Rice Settings** en tu menú de aplicaciones. Todo se cambia con un clic y se ve al momento:
Bankai, animación, velocidad, sonido, nombre, diseño de la barra, aura e iconos del reloj, fondo de
bloqueo y efectos. La ventana sale en español o inglés, según tu sistema.

![Ventana de ajustes](docs/img/settings.png)

¿Prefieres archivos o la terminal? Todo está en `~/.config/bankai-rice/`, y
`python3 ~/.local/share/bankai-rice/tema.py ajuste` enumera cada opción.

| Archivo | Qué cambia |
|---|---|
| `efectos.txt` | efectos, sonido, velocidad, estilo de animación, monitor del reloj |
| `colores.txt` | todos los colores (o usa **Bankai Rice Colors** en el menú) |
| `bankai-nombre.txt` | el nombre de *tu* Bankai (estilo clásico) |
| `fondo-bloqueo.txt` | `luna`, `enso`, `sakura`, `seleccionado` o la ruta de tu imagen |
| `bankai.txt` | diseño de la barra (o la pestaña *Barra*) |
| `iconos.txt` | iconos de la tira del reloj |

| Clave de `efectos.txt` | Valores |
|---|---|
| `estilo` | `minimo`, `clasico` |
| `velocidad` | `lenta`, `normal`, `rapida` |
| `sonido` | `templo`, `taiko`, `acero`, `no` (las variantes son del estilo clásico) |
| `aura_reloj` (reloj de Tensa Zangetsu) | `quieta` (no gasta), `viva` (se mueve con el escritorio despejado), `no` |
| `aura_figura` (espadachín de la animación clásica) | `viva` (arde), `quieta` (no se mueve), `no` |
| `animacion`, `estela`, `viento`, `kanji`, `aura`, `transicion` | `si`, `no` |
| `monitor` | p. ej. `DP-1`; vacío = pantalla del portátil |

```bash
cd ~/.local/share/bankai-rice
python3 liberar.py          # ver la animación
python3 tema.py fondo enso  # cambiar el fondo de bloqueo
python3 tema.py bankai      # ver los diseños de la barra
python3 tema.py bankai 2    # poner uno (o: bankai siguiente, el próximo)
```

### Iconos de la tira del reloj

![iconos del reloj](docs/img/clock-icons.png)

Los iconos de la parte baja del reloj colgante son de adorno y los eliges tú, hasta cuatro:

```bash
python3 ~/.local/share/bankai-rice/tema.py iconos flor espada luna
python3 ~/.local/share/bankai-rice/tema.py iconos 侍 ~/Imágenes/mi-icono.svg
python3 ~/.local/share/bankai-rice/tema.py iconos ninguno
```

Incluidos: `cafe musica codigo juego libro corazon luna sol flor gato espada estrella
cadena hoja llama`. También
vale cualquier kanji o letra, o tu propio SVG/PNG (se tiñe a juego; usa fondo transparente). Puedes
editar `~/.config/bankai-rice/iconos.txt` en su lugar, uno por línea; el reloj cambia al guardar.

## Qué toca en tu sistema

Al activarse guarda tus valores actuales en `~/.local/state/bankai-rice/` y los devuelve al
desactivarse. Cambia ajustes de Noctalia (con `noctalia msg`), añade una línea condicional a
`hyprland.lua` y a `kitty.conf` (guarda copias en `~/.local/state/bankai-rice/copias`), y cambia
el tema de iconos y la tipografía de GTK/KDE.

Las aplicaciones solo toman los colores a través de las **plantillas de Noctalia que tengas
activadas** (Ajustes → Temas): activa Hyprland, GTK, Qt, KDE y Kitty para el efecto completo.

## Desinstalar

```bash
~/.local/share/bankai-rice/uninstall.sh          # conserva tus ajustes
~/.local/share/bankai-rice/uninstall.sh --purge  # los borra también
```

Noctalia puede conservar algunas entradas de widgets desactivados en su `settings.toml`; no molestan.

## Elige tu Bankai

Abre **Bankai Rice Settings**, o:

```bash
cd ~/.local/share/bankai-rice
python3 tema.py paquetes                 # ver los que hay
python3 tema.py paquete tensa-zangetsu   # cambiar
```

| Paquete | |
|---|---|
| `yozakura-issen` 夜桜一閃 | Original: cerezos de noche, tinta y un solo tajo |
| `tensa-zangetsu` 天鎖斬月 | Ichigo Kurosaki: cadena, luna negra y Getsuga |

![Tensa Zangetsu: imagen de la terminal, reloj y barra](docs/img/tensa-zangetsu-desktop.png)

*Montaje hecho con las propias piezas del tema.*

Tensa Zangetsu trae además sus propias piezas de escritorio: una luna negra que cuelga de una cadena y
cuyo filo rojo se llena con los minutos (clic: calendario y un pequeño Getsuga), cinco diseños para
la barra y una lámina de terminal con Ichigo ante la luna.
Las notificaciones suenan a dos eslabones que se rozan y el kanji del espacio de trabajo se parte en dos.
En el bloqueo la cadena es el cerrojo: sostiene una luna negra con la hora dentro y se hunde en el agua
donde escribes la clave ([vista](docs/img/tensa-zangetsu-lock.jpg), simulada).
El reloj arde con la misma aura, quieta o viva: elígela en la pestaña *Reloj* o con `tema.py aura viva`.

**Animación:** cada paquete incluido tiene dos versiones, corta y extendida. Elige en el selector
(pestaña *Animación*) o con `tema.py estilo minimo` / `tema.py estilo clasico`.

| Tensa Zangetsu · Mínima | Tensa Zangetsu · Clásica |
|---|---|
| ![Mínima](docs/img/tensa-zangetsu-minimal.webp) | ![Clásica](docs/img/tensa-zangetsu-classic.webp) |
| [Ver con sonido](docs/video/tensa-zangetsu-minimal.mp4) | [Ver con sonido](docs/video/tensa-zangetsu-classic.mp4) |

**Diseño de la barra:** abre **Bankai Rice Settings**, pestaña *Barra*, y haz clic en uno. Cambia al
momento y cada Bankai recuerda el suyo. Los cuatro diseños clásicos valen con cualquier paquete.

![Diseños de la barra en el selector](docs/img/bar-selector.png)

Cada paquete se comprueba antes de tocar nada; si el cambio falla o se corta, sigues con el anterior.
Tus colores, nombre y fondo se guardan por separado en cada uno. La animación clásica de Tensa Zangetsu tiene
un destello claro muy breve; con `animacion = no` en `efectos.txt` se apagan las animaciones.

## Animación de arranque (opcional, léelo antes)

**Bankai Rice Boot Splash** cambia el tema de Plymouth y **regenera el initramfs** con `sudo`.
Pregunta antes de hacer nada. Si el arranque fallara, edita la entrada de arranque y quita `splash`.
`uninstall.sh` no lo deshace: ejecútalo otra vez para revertirlo *antes* de desinstalar.

## Problemas conocidos

- Con el tema activo, la animación queda precargada y ocupa unos 300 MB de RAM.
- Con la animación activa se desactiva la transición de bloqueo de Noctalia (retrasaba el desbloqueo).
- Tras iniciar sesión la pantalla queda en negro (sin cursor) unos segundos mientras arranca Hyprland;
  el tema no puede dibujar antes. Luego la animación espera a tu barra y tu fondo antes del tajo: si
  tu programa de fondos arranca tras un `sleep` fijo, acortarlo hace más rápida la entrada.
- Si Quickshell avisa de que se compiló con otra versión de Qt, recompílalo: puede cerrarse.
- Los espacios 1–10 pasan a kanji; si les tenías nombres propios, se sustituyen.

## Licencia

[MIT](LICENSE): úsalo, modifícalo y compártelo gratis. Las tipografías mantienen su licencia, ver
[THIRD_PARTY.md](THIRD_PARTY.md). Proyecto de fans, sin relación con *Bleach* ni sus propietarios.
