import QtQuick
// Iconos dibujados a línea (solo adorno)
Canvas {
    id: c
    property string tipo: "cafe"
    property color tono: "black"
    property real grosor: 2
    readonly property var nombres: ["cafe", "musica", "codigo", "juego", "libro", "corazon", "luna", "sol", "flor", "gato", "espada", "estrella", "cadena", "hoja", "llama"]
    width: 24; height: 24
    onTonoChanged: requestPaint()
    onTipoChanged: requestPaint()
    onPaint: {
        const x = getContext("2d"); x.reset(); x.scale(width / 24, height / 24)
        x.strokeStyle = tono; x.lineWidth = grosor; x.lineCap = "round"; x.lineJoin = "round"
        const linea = p => { x.beginPath(); x.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) x.lineTo(p[i], p[i+1]); x.stroke() }
        const aro = (cx, cy, r) => { x.beginPath(); x.arc(cx, cy, r, 0, 2 * Math.PI); x.stroke() }
        const curva = (ini, t) => { x.beginPath(); x.moveTo(ini[0], ini[1]); for (const k of t) x.bezierCurveTo(k[0], k[1], k[2], k[3], k[4], k[5]); x.stroke() }
        if (tipo === "cafe") {
            x.beginPath(); x.moveTo(4, 10); x.lineTo(17, 10); x.lineTo(17, 15); x.quadraticCurveTo(17, 20, 12, 20); x.lineTo(9, 20); x.quadraticCurveTo(4, 20, 4, 15); x.closePath(); x.stroke()
            x.beginPath(); x.moveTo(17, 11.5); x.quadraticCurveTo(22, 11.5, 20.5, 14.5); x.quadraticCurveTo(19.5, 16.5, 16.5, 16); x.stroke()
            for (const k of [8, 12.5]) { x.beginPath(); x.moveTo(k, 7); x.quadraticCurveTo(k - 2, 5, k, 3); x.stroke() }
        } else if (tipo === "musica") {
            x.beginPath(); x.moveTo(4, 15); x.lineTo(4, 12); x.bezierCurveTo(4, 1.5, 20, 1.5, 20, 12); x.lineTo(20, 15); x.stroke()
            linea([4, 14, 7.5, 14, 7.5, 20, 4, 20, 4, 14]); linea([20, 14, 16.5, 14, 16.5, 20, 20, 20, 20, 14])
        } else if (tipo === "codigo") {
            linea([8, 7, 3, 12, 8, 17]); linea([16, 7, 21, 12, 16, 17]); linea([13.5, 5, 10.5, 19])
        } else if (tipo === "juego") {
            curva([8, 7], [[11, 8, 13, 8, 16, 7], [21, 7, 23, 19, 19, 19], [17, 19, 16, 15, 14, 15], [13, 15, 11, 15, 10, 15], [8, 15, 7, 19, 5, 19], [1, 19, 3, 7, 8, 7]])
            linea([7, 10, 7, 14]); linea([5, 12, 9, 12]); aro(16, 11, 0.4); aro(18, 13, 0.4)
        } else if (tipo === "libro") {
            curva([12, 6], [[9, 3.5, 5, 3.5, 3, 5]]); linea([3, 5, 3, 19]); curva([3, 19], [[5, 17.5, 9, 17.5, 12, 20], [15, 17.5, 19, 17.5, 21, 19]])
            linea([21, 19, 21, 5]); curva([21, 5], [[19, 3.5, 15, 3.5, 12, 6]]); linea([12, 6, 12, 20])
        } else if (tipo === "corazon") {
            curva([12, 20], [[4, 14, 3, 11, 3, 8.5], [3, 3, 10, 3, 12, 8], [14, 3, 21, 3, 21, 8.5], [21, 11, 20, 14, 12, 20]])
        } else if (tipo === "luna") {
            curva([15, 3], [[2, 3, 0, 21, 13, 21], [17, 21, 20, 19, 21, 15], [11, 18, 7, 8, 15, 3]])
        } else if (tipo === "sol") {
            aro(12, 12, 4.5)
            for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4; linea([12 + 7.5 * Math.cos(a), 12 + 7.5 * Math.sin(a), 12 + 10 * Math.cos(a), 12 + 10 * Math.sin(a)]) }
        } else if (tipo === "flor") {
            for (let i = 0; i < 5; i++) {
                x.save(); x.translate(12, 12); x.rotate(i * 2 * Math.PI / 5)
                x.beginPath(); x.moveTo(0, -2); x.bezierCurveTo(-6, -5, -5, -11, -1.5, -10); x.lineTo(0, -8.5); x.lineTo(1.5, -10); x.bezierCurveTo(5, -11, 6, -5, 0, -2); x.stroke(); x.restore()
            }
        } else if (tipo === "gato") {
            linea([5, 11, 5, 3, 10, 7]); linea([19, 11, 19, 3, 14, 7]); curva([10, 7], [[11, 6.6, 13, 6.6, 14, 7]])
            curva([5, 11], [[2, 24, 22, 24, 19, 11]]); aro(9, 13, 0.4); aro(15, 13, 0.4); linea([11, 16.5, 12, 17.5, 13, 16.5])
        } else if (tipo === "espada") {
            curva([20, 4], [[15, 6, 11, 10, 8, 14]]); curva([20, 4], [[18, 9, 14, 13, 10, 16]]); linea([5.5, 12.5, 12, 18.5]); linea([8, 16, 3.5, 20.5])
        } else if (tipo === "cadena") {        // de frente, de canto, de frente
            x.translate(12, 12); x.rotate(-Math.PI / 4)
            for (const k of [-11.5, 2.5]) {
                x.beginPath(); x.moveTo(k + 3, -3); x.lineTo(k + 6, -3); x.arc(k + 6, 0, 3, -Math.PI / 2, Math.PI / 2)
                x.lineTo(k + 3, 3); x.arc(k + 3, 0, 3, Math.PI / 2, 1.5 * Math.PI); x.stroke()
            }
            linea([-4.5, 0, 4.5, 0])
        } else if (tipo === "hoja") {          // fina y larga, con su eslabón en el pomo
            curva([22, 2], [[18.5, 7.5, 14, 12, 9, 15.8]]); linea([22, 2, 8.4, 15.2])
            linea([6.8, 13.4, 10.8, 17.4]); linea([8.7, 15.5, 5.6, 18.6]); aro(4.2, 20, 1.7)
        } else if (tipo === "llama") {
            curva([12, 21.5], [[4, 21.5, 3.5, 14, 7.5, 10], [8, 12, 9, 13, 10, 13], [9, 8, 11, 4.5, 14, 2.5], [13.5, 7, 19.5, 10, 19.5, 15.5], [19.5, 19.5, 16, 21.5, 12, 21.5]])
            curva([12, 21.5], [[9, 19.5, 10.5, 17, 12.8, 15.2], [13, 17.5, 15, 19, 12, 21.5]])
        } else if (tipo === "estrella") {
            const p = []; for (let i = 0; i <= 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, rad = i % 2 ? 4 : 9.5; p.push(12 + rad * Math.cos(a), 12.5 + rad * Math.sin(a)) }
            linea(p)
        }
    }
}
