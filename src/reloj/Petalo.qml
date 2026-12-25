// Un pétalo de sakura que cae una vez y desaparece
import QtQuick

Canvas {
    id: p
    property color tono
    property real desdeX: 265
    property real desdeY: 300
    property real deriva: -90
    property real giro: 200
    property int dura: 4500
    signal caido()
    width: 14; height: 16
    property real f: 0
    x: desdeX + deriva * f + Math.sin(f * 9) * 14
    y: desdeY + 250 * f
    rotation: giro * f
    transform: Scale { origin.x: 7; xScale: 0.35 + 0.65 * Math.abs(Math.cos(p.f * 11)) }   // revoloteo
    opacity: f < 0.1 ? f * 10 : Math.min(1, (1 - f) * 2.5)
    onPaint: {
        const c = getContext("2d"); c.reset()
        c.fillStyle = tono
        c.beginPath(); c.moveTo(7, 16)
        c.bezierCurveTo(2, 12, 2, 4, 6, 1); c.lineTo(7, 3); c.lineTo(8, 1)
        c.bezierCurveTo(12, 4, 12, 12, 7, 16); c.fill()
    }
    NumberAnimation on f { from: 0; to: 1; duration: p.dura; onFinished: p.caido() }
}
