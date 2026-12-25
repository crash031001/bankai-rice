import QtQuick

// Parte en dos una FOTO FIJA de la escena por una línea inclinada y aparta las mitades.
// La foto se toma una sola vez: al abrirse solo se mueven dos texturas.
Item {
    id: m
    property Item fuente
    property real t: 0
    property real instante: 1        // cuándo se parte
    property real y0: height * 0.74
    property real y1: height * 0.26
    property real separa: 0          // px, perpendicular al corte
    property real desliza: 0         // px, a lo largo del corte
    property color filo: "#ffffff"
    readonly property bool partida: t >= instante
    readonly property real ang: Math.atan2(y1 - y0, width)
    readonly property real largo: Math.hypot(width, y1 - y0)

    component Mitad: Item {
        id: mitad
        property int lado: -1
        readonly property real d: m.height * 1.7
        readonly property real c: Math.cos(m.ang)
        readonly property real s: Math.sin(m.ang)
        readonly property real margen: m.height * 0.7
        readonly property real tx: -c * margen + (lado < 0 ? s * d : 0)
        readonly property real ty: m.y0 - s * margen - (lado < 0 ? c * d : 0)
        visible: m.partida
        x: tx - s * lado * m.separa - c * lado * m.desliza
        y: ty + c * lado * m.separa - s * lado * m.desliza
        width: m.largo + 2 * margen; height: d
        rotation: m.ang * 180 / Math.PI
        transformOrigin: Item.TopLeft
        clip: true
        ShaderEffectSource {
            id: foto
            width: m.width; height: m.height
            sourceItem: m.fuente
            live: m.t > m.instante - 0.12 && m.t < m.instante + 0.03
            hideSource: m.partida
            onVisibleChanged: if (visible) scheduleUpdate()
            x: -(mitad.tx * mitad.c + mitad.ty * mitad.s)
            y: mitad.tx * mitad.s - mitad.ty * mitad.c
            rotation: -mitad.rotation
            transformOrigin: Item.TopLeft
        }
        Rectangle { y: mitad.lado < 0 ? mitad.height - height : 0; width: parent.width; height: 2.5 * m.height / 1000; color: m.filo }
    }
    Mitad { lado: -1 }
    Mitad { lado: 1 }
}
