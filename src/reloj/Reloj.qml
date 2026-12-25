import QtQuick
import Quickshell
// Tanzaku: tira de papel colgada de un cordón desde el borde de la pantalla
Item {
    id: r
    property var fecha: new Date()
    property var tema
    property var iconos: ["cafe", "musica", "codigo"]
    width: 340; height: 364

    readonly property color acento: tema.acento
    readonly property color fondo: tema.fondo
    readonly property color texto: tema.texto
    readonly property string diaJp: ["日", "月", "火", "水", "木", "金", "土"][fecha.getDay()] + "曜日"
    readonly property int caida: 44   // cordón extra hasta el borde superior
    property alias zona: tira          // parte que recibe clics
    signal pulsado()
    property real angulo: 0
    transform: Rotation { origin.x: 265; origin.y: 0; angle: r.angulo }   // péndulo desde el cordón

    function mecer() { vaiven.restart() }
    SequentialAnimation {
        id: vaiven
        NumberAnimation { target: r; property: "angulo"; to: 4.5; duration: 260; easing.type: Easing.OutSine }
        NumberAnimation { target: r; property: "angulo"; to: -3.2; duration: 460; easing.type: Easing.InOutSine }
        NumberAnimation { target: r; property: "angulo"; to: 2; duration: 440; easing.type: Easing.InOutSine }
        NumberAnimation { target: r; property: "angulo"; to: -1; duration: 420; easing.type: Easing.InOutSine }
        NumberAnimation { target: r; property: "angulo"; to: 0; duration: 380; easing.type: Easing.InOutSine }
    }
    function alfa(c, a) { return Qt.rgba(c.r, c.g, c.b, a) }

    FontLoader { id: fm; source: "mincho.ttf" }

    Canvas {
        x: 206; width: 118; height: 364
        property string clave: "" + r.fondo + r.texto + r.acento
        onClaveChanged: requestPaint()
        onPaint: {
            const c = getContext("2d"); c.reset()
            // cordón con contorno oscuro y alma del color de acento: se ve sobre fondos claros y oscuros
            for (const [color, grosor] of [[r.alfa(r.fondo, 0.9), 4], [r.acento, 2]]) {
                c.strokeStyle = color; c.lineWidth = grosor
                c.beginPath(); c.moveTo(59, 0); c.lineTo(59, r.caida + 34); c.stroke()
            }
            c.translate(0, r.caida)
            for (let i = 5; i > 0; i--) { c.fillStyle = "rgba(0,0,0,0.05)"; c.fillRect(14 - i, 34 - i, 90 + 2 * i, 274 + 2 * i) }
            c.fillStyle = r.alfa(r.fondo, 0.86); c.fillRect(14, 28, 90, 274)
            c.strokeStyle = r.alfa(r.texto, 0.22); c.strokeRect(19.5, 33.5, 79, 263)
            c.fillStyle = r.acento; c.beginPath(); c.arc(59, 36, 3.5, 0, 7); c.fill()
        }
    }

    // Clic en la tira: abre el calendario de Noctalia
    Item {
        id: tira
        x: 220; y: r.caida + 28; width: 90; height: 274
        MouseArea {
            anchors.fill: parent
            cursorShape: Qt.PointingHandCursor
            onClicked: {
                r.pulsado()
                Quickshell.execDetached(["noctalia", "msg", "panel-toggle", "control-center", "calendar"])
            }
        }
    }

    component Letra: Text { color: r.texto; font.family: fm.name }

    Column {
        x: 226; y: r.caida + 46; width: 78; spacing: -6
        Letra { anchors.horizontalCenter: parent.horizontalCenter; text: Qt.formatTime(r.fecha, "HH"); font.pixelSize: 40 }
        Letra { anchors.horizontalCenter: parent.horizontalCenter; text: Qt.formatTime(r.fecha, "mm"); font.pixelSize: 40 }
    }
    Column {
        x: 225; y: r.caida + 148; width: 80
        Repeater {
            model: r.diaJp.length
            Letra { required property int index; anchors.horizontalCenter: parent.horizontalCenter; text: r.diaJp.charAt(index); opacity: 0.75; font.pixelSize: 15 }
        }
    }
    // Sello 時 ("hora")
    Rectangle {
        x: 254; y: r.caida + 216; width: 22; height: 22; radius: 4; rotation: -3; color: r.acento
        Letra { anchors.centerIn: parent; text: "時"; color: r.fondo; font.pixelSize: 15 }
    }
    // adornos (sin clic): los elige el usuario en iconos.txt
    Row {
        x: 265 - width / 2; y: r.caida + 264
        spacing: r.iconos.length > 3 ? 4 : 10
        Repeater {
            model: r.iconos
            Adorno { required property string modelData; valor: modelData; tono: r.alfa(r.texto, 0.6) }
        }
    }
}
