import QtQuick

// 天鎖斬月, versión clásica. Cada momento tiene un solo protagonista: la luna, el espadachín, 卍解,
// la cadena que lo sella, el golpe que la parte, el nombre bajo el eclipse, y un Getsuga que abre el escritorio.
Item {
    id: e
    property real t: 0
    property real espera: 0          // al encender: tiempo parado mientras carga el escritorio
    property bool entrada: false     // al encender: nace de la tinta, sin calcar el bloqueo
    property color acento: "#e6474c"
    property color tinta: "#09090b"
    property color papel: "#f0ebe2"
    property color base: "#0e0e11"
    property string fondo: ""
    property bool estirar: false
    property color relleno: "#000000"
    property real velo: 0
    property string nombre: "天鎖斬月"
    property string lectura: "TENSA ZANGETSU"
    property string aura: "viva"     // viva · quieta · no (aura_figura en efectos.txt)
    property string piezas: "gen"    // carpeta con cadena y ruido

    // ---- partitura (segundos) ---- el reposo es en 2.12
    readonly property real sale: 0.35        // la luna llena
    readonly property real figuraEn: 0.62
    readonly property real invoca: 1.10      // 卍解
    readonly property real sella: 1.58       // la cadena cruza y se tensa
    readonly property real golpe: 2.30       // se parte: fotograma de impacto
    readonly property real nombra: 2.52      // el nombre, bajo la luna negra
    readonly property real paso_: 3.44       // desaparece de un paso
    readonly property real suelta: 3.54      // Getsuga
    readonly property real fin: 4.30

    function tramo(a, b) { return Math.max(0, Math.min(1, (t - a) / (b - a))) }
    function frena(x) { return 1 - Math.pow(1 - x, 4) }
    function suave(x) { return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2 }

    readonly property real u: height / 1000
    readonly property real reloj: t + espera
    readonly property bool impacto: t >= golpe && t < golpe + 0.09
    readonly property real roto: Math.max(0, t - golpe)
    readonly property real recoge: suave(tramo(golpe - 0.17, golpe))          // aire que se contiene
    readonly property real temblor: t < golpe ? 0.35 * recoge : Math.pow(1 - tramo(golpe, golpe + 0.32), 2)

    readonly property real alto: Math.min(172, 760 / Math.max(1, nombre.length)) * u      // cabe aunque cambies el nombre

    FontLoader { id: pincel; source: "../../liberacion/YujiSyuku-Regular.ttf" }

    // el nombre: cada kanji entra de un tajo, en su sitio
    Item {
        id: rotulo
        anchors.fill: parent
        Repeater {
            model: e.nombre.length
            Item {
                id: caja
                required property int index
                readonly property real v: e.frena(e.tramo(e.nombra + index * 0.13, e.nombra + 0.26 + index * 0.13))
                x: e.width * 0.14 - width / 2 + (1 - v) * 60 * e.u
                y: e.height * 0.5 + (index - e.nombre.length / 2) * e.alto
                width: 190 * e.u * v; height: e.alto
                clip: true
                Text {
                    width: 190 * e.u; height: parent.height
                    horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter
                    text: e.nombre.charAt(caja.index); color: "#ffffff"
                    font { family: pincel.name; pixelSize: e.alto * 0.92 }
                }
            }
        }
        Text {
            x: e.width * 0.14 + 128 * e.u; y: e.height * 0.5 - width / 2
            transformOrigin: Item.TopLeft
            rotation: 90
            text: e.lectura; color: "#ffffff"
            opacity: 0.9 * e.tramo(e.nombra + 0.50, e.nombra + 0.75)
            font { family: pincel.name; pixelSize: 25 * e.u; letterSpacing: 13 * e.u }
        }
        // 卍解, a la derecha: los dos kanji se descubren a la vez, como una sola palabra
        Repeater {
            model: ["卍", "解"]
            Item {
                required property string modelData
                required property int index
                x: e.width * 0.86 - width / 2; y: e.height * 0.46 + (index - 1) * 225 * e.u
                width: 260 * e.u; height: 236 * e.u * e.suave(e.tramo(e.invoca, e.invoca + 0.50)); clip: true
                Text {
                    width: parent.width; horizontalAlignment: Text.AlignHCenter
                    text: parent.modelData; color: "#ffffff"; font { family: pincel.name; pixelSize: 208 * e.u }
                }
            }
        }
    }
    ShaderEffectSource {
        id: texLetras
        sourceItem: rotulo; hideSource: true; visible: false
        live: e.t < e.nombra + 0.9
    }
    Image { id: nubes; source: e.piezas + "/ruido.png"; visible: false; smooth: true }
    ShaderEffectSource { id: texRuido; sourceItem: nubes; wrapMode: ShaderEffectSource.Repeat; visible: false; live: false; smooth: true; hideSource: true }

    readonly property real ruge: t < golpe ? 0 : frena(tramo(golpe, golpe + 0.5)) * (1 - 0.45 * tramo(golpe + 0.5, paso_))
    readonly property real eclipse: suave(tramo(golpe + 0.09, golpe + 0.75))
    ShaderEffect {
        anchors.fill: parent
        property real time: e.reloj
        property real ratio: width / height
        property real luna: e.suave(e.tramo(e.sale, e.sale + 0.70))
        property real llena: 1 - e.eclipse
        property real radio: 0.30 * (1 + 0.03 * e.suave(e.tramo(e.sale, e.golpe)) + 0.10 * e.ruge)
        property point centro: Qt.point(0, -0.07 + 0.13 * (1 - e.frena(e.tramo(e.sale, e.sale + 0.9))))     // sube, no aparece
        property real humo: e.suave(e.tramo(0.55, 1.9)) * (0.76 + 0.03 * Math.sin(e.espera * 1.3)) * (1 - 0.35 * e.recoge * (e.t < e.golpe ? 1 : 0)) + 0.16 * e.ruge
        property real carga: e.tramo(e.golpe + 0.09, e.golpe + 0.40)
        property real negativo: e.impacto ? 1 : 0
        property real avance: -1.35 + 3.10 * Math.pow(e.tramo(e.suelta, e.fin + 0.04), 1.35)
        property color tono: e.acento
        property color papel: e.papel
        property color tinta: e.tinta
        property var ruido: texRuido
        property var letras: texLetras
        fragmentShader: "getsuga.frag.qsb"
        transform: Translate { x: Math.sin(e.t * 91) * 9 * e.u * e.temblor; y: Math.cos(e.t * 77) * 7 * e.u * e.temblor }
        // el temblor no debe dejar rendijas en los bordes
        scale: 1 + 0.02 * Math.min(1, e.temblor * 4)
    }

    // ---- Ichigo ---- el dibujo mide 820x520; la cintura, de la que cuelga el abrigo, está en (400, 223)
    readonly property real k: 1.4 * u
    component Capa: Image {
        anchors.fill: parent
        sourceSize: Qt.size(Math.round(820 * e.k * 1.3), Math.round(520 * e.k * 1.3))
        smooth: true; mipmap: true
    }
    component Tela: ShaderEffect {          // el abrigo ondea desde la cintura hacia los jirones
        property real retraso: 0
        property real golpeDeAire: 0
        property var src
        anchors.fill: parent
        property real time: e.reloj - retraso
        property real fuerza: 0.012 + 0.012 * e.ruge + 0.030 * golpeDeAire
        property real ratio: 820 / 520
        property real desde: 0.10
        property real hasta: 0.72
        property point pivote: Qt.point(400 / 820, 223 / 520)
        property color tinte: "transparent"
        fragmentShader: "../../liberacion/viento.frag.qsb"
    }
    component Espadachin: Item {
        id: fig
        property real encendido: 0           // contorno rojo cuando la luna ya no lo recorta
        property bool conAura: true
        readonly property real latigazo: e.t >= e.golpe ? Math.exp(-(e.t - e.golpe) * 2.4) : 0
        width: 820 * e.k; height: 520 * e.k
        layer.enabled: opacity < 1           // se funde entero, no capa a capa
        Image { id: halo; source: e.piezas + "/figura-halo.png"; visible: false; smooth: true }
        ShaderEffect {
            anchors.fill: parent
            visible: fig.conAura && e.aura !== "no" && !e.impacto
            property real time: e.aura === "viva" ? e.reloj : 3
            property real power: 0.35 * e.suave(e.tramo(e.invoca, e.golpe)) + 0.65 * e.ruge
            property real ratio: width / height
            property real suelo: 0.93
            property color tono: e.acento
            property color nucleo: e.papel
            property var src: halo
            fragmentShader: "../../liberacion/halo.frag.qsb"
        }
        Capa { id: forro; source: e.piezas + "/figura-forro.svg"; visible: false }
        Capa { id: colaAro; source: e.piezas + "/figura-cola-aro.svg"; visible: false }
        Capa { id: cola; source: e.piezas + "/figura-cola.svg"; visible: false }
        Tela { src: forro; retraso: 0.16; golpeDeAire: fig.latigazo }
        Tela { src: colaAro; golpeDeAire: fig.latigazo; opacity: fig.encendido }
        Capa { source: e.piezas + "/figura-cuerpo-aro.svg"; opacity: fig.encendido }
        Tela { src: cola; golpeDeAire: fig.latigazo }
        Capa { source: e.piezas + "/figura-cuerpo.svg" }
        Capa { source: e.piezas + "/figura-hoja.svg" }
    }
    readonly property real ido: tramo(paso_, paso_ + 0.09)
    Item {
        anchors.fill: parent
        x: Math.sin(e.t * 91) * 6 * e.u * e.temblor
        Espadachin {
            x: e.width / 2 - 400 * e.k - Math.pow(e.ido, 2.2) * e.width * 0.9
            y: 88 * e.u + (1 - e.frena(e.tramo(e.figuraEn, e.figuraEn + 0.7))) * 38 * e.u
            encendido: e.eclipse
            opacity: e.suave(e.tramo(e.figuraEn, e.figuraEn + 0.45))
            visible: opacity > 0 && e.ido < 1
            transform: Scale { origin.x: 400 * e.k; xScale: 1 + 1.8 * e.ido }
        }
        Espadachin {      // la imagen que queda un instante donde ya no está
            x: e.width / 2 - 400 * e.k - 26 * e.u * e.tramo(e.paso_, e.paso_ + 0.35); y: 88 * e.u
            encendido: 1; conAura: false
            opacity: 0.42 * (1 - e.frena(e.tramo(e.paso_ + 0.02, e.paso_ + 0.36)))
            visible: e.t >= e.paso_ + 0.02 && e.t < e.paso_ + 0.36
        }
    }
    Rectangle {           // el rastro del paso
        visible: e.t >= e.paso_ && e.t < e.paso_ + 0.28
        x: 0; y: e.height * 0.47; width: e.width / 2
        height: Math.max(1, 5 * e.u * (1 - e.tramo(e.paso_ + 0.05, e.paso_ + 0.28)))
        gradient: Gradient {
            orientation: Gradient.Horizontal
            GradientStop { position: 0; color: e.acento }
            GradientStop { position: 1; color: "transparent" }
        }
    }

    // ---- la cadena ----
    readonly property int eslabones: 40
    readonly property real cx0: -0.04 * width
    readonly property real cy0: -0.08 * height
    readonly property real cx1: 1.04 * width
    readonly property real cy1: 0.86 * height
    readonly property real paso: Math.hypot(cx1 - cx0, cy1 - cy0) / (eslabones - 1)
    readonly property real inclina: Math.atan2(cy1 - cy0, cx1 - cx0)
    readonly property int partida: 20                                    // el eslabón que se corta: sobre el pecho
    readonly property real comba: 230 * u * (1 - frena(tramo(sella, sella + 0.42)))
        + 9 * u * Math.sin(reloj * 2.1) * tramo(sella + 0.42, golpe - 0.2) * (1 - recoge)
        + 26 * u * Math.exp(-Math.max(0, t - sella - 0.36) * 7) * Math.sin(Math.max(0, t - sella - 0.36) * 46)

    Repeater {
        model: e.eslabones
        Image {
            required property int index
            readonly property real k: index / (e.eslabones - 1)
            readonly property int lado: index < e.partida ? -1 : 1
            readonly property real lejos: Math.abs(index - e.partida)
            readonly property real r1: (index * 0.618034) % 1 - 0.5
            readonly property real r2: (index * 0.754877) % 1 - 0.5
            // entra desde las dos esquinas hacia el centro
            readonly property real llega: e.frena(e.tramo(e.sella, e.sella + 0.36))
            readonly property real fuera: (1 - llega) * e.width * 0.62 * lado
            // al partirse, el tirón corre desde el corte hacia los extremos
            readonly property real v: Math.max(0, e.roto - 0.09 - lejos * 0.007)
            readonly property real fuerza: 1 / (1 + lejos * 0.10)
            readonly property real sx: lado * (1 - Math.exp(-v * 5)) * (120 + 520 * fuerza) * e.u + r1 * 260 * v * e.u
            readonly property real sy: (-(1 - Math.exp(-v * 6)) * 210 * fuerza + r2 * 300 * v + 1750 * v * v) * e.u
            source: e.piezas + "/eslabon-" + index % 2 + ".png"
            width: e.paso * 1.52; height: width * 0.5
            mipmap: true; antialiasing: true
            x: e.cx0 + (e.cx1 - e.cx0) * k + fuera + sx - width / 2
            y: e.cy0 + (e.cy1 - e.cy0) * k + fuera * Math.tan(e.inclina) + sy + e.comba * Math.sin(Math.PI * k) - height / 2
            rotation: e.inclina * 180 / Math.PI + e.comba / e.u * 0.05 * Math.cos(Math.PI * k) + v * (r2 * 900 + lado * 120)
            visible: e.t >= e.sella && !e.impacto && y < e.height + height
            }
    }
    // en el impacto la cadena se ve como tinta sobre papel: una sola línea, ya cortada
    Item {
        visible: e.impacto
        x: e.cx0; y: e.cy0; rotation: e.inclina * 180 / Math.PI; transformOrigin: Item.TopLeft
        Rectangle { y: -3 * e.u; height: 6 * e.u; width: e.paso * (e.partida - 0.9); color: e.tinta }
        Rectangle { y: -3 * e.u; height: 6 * e.u; x: e.paso * (e.partida + 0.9); width: e.paso * (e.eslabones - e.partida); color: e.tinta }
    }
    // el tajo, perpendicular a la cadena: existe solo en el impacto
    Rectangle {
        visible: e.impacto
        width: e.height * 1.9; height: 13 * e.u * (1 - 0.6 * e.tramo(e.golpe, e.golpe + 0.09)); color: e.acento
        x: e.cx0 + (e.cx1 - e.cx0) * e.partida / (e.eslabones - 1) - width / 2
        y: e.cy0 + (e.cy1 - e.cy0) * e.partida / (e.eslabones - 1) - height / 2
        rotation: e.inclina * 180 / Math.PI - 78
        antialiasing: true
    }

    // al desbloquear: la pantalla de bloqueo, calcada, se hunde en la tinta
    Item {
        anchors.fill: parent
        visible: !e.entrada && e.t < 0.55
        opacity: 1 - e.suave(e.tramo(0.04, 0.55))
        Rectangle { anchors.fill: parent; color: e.relleno }
        Image { anchors.fill: parent; source: e.fondo; fillMode: e.estirar ? Image.Stretch : Image.PreserveAspectFit; mipmap: true }
        Rectangle { anchors.fill: parent; color: e.base; opacity: e.velo }
    }
}
