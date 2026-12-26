# Guía de siluetas e ilustraciones

Léela **antes** de dibujar, cambiar o añadir cualquier figura, escena o fondo. Vale para personas y para
cualquier IA que trabaje en el proyecto.

## La regla de la casa

**Las figuras no se inventan con código: se parte de una silueta de verdad.** Se probó lo contrario dos veces
(figuras escritas a mano y un «taller» con funciones de pelo, manos y tela) y siempre salían genéricas,
blandas y sin personalidad. Lo que funciona:

1. **Buscar** varias siluetas o ilustraciones del personaje (Pinterest u otras webs), en distintas poses.
   Cada Bankai lleva a **su** personaje; la versión principal lleva un samurái o ronin sin sombrero.
2. **Guardarlas** en la carpeta de referencias del autor (`~/Descargas/Siluetas`), nunca en el repositorio.
   Apunta la página de cada una: hará falta para los créditos.
3. **Mirarlas ampliadas** (cara, pelo, manos, bajos de la ropa) y elegir con la lista de abajo.
4. **Calcarla** con `herramientas/calcar.py` y una receta. No se redibuja ni se «mejora» el contorno.
5. **Trabajar encima:** capas, color, luz, viento, aura y escena.
6. **Créditos** en `THIRD_PARTY.md`. Antes de publicar, el autor del proyecto confirma que se puede usar.

## Elegir la imagen

- Se reconoce al personaje en negro y a 100 px de alto. Si no, es otra pose.
- Manos y espada se leen contra el vacío, sin fundirse con el cuerpo.
- Alto contraste y contorno limpio; mejor 700 px de figura que 300. Vale JPEG: el umbral quita el grano.
- Mira dónde está cortada: un borde recto abajo hay que esconderlo en humo, suelo o fuera de plano.

## Qué tienen las buenas (para juzgar y para componer)

| Parte | Lo que se ve | El error típico |
|---|---|---|
| Pelo | Pinchos de lados rectos y base ancha, astillas finas entre los grandes, valles en seco, todos con una dirección | Rizos, o una estrella que irradia igual por todos lados |
| Cara | Pequeña y baja bajo el pelo; nariz en punta, mandíbula recta, mentón en ángulo; un corte de luz la separa del cuello | Globo con bultos |
| Cuerpo | Alto y delgado, tramos casi rectos que se quiebran en hombro, codo y puño | Brazos de goma |
| Manos | Pequeñas y angulosas; el puño de la manga se abre y las enmarca | Muñones o dedos sueltos |
| Tela | Una sola masa grande con un borde tenso y largo, y el otro roto en jirones desiguales | Tres tiras iguales |
| Espada | Finísima y muy larga; da la diagonal de la imagen | Gruesa y corta |
| Interior | Negro puro. O sin líneas, o líneas de verdad con papel debajo | Rayitas grises de relleno |

La fuerza está en el **reparto**: mucha masa negra, un vacío limpio alrededor y un solo acento de color.

## Calcar

    python3 -m venv /tmp/calco && /tmp/calco/bin/pip install potracer numpy pillow
    /tmp/calco/bin/python herramientas/calcar.py herramientas/recetas/ichigo.json IMAGEN salida.json

La receta es un JSON: `caja` (recorte), `escala` (8 va bien), `suave`, `umbral` y `capas`, cada una con los
polígonos que la forman, en píxeles del recorte. Consejos aprendidos:

- **Capas que se solapen** unos píxeles donde se unen: si casan justo, al moverse se abre una rendija.
- Separa lo que se mueve (tela, moño) de lo que no (torso, manos, espada, pies).
- Dibujo a líneas (como el ronin): `relleno` saca el papel que va debajo. `hueco` cierra las rendijas del
  contorno; quita con `fuera` lo que sobre alrededor de la cara y entre los pies.
- `motas` descarta la suciedad del JPEG.

| Figura | Datos | Quién la dibuja |
|---|---|---|
| Ronin (principal) | `src/siluetas/ronin.json` | `src/figura.py` |
| Ichigo en Bankai | `src/bankai/tensa-zangetsu/ichigo.json` | `_figura()` en su `piezas.py` |
| Ichigo de perfil | `src/bankai/tensa-zangetsu/ichigo-perfil.json` | `ilustrar()` en su `piezas.py` |

Una lámina para la terminal lleva **fondo opaco** (en una terminal translúcida el negro sin fondo se pierde),
otra silueta que la de la animación, y la luna detrás de **toda** la figura: lo que cae fuera no se lee.

## Animar

- **Viento** (`src/liberacion/viento.frag`): la tela ondea desde un pivote (la cintura) y crece hacia el borde.
  Mejor que girar la capa entera. `desde`/`hasta` son distancias al pivote en altos de imagen.
- **Aura** (`src/liberacion/halo.frag`): nace de la silueta difuminada (`figura.halo()`).
- El forro o la segunda capa va con un pequeño retraso respecto a la primera: eso da el peso.
- En el momento del golpe, sin aura ni luz: solo tinta y papel.

**Todo efecto decorativo se puede apagar**: clave en `efectos.txt`, entrada en `AJUSTES` (`tema.py`), control
en la ventana (`selector.py`, español e inglés) y lectura en vivo desde el QML. Modelo: `aura_figura`
(`viva`, `quieta`, `no`).

## Componer la escena

- **Una escena, un eje, un protagonista.** Cada cosa está por algo: la cadena sostiene la luna, la luna guarda
  la hora. Si un elemento se puede quitar sin que se note, sobra.
- La luna o la luz van **detrás** de la figura: es lo que la recorta. Fuera de ella, un filo de luz fino.
- El suelo pertenece al mundo (loma, hierba *susuki*, humo, agua) y se mueve con el mismo viento que la ropa.
- Los kanji no pisan cara, espada ni jirones. Comprueba 16:10 y 16:9.
- Negros que se distingan del fondo; degradados con algo de grano para que no salgan bandas.

**Símbolos prohibidos:** disco rojo sobre fondo claro con rayos (Sol Naciente), y 卍 negro en círculo blanco
sobre rojo. El 卍 va siempre escrito en vertical, junto a 解 y a pincel.

## Antes de darlo por bueno

1. A 100 px de alto y en negro, ¿se sabe quién es y qué hace?
2. Ampliado al 300 %: sin rendijas, sin escalones, sin trozos sueltos.
3. En la escena real, a varios instantes (`qml` sin pantalla): reposo, golpe y salida.
4. Con el aura en sus tres valores, y con otros colores de acento.
5. Regenera `vista*.jpg`, `src/vistas/`, `docs/img/` y `docs/video/`.
