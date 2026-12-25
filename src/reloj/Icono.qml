import QtQuick
// Iconos dibujados (solo adorno): "cafe", "musica", "codigo"
Canvas {
    id: c
    property string tipo: "cafe"
    property color tono: "black"
    property real grosor: 2
    width: 24; height: 24
    onTonoChanged: requestPaint()
    onPaint: {
        const x = getContext("2d"); x.reset(); x.scale(width / 24, height / 24)
        x.strokeStyle = tono; x.lineWidth = grosor; x.lineCap = "round"; x.lineJoin = "round"
        const linea = p => { x.beginPath(); x.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) x.lineTo(p[i], p[i+1]); x.stroke() }
        if (tipo === "cafe") {
            x.beginPath(); x.moveTo(4, 10); x.lineTo(17, 10); x.lineTo(17, 15); x.quadraticCurveTo(17, 20, 12, 20); x.lineTo(9, 20); x.quadraticCurveTo(4, 20, 4, 15); x.closePath(); x.stroke()
            x.beginPath(); x.moveTo(17, 11.5); x.quadraticCurveTo(22, 11.5, 20.5, 14.5); x.quadraticCurveTo(19.5, 16.5, 16.5, 16); x.stroke()
            for (const k of [8, 12.5]) { x.beginPath(); x.moveTo(k, 7); x.quadraticCurveTo(k - 2, 5, k, 3); x.stroke() }
        } else if (tipo === "musica") {
            x.beginPath(); x.moveTo(4, 15); x.lineTo(4, 12); x.bezierCurveTo(4, 1.5, 20, 1.5, 20, 12); x.lineTo(20, 15); x.stroke()
            linea([4, 14, 7.5, 14, 7.5, 20, 4, 20, 4, 14]); linea([20, 14, 16.5, 14, 16.5, 20, 20, 20, 20, 14])
        } else {
            linea([8, 7, 3, 12, 8, 17]); linea([16, 7, 21, 12, 16, 17]); linea([13.5, 5, 10.5, 19])
        }
    }
}
