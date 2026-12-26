import QtQuick
// El número del espacio de trabajo, partido de un tajo. Dura lo mismo que el kanji de siempre.
Item {
    id: r
    property string letra: ""
    property string fuente
    property var tema: ({ acento: "#e6474c", fondo: "#0e0e11", texto: "#f0ebe2" })
    signal fin()
    function ir() { anim.restart() }

    property real ms: 0
    readonly property real entra: Math.min(1, ms / 45)
    readonly property real cruza: 1 - Math.pow(1 - Math.max(0, Math.min(1, (ms - 55) / 60)), 3)
    readonly property real parte: 1 - Math.pow(1 - Math.max(0, Math.min(1, (ms - 95) / 205)), 3)
    readonly property real sale: Math.max(0, Math.min(1, (ms - 150) / 150))
    NumberAnimation on ms { id: anim; running: false; from: 0; to: 300; duration: 300; onFinished: r.fin() }

    Item {
        anchors.centerIn: parent
        width: parent.width; height: width
        rotation: -24
        opacity: 0.62 * r.entra * (1 - r.sale * r.sale)
        Repeater {
            model: [-1, 1]              // media letra a cada lado del corte
            Item {
                required property int modelData
                y: modelData < 0 ? 0 : parent.height / 2
                x: modelData * 20 * r.parte
                transform: Translate { y: modelData * 5 * r.parte }
                width: parent.width; height: parent.height / 2
                clip: true
                Text {
                    width: r.width; height: r.width
                    y: parent.modelData < 0 ? 0 : -height / 2
                    horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter
                    rotation: 24
                    text: r.letra; color: r.tema.fondo
                    style: Text.Outline; styleColor: r.tema.texto      // negro con filo claro: se ve sobre cualquier fondo
                    font { family: r.fuente; pixelSize: 280 }
                }
            }
        }
    }
    Rectangle {
        anchors.centerIn: parent
        rotation: -24; antialiasing: true
        width: 390 * r.cruza; height: Math.max(1, 4 * (1 - r.parte))
        color: r.tema.acento
        opacity: r.ms > 55 ? 1 - r.sale : 0
    }
}
