import QtQuick
import QtQuick.Effects

// Un adorno de la tira: icono incluido, kanji/letra, o una imagen propia (SVG o PNG)
Item {
    id: a
    property string valor: "cafe"
    property color tono: "white"
    readonly property bool imagen: valor.startsWith("/") || valor.startsWith("file:")
    readonly property bool dibujo: !imagen && linea.nombres.indexOf(valor) >= 0
    width: 17; height: 17

    Icono { id: linea; visible: a.dibujo; tipo: a.valor; tono: a.tono; grosor: 1.4; width: 17; height: 17 }
    Text {
        visible: !a.dibujo && !a.imagen
        anchors.centerIn: parent
        text: visible ? Array.from(a.valor)[0] ?? "" : ""
        color: a.tono
        font { family: "Shippori Mincho"; pixelSize: 16 }
    }
    Image {   // la imagen se tiñe con el mismo color que los demás
        visible: a.imagen
        anchors.fill: parent
        source: !a.imagen ? "" : a.valor.startsWith("file:") ? a.valor : "file://" + a.valor
        sourceSize: Qt.size(64, 64)
        fillMode: Image.PreserveAspectFit
        mipmap: true
        layer.enabled: a.imagen
        layer.effect: MultiEffect { colorization: 1; colorizationColor: a.tono; brightness: 1 }
        opacity: a.tono.a
    }
}
