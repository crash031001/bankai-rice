import QtQuick
import QtQuick.Shapes
import Quickshell
// La luna negra en eclipse: cuelga de una cadena, los minutos encienden su aro desde arriba y debajo pende el tramo roto.
// En reposo no se mueve nada (salvo el aura, si la eliges viva); solo gasta al cambiar el minuto, con el clic y en un destello suelto.
Item {
    id: r
    property var fecha: new Date()
    property var tema: ({ acento: "#e6474c", fondo: "#0e0e11", texto: "#f0ebe2" })
    property var iconos: []
    property string piezas: "gen"
    property string aura: "quieta"               // viva · quieta · no (aura_reloj en efectos.txt)
    property bool pausada: false                 // hay ventanas delante: no merece la pena moverla
    width: 340; height: 420

    readonly property color acento: tema.acento
    readonly property color fondo: tema.fondo
    readonly property color texto: tema.texto
    readonly property string dia: ["日", "月", "火", "水", "木", "金", "土"][fecha.getDay()] + "曜日"
    readonly property int px: 240                // de dónde cuelga
    readonly property int radio: 76
    readonly property int cy: 160                // centro del disco
    property alias zona: disco                   // parte que recibe clics
    signal pulsado()
    function alfa(c, a) { return Qt.rgba(c.r, c.g, c.b, a) }

    // ---- lo que llama la capa: un clic, y un destello de vez en cuando ----
    function mecer() { vaiven.restart(); cola.restart(); tajo.restart(); avivar.restart() }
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

        Repeater { model: 5; Disco { required property int index; radius: r.radio + 5 - index; y: r.cy - radius + 2; color: Qt.rgba(0, 0, 0, 0.06) } }
        ShaderEffect {  // el aura: quieta se pinta una vez; viva, unas 30 veces por segundo
            id: presion
            visible: r.aura !== "no"
            property real tiempo: 13.3
            property real fuerza: 1 + 0.55 * empuje
            property real empuje: 0
            property real derecha: (r.width - r.px) / r.radio
            property point medio: Qt.point(width / 2 / r.radio, height / 2 / r.radio)
            property color tono: r.acento
            property color papel: r.texto
            property var ruido: ShaderEffectSource { sourceItem: Image { source: r.piezas + "/ruido.png" } wrapMode: ShaderEffectSource.Repeat; textureSize: Qt.size(512, 512) }
            width: 264; height: 2 * r.cy; x: r.px - width / 2; y: 0
            fragmentShader: "aura.frag.qsb"
            Timer {
                interval: 33; repeat: true
                running: presion.visible && (r.aura === "viva" && !r.pausada || vaiven.running)
                onTriggered: presion.tiempo += 0.033 * (1 + 1.5 * presion.empuje)
            }
            SequentialAnimation {       // el clic la aviva un momento, en los dos modos
                id: avivar
                NumberAnimation { target: presion; property: "empuje"; to: 1; duration: 160; easing.type: Easing.OutQuart }
                NumberAnimation { target: presion; property: "empuje"; to: 0; duration: 1400; easing.type: Easing.InOutSine }
            }
        }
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

        // disco y aro: figuras de verdad, no una imagen, para que el borde salga limpio a cualquier escala
        component Disco: Rectangle {
            x: r.px - radius; y: r.cy - radius; width: 2 * radius; height: width; antialiasing: true
        }
        Disco { radius: r.radio; color: "#030304" }
        Disco { radius: r.radio - 7; color: r.fondo }
        component Aro: ShapePath {
            id: aro
            property real vuelta: 360
            fillColor: "transparent"; capStyle: ShapePath.RoundCap
            PathAngleArc { centerX: r.px; centerY: r.cy; radiusX: r.radio - 3.5; radiusY: radiusX; startAngle: -90; sweepAngle: aro.vuelta }
        }
        Shape {
            id: luna
            readonly property real avance: r.fecha.getMinutes() / 60
            anchors.fill: parent
            preferredRendererType: Shape.CurveRenderer
            Aro { strokeColor: r.alfa(r.texto, 0.26); strokeWidth: 1.2 }
            Aro { vuelta: 360 * luna.avance; strokeWidth: 6; strokeColor: luna.avance > 0 ? r.alfa(r.acento, 0.22) : "transparent" }
            Aro { vuelta: 360 * luna.avance; strokeWidth: 2.4; strokeColor: luna.avance > 0 ? r.acento : "transparent" }
        }

        // cada texto se centra por su tinta, no por su caja: ni el interletraje ni la fuente lo desplazan
        component Letra: Text {
            id: l
            property real medio: 0
            color: r.texto; font.family: fm.name
            x: -(tinta.tightBoundingRect.x + tinta.tightBoundingRect.width / 2)
            y: medio - baselineOffset - (tinta.tightBoundingRect.y + tinta.tightBoundingRect.height / 2)
            TextMetrics { id: tinta; font: l.font; text: l.text }
        }
        Item {
            x: r.px; y: r.cy - (r.iconos.length ? 0 : 9)      // sin iconos, hora y día se recentran
            Letra { text: Qt.formatTime(r.fecha, "HH:mm"); font.pixelSize: 38 }
            Letra { medio: 34; text: r.dia; opacity: 0.78; font { pixelSize: 13; letterSpacing: 3 } }
            Row {
                x: -width / 2; y: -34 - height / 2; spacing: 8
                Repeater {
                    model: r.iconos
                    Loader {
                        required property string modelData
                        source: "../../reloj/Adorno.qml"; scale: 0.85
                        onLoaded: { item.valor = modelData; item.tono = Qt.binding(() => r.alfa(r.texto, 0.6)) }
                    }
                }
            }
        }

        Item {          // destello que recorre el aro una vez
            id: brillo
            property real f: 0
            readonly property real a: (2 * f - 0.5) * Math.PI
            x: r.px + Math.cos(a) * (r.radio - 3.5); y: r.cy + Math.sin(a) * (r.radio - 3.5)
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
