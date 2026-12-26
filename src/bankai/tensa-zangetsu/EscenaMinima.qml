import QtQuick

// 天鎖斬月, versión mínima: la luna cuelga de la cadena; un corte la suelta, se vuelve negra
// y crece hasta que el escritorio aparece por su hueco.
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
    property string piezas: "gen"

    // ---- partitura (segundos) ---- el reposo es en 1.00
    readonly property real golpe: 1.14       // el corte en la cadena
    readonly property real suelta: 1.40      // la luna, ya negra, empieza a crecer
    readonly property real fin: 2.10

    function tramo(a, b) { return Math.max(0, Math.min(1, (t - a) / (b - a))) }
    function frena(x) { return 1 - Math.pow(1 - x, 4) }
    function suave(x) { return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2 }

    readonly property real u: height / 1000
    readonly property real alto: Math.min(98, 400 / Math.max(1, nombre.length)) * u
    // la luna y el nombre forman un solo bloque centrado
    readonly property real lx: width / 2 + 62 * u
    readonly property real ly: height * 0.52
    readonly property real r0: 210 * u
    readonly property real cae: Math.pow(tramo(golpe + 0.03, suelta + 0.06), 2) * 34 * u       // pierde el apoyo
    readonly property real vuela: tramo(suelta, fin + 0.04)
    // péndulo muy leve en reposo: la luna cuelga, no está pegada
    readonly property real mece: Math.sin((t + espera) * 1.7) * 0.010 * tramo(0.5, 1.0) * (1 - tramo(golpe, golpe + 0.1))

    FontLoader { id: pincel; source: "../../liberacion/YujiSyuku-Regular.ttf" }

    Item {
        id: rotulo
        anchors.fill: parent
        Repeater {
            model: e.nombre.length
            Text {
                required property int index
                readonly property real v: e.frena(e.tramo(0.34 + index * 0.09, 0.72 + index * 0.09))
                x: e.lx - 372 * e.u - width / 2; y: e.ly + (index - e.nombre.length / 2) * e.alto + (1 - v) * -22 * e.u
                height: e.alto; verticalAlignment: Text.AlignVCenter
                text: e.nombre.charAt(index); color: "#ffffff"; opacity: v
                font { family: pincel.name; pixelSize: e.alto * 0.86 }
            }
        }
    }
    ShaderEffectSource { id: texLetras; sourceItem: rotulo; hideSource: true; visible: false; live: e.t < e.golpe }

    ShaderEffect {
        anchors.fill: parent
        property real ratio: width / height
        property real radio: e.r0 / e.height * Math.pow(14, Math.pow(e.vuela, 1.7))
        property real traza: e.suave(e.tramo(0.14, 0.82))
        property real carga: e.frena(e.tramo(e.golpe + 0.02, e.golpe + 0.24))
        property real abre: e.suave(e.tramo(e.suelta, e.suelta + 0.16))
        property real giro: -0.55 * e.suave(e.vuela) - e.mece * 2
        property point centro: Qt.point((e.lx - e.width / 2) / e.height + Math.sin(e.mece) * 0.5, (e.ly + e.cae) / e.height - 0.5)
        property color tono: e.acento
        property color papel: e.papel
        property color tinta: e.tinta
        property var letras: texLetras
        fragmentShader: "luna.frag.qsb"
    }

    // ---- la cadena: del borde de la pantalla a la luna ----
    readonly property int eslabones: 9
    readonly property int partida: 5                 // hasta aquí se queda arriba; el resto cae con la luna
    readonly property real paso: (ly - r0) / (eslabones - 0.5)
    Item {
        width: parent.width; height: parent.height
        opacity: 1 - e.tramo(e.suelta - 0.04, e.suelta + 0.12)
        visible: opacity > 0
        transform: Rotation { origin.x: e.lx; origin.y: 0; angle: -e.mece * 57.3 }
        Repeater {
            model: e.eslabones
            Image {
                required property int index
                readonly property bool abajo: index >= e.partida
                readonly property real v: Math.max(0, e.t - e.golpe - 0.02)
                readonly property real llega: e.frena(e.tramo(0.02, 0.46))
                source: e.piezas + "/eslabon-" + index % 2 + ".png"
                width: e.paso * 1.52; height: width * 0.5
                mipmap: true; antialiasing: true
                x: e.lx - width / 2 + (abajo ? (index - 6.5) * 60 * v * e.u : 0)
                y: e.paso * (index + 0.1) - height / 2 - (1 - llega) * e.ly
                   + (abajo ? e.cae * 1.3 + 420 * v * v * e.u : -14 * e.u * Math.exp(-v * 9) * Math.sin(v * 34))
                rotation: 90 + (abajo ? (index % 2 ? 1 : -1) * 95 * v : 0)
            }
        }
    }

    // el corte: un trazo fino, una vez
    Rectangle {
        readonly property real v: e.frena(e.tramo(e.golpe, e.golpe + 0.10))
        width: 460 * e.u * v; height: Math.max(1, 5 * e.u * (1 - e.tramo(e.golpe + 0.06, e.golpe + 0.24)))
        x: e.lx - 230 * e.u; y: e.paso * (e.partida - 0.4) - height / 2
        transformOrigin: Item.Center; rotation: -17
        color: e.papel; antialiasing: true
        visible: e.t >= e.golpe && e.t < e.golpe + 0.24
    }

    // al desbloquear: la pantalla de bloqueo, calcada, se hunde en la tinta
    Item {
        anchors.fill: parent
        visible: !e.entrada && e.t < 0.34
        opacity: 1 - e.suave(e.tramo(0.02, 0.34))
        Rectangle { anchors.fill: parent; color: e.relleno }
        Image { anchors.fill: parent; source: e.fondo; fillMode: e.estirar ? Image.Stretch : Image.PreserveAspectFit; mipmap: true }
        Rectangle { anchors.fill: parent; color: e.base; opacity: e.velo }
    }
}
