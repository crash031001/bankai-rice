import QtQuick
import Quickshell
// La luna negra: cuelga de una cadena, los minutos encienden su filo y debajo pende el tramo roto.
// En reposo no se mueve nada; solo gasta al cambiar el minuto, con el clic y en un destello suelto.
Item {
    id: r
    property var fecha: new Date()
    property var tema: ({ acento: "#e6474c", fondo: "#0e0e11", texto: "#f0ebe2" })
    property var iconos: []
    property string piezas: "gen"
    width: 340; height: 420

    readonly property color acento: tema.acento
    readonly property color fondo: tema.fondo
    readonly property color texto: tema.texto
    readonly property string dia: ["日", "月", "火", "水", "木", "金", "土"][fecha.getDay()] + "曜日"
    readonly property int px: 240                // de dónde cuelga
    readonly property int radio: 74
    readonly property int cy: 158                // centro del disco
    property alias zona: disco                   // parte que recibe clics
    signal pulsado()
    function alfa(c, a) { return Qt.rgba(c.r, c.g, c.b, a) }

    // ---- lo que llama la capa: un clic, y un destello de vez en cuando ----
    function mecer() { vaiven.restart(); cola.restart(); tajo.restart() }
    function respirar() { if (!destello.running && !tajo.running) destello.restart() }

    property real angulo: 0
    property real arrastre: 0                    // la cadena rota va detrás del disco
    component Paso: NumberAnimation { target: r; easing.type: Easing.InOutSine }
    SequentialAnimation {
        id: vaiven
        Paso { property: "angulo"; to: 3.4; duration: 170; easing.type: Easing.OutQuart }
        Paso { property: "angulo"; to: -2.2; duration: 480 }
        Paso { property: "angulo"; to: 1.1; duration: 460 }
        Paso { property: "angulo"; to: 0; duration: 520 }
    }
    SequentialAnimation {
        id: cola
        PauseAnimation { duration: 70 }
        Paso { property: "arrastre"; to: -13; duration: 260; easing.type: Easing.OutQuart }
        Paso { property: "arrastre"; to: 11; duration: 540 }
        Paso { property: "arrastre"; to: -6; duration: 520 }
        Paso { property: "arrastre"; to: 2.5; duration: 500 }
        Paso { property: "arrastre"; to: 0; duration: 520 }
    }

    FontLoader { id: fm; source: "../../reloj/mincho.ttf" }

    component Eslabon: Image {
        property int n: 0
        source: r.piezas + "/eslabon-" + n % 2 + ".png"
        width: 25; height: 12.5; rotation: 90; mipmap: true; antialiasing: true
    }

    Item {
        id: colgante
        anchors.fill: parent
        transform: Rotation { origin.x: r.px; origin.y: 0; angle: r.angulo }

        Repeater {      // del borde de la pantalla al disco
            model: 6
            Eslabon { required property int index; n: index; x: r.px - width / 2; y: -7 + index * 16.5 - height / 2 }
        }
        Item {          // el tramo cortado
            x: r.px; y: r.cy + r.radio - 3
            rotation: r.arrastre
            Repeater {
                model: 4
                Eslabon {
                    required property int index
                    n: index + 1
                    x: -width / 2 + (index === 3 ? 2.5 : 0); y: 5 + index * 16.5 - height / 2
                    rotation: index === 3 ? 74 : 90          // el último ya no sujeta nada
                }
            }
        }

        Canvas {        // disco, luna y filo: se pinta una vez por minuto
            id: luna
            x: r.px - r.radio - 12; y: r.cy - r.radio - 12
            width: 2 * r.radio + 24; height: width
            readonly property real avance: r.fecha.getMinutes() / 60
            property string clave: "" + r.fondo + r.texto + r.acento + avance
            onClaveChanged: requestPaint()
            onPaint: {
                const c = getContext("2d"); c.reset()
                const m = width / 2, R = r.radio, h = R * 0.88, hx = m - R * 0.16, hy = m - R * 0.10
                for (let i = 6; i > 0; i--) { c.fillStyle = "rgba(0,0,0,0.045)"; c.beginPath(); c.arc(m, m + 2, R + i, 0, 7); c.fill() }
                c.fillStyle = "#030304"; c.beginPath(); c.arc(m, m, R, 0, 7); c.fill()              // la luna, negra
                c.fillStyle = r.fondo; c.beginPath(); c.arc(hx, hy, h, 0, 7); c.fill()             // su hueco: aquí va la hora
                c.strokeStyle = r.alfa(r.texto, 0.20); c.lineWidth = 1
                c.beginPath(); c.arc(m, m, R - 0.5, 0, 7); c.stroke()
                // el filo: de la punta de arriba a la de abajo, tanto como minutos lleve la hora
                const a0 = luna.desde, a1 = luna.hasta
                c.lineCap = "round"
                c.strokeStyle = r.alfa(r.texto, 0.34); c.lineWidth = 1.2
                c.beginPath(); c.arc(m, m, R - 1, a0, a1); c.stroke()
                if (avance > 0) {
                    const f = a0 + (a1 - a0) * avance
                    c.strokeStyle = r.alfa(r.acento, 0.22); c.lineWidth = 6
                    c.beginPath(); c.arc(m, m, R - 1, a0, f); c.stroke()
                    c.strokeStyle = r.acento; c.lineWidth = 2.2
                    c.beginPath(); c.arc(m, m, R - 1, a0, f); c.stroke()
                }
            }
            readonly property real desde: -1.35
            readonly property real hasta: 2.45
        }

        component Letra: Text { color: r.texto; font.family: fm.name }
        Item {          // centrado en el hueco de la luna, no en el disco
            x: r.px - r.radio * 0.16; y: r.cy - r.radio * 0.10
            Letra {
                x: -width / 2; y: -height / 2 - 3
                text: Qt.formatTime(r.fecha, "HH:mm"); font.pixelSize: 37; font.letterSpacing: -0.5
            }
            Letra { x: -width / 2; y: 17; text: r.dia; opacity: 0.78; font { pixelSize: 13; letterSpacing: 3 } }
            Row {
                x: -width / 2; y: -45; spacing: 8
                Repeater {
                    model: r.iconos
                    Loader {
                        required property string modelData
                        source: "../../reloj/Adorno.qml"; scale: 0.8
                        onLoaded: { item.valor = modelData; item.tono = Qt.binding(() => r.alfa(r.texto, 0.55)) }
                    }
                }
            }
        }

        Item {          // destello que recorre el filo una vez
            id: brillo
            property real f: 0
            readonly property real a: luna.desde + (luna.hasta - luna.desde) * f
            x: r.px + Math.cos(a) * (r.radio - 1); y: r.cy + Math.sin(a) * (r.radio - 1)
            rotation: a * 180 / Math.PI + 90
            opacity: destello.running ? Math.min(1, 6 * f, 4 * (1 - f)) : 0
            visible: opacity > 0
            Rectangle {
                x: -15; y: -1.2; width: 30; height: 2.4; radius: 1.2
                gradient: Gradient {
                    orientation: Gradient.Horizontal
                    GradientStop { position: 0; color: "transparent" }
                    GradientStop { position: 0.7; color: r.texto }
                    GradientStop { position: 1; color: "transparent" }
                }
            }
            NumberAnimation on f { id: destello; running: false; from: 0; to: 1; duration: 1100; easing.type: Easing.InOutCubic }
        }

        Item {
            id: disco
            x: r.px - r.radio; y: r.cy - r.radio; width: 2 * r.radio; height: width
            MouseArea {
                anchors.fill: parent
                cursorShape: Qt.PointingHandCursor
                onClicked: {
                    r.pulsado()
                    Quickshell.execDetached(["noctalia", "msg", "panel-toggle", "control-center", "calendar"])
                }
            }
        }
    }

    // el Getsuga del clic: el filo de la luna se desprende y se pierde hacia la izquierda
    Canvas {
        id: onda
        property real f: 0
        width: 90; height: 170
        x: r.px - r.radio - 26 - 150 * f; y: r.cy - 85 - 26 * f
        rotation: 10; scale: 0.72 + 0.42 * f
        opacity: tajo.running ? Math.min(1, 14 * f) * Math.pow(1 - f, 1.3) : 0
        visible: opacity > 0
        property string clave: "" + r.acento + r.texto
        onClaveChanged: requestPaint()
        onPaint: {
            const c = getContext("2d"); c.reset()
            const media = (ancho) => { c.beginPath(); c.moveTo(74, 4); c.bezierCurveTo(-4, 44, -4, 126, 74, 166); c.bezierCurveTo(ancho, 122, ancho, 48, 74, 4); c.closePath() }
            media(38); c.fillStyle = "#050506"; c.fill()
            c.lineJoin = "round"
            c.strokeStyle = r.alfa(r.acento, 0.28); c.lineWidth = 6; c.stroke()
            c.strokeStyle = r.acento; c.lineWidth = 1.8; c.stroke()
        }
        NumberAnimation on f { id: tajo; running: false; from: 0; to: 1; duration: 760; easing.type: Easing.OutQuart }
    }
}
