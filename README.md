# 卍解 Bankai Rice

**English** · [Español](README.es.md) · version 1.2.0 · [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · MIT

A Japanese, sword-release themed rice for **Hyprland + Noctalia**, with a one-click switch:
turn it on for the whole look, turn it off and your desktop goes back to how it was.

![liberation animation](docs/img/liberation-minimal.webp)

▶ [Watch with sound (MP4, 1920×1200, 60 fps)](docs/video/liberation-minimal.mp4)

## What you get

- **Liberation animation** when you unlock or log in: ink, 卍解, a single brush slash, sakura
  petals, and the screen splits open onto your desktop. Two styles:

  | Minimal (default) · `estilo = minimo` | Classic · `estilo = clasico` |
  |---|---|
  | ![Minimal (default)](docs/img/liberation-minimal.webp) | ![Classic](docs/img/liberation-classic.webp) |
  | [Watch with sound](docs/video/liberation-minimal.mp4) | [Watch with sound](docs/video/liberation-classic.mp4) |

- **Color theme** with a graphical editor (windows, bar, terminal, Dolphin, folders).
- **Hanging tanzaku clock** on the desktop; click it for the calendar. Petals in the wind.
- **Lock screen** with vertical clock, date and seal, plus three generated wallpapers:

  | luna | enso | sakura |
  |---|---|---|
  | ![luna](docs/img/wallpaper-luna.png) | ![enso](docs/img/wallpaper-enso.png) | ![sakura](docs/img/wallpaper-sakura.png) |

- **Bankai band** in the middle of the bar (several designs per Bankai).

  ![bar designs](docs/img/bar-designs.png)

- Kanji workspace numbers, *shōji* window gaps, soft animations, window aura, Kitty sword-trail
  cursor, a fastfetch with its own artwork, a *fūrin* notification chime and an optional boot splash.

## Requirements

It is built for one specific stack. **It will not work on KDE, GNOME or waybar setups.**

| Required | Notes |
|---|---|
| Hyprland **with a Lua config** (`~/.config/hypr/hyprland.lua`) | hyprlang configs are not supported |
| [Noctalia](https://noctalia.dev) **v5** | running |
| Quickshell (`qs`) | 0.3 or newer |
| Python 3 with Pillow and NumPy | |
| librsvg, ffmpeg, PipeWire, libnotify, fontconfig | |

```bash
sudo pacman -S --needed hyprland noctalia quickshell python python-pillow python-numpy \
  librsvg ffmpeg pipewire libnotify fontconfig
```

Optional, each one unlocks a feature: `kitty` (cursor trail), `fish` + `fastfetch` (fetch art),
`dolphin` (file manager colors), `python-gobject gtk4` (color editor), `kora-icon-theme` from the
AUR (tinted folders).

**Tested on:** CachyOS, Hyprland 0.57.2, Noctalia 5.8.0, Quickshell 0.3.2. Other versions may work
but have not been tried. Reports are welcome.

## Install

```bash
git clone https://github.com/crash031001/bankai-rice.git
cd bankai-rice
./install.sh --check   # only checks requirements
./install.sh           # no sudo; does not switch anything on
```

Then open **Bankai Rice** from your app menu (or run
`python3 ~/.local/share/bankai-rice/tema.py`). Run it again to turn the theme off.
Log out and back in once so the new fonts are picked up.

**Update:** turn the theme off, `git pull`, run `./install.sh` again. Your settings are kept.

## Customize

Open **Bankai Rice Settings** from your app menu. Everything is one click away and shows right away:
Bankai, animation, speed, sound, name, bar design, clock aura and icons, lock background and effects.
The window is in English or Spanish, following your system (the color editor, terminal messages and
setting names are in Spanish).

![Settings window](docs/img/settings.png)

Prefer files or the terminal? Everything lives in `~/.config/bankai-rice/`, and
`python3 ~/.local/share/bankai-rice/tema.py ajuste` lists every option.

| File | What it changes |
|---|---|
| `efectos.txt` | effects on/off, sound, speed, animation style, clock monitor |
| `colores.txt` | every color (or use **Bankai Rice Colors** in the app menu) |
| `bankai-nombre.txt` | the name of *your* Bankai (classic style) |
| `fondo-bloqueo.txt` | `luna`, `enso`, `sakura`, `seleccionado` or a path to your image |
| `bankai.txt` | bar design (or the *Bar* tab) |
| `iconos.txt` | icons on the clock strip |

| `efectos.txt` key | Values |
|---|---|
| `estilo` | `minimo`, `clasico` |
| `velocidad` | `lenta`, `normal`, `rapida` |
| `sonido` | `templo`, `taiko`, `acero`, `no` (the variants apply to the classic style) |
| `aura_reloj` (Tensa Zangetsu's clock) | `quieta` (still, no cost), `viva` (moves while the desktop is clear), `no` |
| `aura_figura` (swordsman, classic animation) | `viva` (burns), `quieta` (still), `no` |
| `animacion`, `estela`, `viento`, `kanji`, `aura`, `transicion` | `si`, `no` |
| `monitor` | e.g. `DP-1`; empty = laptop panel |

```bash
cd ~/.local/share/bankai-rice
python3 liberar.py          # preview the animation
python3 tema.py fondo enso  # change the lock wallpaper
python3 tema.py bankai      # list the bar designs
python3 tema.py bankai 2    # use one (or: bankai siguiente, the next one)
```

### Clock strip icons

![clock icons](docs/img/clock-icons.png)

The icons at the bottom of the hanging clock are decorative and yours to choose, up to four:

```bash
python3 ~/.local/share/bankai-rice/tema.py iconos flor espada luna
python3 ~/.local/share/bankai-rice/tema.py iconos 侍 ~/Pictures/my-icon.svg
python3 ~/.local/share/bankai-rice/tema.py iconos ninguno
```

Built in: `cafe musica codigo juego libro corazon luna sol flor gato espada estrella
cadena hoja llama`. You can also
use any single kanji or letter, or your own SVG/PNG (it is tinted to match; use a transparent
background). You can edit `~/.config/bankai-rice/iconos.txt` instead, one per line; the clock
updates when you save.

## What it touches

On activation it records your current values in `~/.local/state/bankai-rice/` and restores them
when you switch it off. It changes Noctalia settings (through `noctalia msg`), adds one guarded
line to `hyprland.lua` and to `kitty.conf` (copies are kept in `~/.local/state/bankai-rice/copias`),
and changes the GTK/KDE icon theme and font.

App colors follow the palette only for the **Noctalia templates you have enabled**
(Settings → Theming): enable Hyprland, GTK, Qt, KDE and Kitty for the full effect.

## Uninstall

```bash
~/.local/share/bankai-rice/uninstall.sh          # keeps your settings
~/.local/share/bankai-rice/uninstall.sh --purge  # removes them too
```

Noctalia may keep a few disabled widget entries in its `settings.toml`; they are harmless.

## Choose your Bankai

Open **Bankai Rice Settings**, or:

```bash
cd ~/.local/share/bankai-rice
python3 tema.py paquetes                 # list
python3 tema.py paquete tensa-zangetsu   # switch
```

| Pack | |
|---|---|
| `yozakura-issen` 夜桜一閃 | Original: night blossoms, ink and a single slash |
| `tensa-zangetsu` 天鎖斬月 | Ichigo Kurosaki: chain, black moon and Getsuga |

![Tensa Zangetsu: terminal art, desktop clock and bar](docs/img/tensa-zangetsu-desktop.png)

*Mockup drawn with the theme's own pieces.*

Tensa Zangetsu also has its own desktop pieces: a black moon hanging from a chain, whose red edge
fills with the minutes (click it for the calendar and a small Getsuga); five bar designs; and
terminal art of Ichigo against the moon. Notifications ring like two links
touching, and the workspace kanji is cut in half as you switch. On the lock screen the chain is the lock: it
holds a black moon with the time inside and sinks into the water where you type your password
([preview](docs/img/tensa-zangetsu-lock.jpg), mockup). The clock burns with the same aura, still or
moving: pick it in the *Clock* tab or with `tema.py aura viva`.

**Animation:** every included pack has two versions, short and extended. Pick one in the selector
(*Animación* tab) or with `tema.py estilo minimo` / `tema.py estilo clasico`.

| Tensa Zangetsu · Minimal | Tensa Zangetsu · Classic |
|---|---|
| ![Minimal](docs/img/tensa-zangetsu-minimal.webp) | ![Classic](docs/img/tensa-zangetsu-classic.webp) |
| [Watch with sound](docs/video/tensa-zangetsu-minimal.mp4) | [Watch with sound](docs/video/tensa-zangetsu-classic.mp4) |

**Bar design:** open **Bankai Rice Settings**, *Bar* tab, and click one. It changes right away, and
each Bankai remembers its own. The four classic designs work with every pack.

![Bar designs in the selector](docs/img/bar-selector.png)

A pack is checked before anything changes; if a switch fails or is interrupted, you stay on the
previous one. Your colors, name and wallpaper are kept separately for each pack. The Tensa Zangetsu
classic animation has one brief bright flash; `animacion = no` in `efectos.txt` turns animations off.

## Boot splash (optional, read first)

**Bankai Rice Boot Splash** replaces the Plymouth theme and **rebuilds your initramfs** with
`sudo`. It asks before doing anything. If boot ever fails, edit the boot entry and remove `splash`.
It is not undone by `uninstall.sh`: run it again to revert it *before* uninstalling.

## Known issues

- The animation stays preloaded while the theme is on and uses about 300 MB of RAM.
- While the animation is on, Noctalia's own lock transition is disabled (it delayed the unlock).
- After login the screen stays black (no cursor) for a few seconds while Hyprland starts; the theme
  cannot draw before that. The animation then waits for your bar and wallpaper before the slash, so
  if your wallpaper app starts after a fixed `sleep`, shortening it makes login faster.
- If Quickshell warns it was built against another Qt version, rebuild it: it may crash otherwise.
- Workspaces 1–10 are renamed to kanji; custom workspace names in that range are replaced.

## License

[MIT](LICENSE): free to use, modify and share. Fonts keep their own license, see
[THIRD_PARTY.md](THIRD_PARTY.md). Fan project, not affiliated with *Bleach* or its owners.
