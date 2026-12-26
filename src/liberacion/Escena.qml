import QtQuick
import QtQuick.Shapes

// La liberación del Bankai como una partitura: cada momento tiene un solo protagonista.
// En t = 0 tapa la pantalla por completo: es lo que se ve al quitarse el bloqueo.
Item {
    id: e
    property real t: 0
    property real espera: 0
    property color acento: "#e8919d"
    property color tinta: "#141014"
    property color papel: "#f4e8ea"
    property color base: "#1f1a1f"
    property string fondo: ""            // imagen de la pantalla de bloqueo
    property bool estirar: false         // cómo la coloca el bloqueo
    property color relleno: "#000000"
    property real velo: 0
    property string nombre: "夜桜一閃"
    property string lectura: "YOZAKURA ISSEN"
    property string aura: "viva"         // viva · quieta · no (aura_figura en efectos.txt)

    // ---- etiquetas de la línea de tiempo (segundos) ----
    readonly property real aparece: 0.45     // surge la figura contra la luna
    readonly property real invoca: 1.15      // se escribe 卍解
    readonly property real golpe: 2.20       // el tambor: fotograma de impacto
    readonly property real suelta: 2.29      // estalla el reiatsu y llega el nombre
    readonly property real corte: 3.55       // el tajo
    readonly property real fin: 4.30

    function tramo(a, b) { return Math.max(0, Math.min(1, (t - a) / (b - a))) }
    function frena(x) { return 1 - Math.pow(1 - x, 4) }
    function suave(x) { return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2 }

    readonly property real u: height / 1000
    readonly property bool impacto: t >= golpe && t < suelta
    readonly property real suelto: frena(tramo(suelta, suelta + 0.55))
    readonly property real grieta: frena(tramo(corte + 0.12, corte + 0.18))
    readonly property real caida: Math.pow(tramo(corte + 0.2, fin - 0.04), 2.3)   // acelera hasta salir
    readonly property real y0: height * 0.74
    readonly property real y1: height * 0.26
    readonly property real largo: Math.hypot(width, y1 - y0)
    readonly property real ang: Math.atan2(y1 - y0, width)

    FontLoader { id: pincel; source: "YujiSyuku-Regular.ttf" }

    // Un kanji bajo otro, descubiertos de arriba abajo como al escribirlos
    component Vertical: Item {
        id: v
        property string texto: ""
        property real tam: 100
        property real trazo: 1          // 0..1
        property color tono: e.papel
        width: tam * 1.25
        height: texto.length * tam * 1.04
        Item {
            width: parent.width; height: v.height * v.trazo + (v.trazo > 0 ? v.tam * 0.1 : 0); clip: true
            Repeater {
                model: v.texto.length
                Text {
                    required property int index
                    width: v.width; y: index * v.tam * 1.04
                    horizontalAlignment: Text.AlignHCenter
                    text: v.texto.charAt(index); color: v.tono
                    style: Text.Outline; styleColor: Qt.rgba(e.acento.r, e.acento.g, e.acento.b, 0.55)
                    font { family: pincel.name; pixelSize: v.tam }
                }
            }
        }
    }

    // ================= la imagen completa =================
    Item {
        id: cuadro
        width: e.width; height: e.height

        // calma: la pantalla de bloqueo, calcada, se hunde en la tinta
        Rectangle { anchors.fill: parent; color: e.relleno }
        Image {
            anchors.fill: parent
            source: e.fondo; fillMode: e.estirar ? Image.Stretch : Image.PreserveAspectFit
            mipmap: true
            visible: e.t < 1.2
        }
        Rectangle { anchors.fill: parent; color: e.base; opacity: e.velo }
        Rectangle { anchors.fill: parent; color: e.tinta; opacity: e.suave(e.tramo(0.05, 0.75)) }
        Rectangle { anchors.fill: parent; color: e.acento; visible: e.impacto }

        Item {
            id: camara
            anchors.fill: parent
            readonly property real temblor: e.t >= e.suelta ? Math.pow(1 - e.tramo(e.suelta, e.suelta + 0.5), 2) : 0
            // acercamiento lento y continuo; al soltar, retrocede de golpe
            scale: 1 + 0.05 * e.suave(e.tramo(e.aparece, e.golpe)) - 0.03 * e.suelto + 0.02 * e.tramo(e.suelta, e.fin)
            transform: Translate {
                x: Math.sin(e.t * 71) * 14 * e.u * camara.temblor
                y: Math.cos(e.t * 89) * 9 * e.u * camara.temblor
            }

            // la luna: el único foco mientras hay calma
            Item {
                id: luna
                x: e.width / 2; y: e.height - 610 * e.u
                opacity: e.impacto ? 0 : e.frena(e.tramo(e.aparece, e.aparece + 0.9))
                Shape {
                    preferredRendererType: Shape.CurveRenderer
                    ShapePath {
                        strokeWidth: -1
                        fillGradient: RadialGradient {
                            centerX: 0; centerY: 0; focalX: 0; focalY: 0; centerRadius: 560 * e.u
                            GradientStop { position: 0.45; color: Qt.rgba(e.acento.r, e.acento.g, e.acento.b, 0.34) }
                            GradientStop { position: 1.0; color: "transparent" }
                        }
                        PathAngleArc { radiusX: 560 * e.u; radiusY: 560 * e.u; startAngle: 0; sweepAngle: 360 }
                    }
                }
                Shape {           // un Rectangle con radius deja ver las facetas a este tamaño
                    preferredRendererType: Shape.CurveRenderer
                    scale: 0.94 + 0.06 * e.frena(e.tramo(e.aparece, e.golpe)) + 0.16 * e.suelto
                    transformOrigin: Item.TopLeft
                    opacity: 0.92
                    ShapePath {
                        strokeWidth: -1; fillColor: e.acento
                        PathAngleArc { radiusX: 310 * e.u; radiusY: 310 * e.u; startAngle: 0; sweepAngle: 360 }
                    }
                }
            }
            // onda expansiva: una sola
            Shape {
                id: onda
                readonly property real v: e.frena(e.tramo(e.suelta, e.suelta + 0.7))
                readonly property real grosor: Math.max(1, 26 * e.u * (1 - v))
                readonly property real radio: (310 + 950 * v) * e.u - grosor / 2
                x: e.width / 2; y: luna.y
                preferredRendererType: Shape.CurveRenderer
                visible: e.t >= e.suelta && v < 1
                opacity: 1 - v
                ShapePath {
                    strokeWidth: onda.grosor; strokeColor: e.papel; fillColor: "transparent"
                    PathAngleArc { radiusX: onda.radio; radiusY: onda.radio; startAngle: 0; sweepAngle: 360 }
                }
            }

            // reiatsu
            ShaderEffect {
                width: 1100 * e.u; height: e.height
                x: (e.width - width) / 2
                visible: !e.impacto && e.t > e.aparece
                property real time: e.t + e.espera
                property real power: 0.34 * e.suave(e.tramo(e.aparece + 0.35, e.golpe)) + 0.66 * e.suelto
                property real ratio: width / height
                property color tone: e.acento
                property color paper: e.papel
                fragmentShader: "aura.frag.qsb"
            }

            // el suelo: llega de lado a lado, y la hierba se dobla con el mismo viento
            Image {
                id: suelo
                width: Math.max(2200 * e.u * 0.86, e.width * 1.06); height: 1020 * e.u * 0.86
                sourceSize: Qt.size(Math.round(2200 * e.u * 0.86), Math.round(height))
                source: "figura-suelo.svg"; fillMode: Image.Stretch
                visible: false; smooth: true; mipmap: true
            }
            ShaderEffect {
                width: suelo.width; height: suelo.height
                x: (e.width - width) / 2; y: figura.y
                opacity: figura.opacity
                property real time: e.t + e.espera
                property real fuerza: 0.0035 + 0.0075 * e.suelto
                property real ratio: width / height
                property real desde: 1.10
                property real hasta: 1.24
                property point pivote: Qt.point(0.5, 2.02)      // bajo tierra: solo se mueven las puntas
                property color tinte: "transparent"
                property var src: suelo
                fragmentShader: "viento.frag.qsb"
            }

            // el ronin
            Item {
                id: figura
                width: 900 * e.u * 0.86; height: 1020 * e.u * 0.86
                x: (e.width - width) / 2
                y: e.height - height + (1 - e.frena(e.tramo(e.aparece, e.aparece + 0.8))) * 45 * e.u
                opacity: e.suave(e.tramo(e.aparece, e.aparece + 0.55))
                readonly property real latigazo: e.t >= e.suelta ? Math.exp(-(e.t - e.suelta) * 2.6) : 0
                readonly property real viento: 1.1 + 2.4 * e.suelto
                component Capa: Image {
                    anchors.fill: parent
                    sourceSize: Qt.size(Math.round(width * 1.3), Math.round(height * 1.3))
                    smooth: true; mipmap: true
                }
                Image { id: halo; source: "figura-halo.png"; visible: false; smooth: true }
                ShaderEffect {
                    anchors.fill: parent
                    visible: e.aura !== "no" && !e.impacto
                    property real time: e.aura === "viva" ? e.t + e.espera : 3
                    property real power: 0.55 * e.suave(e.tramo(e.aparece + 0.3, e.golpe)) + 0.45 * e.suelto
                    property real ratio: width / height
                    property real suelo: 0.90
                    property color tono: e.papel
                    property color nucleo: "#ffffff"
                    property var src: halo
                    fragmentShader: "halo.frag.qsb"
                }
                Capa { source: "figura-pies.svg" }
                Capa { id: ropa; source: "figura-cuerpo.svg"; visible: false }
                ShaderEffect {          // el kimono ondea de rodilla para abajo; torso, manos y espada no se mueven
                    anchors.fill: parent
                    property real time: e.t + e.espera
                    property real fuerza: 0.0030 + 0.0045 * e.suelto + 0.010 * figura.latigazo
                    property real ratio: width / height
                    property real desde: 1.60
                    property real hasta: 1.90
                    property point pivote: Qt.point(0.46, -1.0)
                    property color tinte: "transparent"
                    property var src: ropa
                    fragmentShader: "viento.frag.qsb"
                }
                Capa {
                    source: "figura-pelo.svg"
                    transform: Rotation { origin.x: 412 * figura.width / 900; origin.y: 264 * figura.height / 1020
                        angle: Math.sin((e.t + e.espera) * 6.1 + 1) * figura.viento + figura.latigazo * 13 }
                }
            }

            // pocos pétalos, lentos, solo tras la liberación
            Repeater {
                model: 11
                Rectangle {
                    required property int index
                    readonly property real v: e.tramo(e.suelta + index * 0.05, e.fin + 0.9)
                    x: e.width * (0.14 + (index * 0.389 % 1) * 0.74) + Math.sin(e.t * 2.3 + index) * 26 * e.u - v * 120 * e.u
                    y: e.height * (0.04 + (index * 0.531 % 1) * 0.55) + v * 260 * e.u
                    width: (13 + index % 3 * 5) * e.u; height: width * 0.66
                    radius: height / 2; topRightRadius: 2 * e.u
                    rotation: index * 47 + e.t * (60 + index * 9)
                    color: index % 4 ? e.acento : e.papel
                    opacity: e.impacto || e.t < e.suelta ? 0 : 0.85 * e.tramo(e.suelta, e.suelta + 0.25)
                }
            }

            // 卍解, a la derecha, se escribe despacio
            Vertical {
                x: e.width * 0.80 - width / 2; y: e.height * 0.46 - height / 2
                texto: "卍解"; tam: 230 * e.u
                trazo: e.suave(e.tramo(e.invoca, e.invoca + 0.8))
                opacity: e.impacto ? 0 : 1
            }
            // el nombre de la espada, a la izquierda, con su sello
            Item {
                x: e.width * 0.20 - width / 2; y: e.height * 0.46 - height / 2
                width: rollo.width; height: rollo.height
                Vertical {
                    id: rollo
                    texto: e.nombre; tam: 118 * e.u
                    trazo: e.frena(e.tramo(e.suelta + 0.08, e.suelta + 0.75))
                }
                Text {
                    anchors.horizontalCenter: parent.left
                    anchors.horizontalCenterOffset: -22 * e.u
                    anchors.verticalCenter: parent.verticalCenter
                    rotation: -90
                    text: e.lectura; color: e.acento
                    font { family: pincel.name; pixelSize: 26 * e.u; letterSpacing: 10 * e.u }
                    opacity: e.tramo(e.suelta + 0.55, e.suelta + 0.9)
                }
                Rectangle {       // sello 斬 ("cortar")
                    anchors.top: parent.bottom; anchors.topMargin: 26 * e.u
                    anchors.horizontalCenter: parent.horizontalCenter
                    width: 62 * e.u; height: width; radius: 6 * e.u; color: e.acento
                    scale: 1 + 0.6 * (1 - e.frena(e.tramo(e.suelta + 0.7, e.suelta + 0.95)))
                    opacity: e.tramo(e.suelta + 0.7, e.suelta + 0.76)
                    Text { anchors.centerIn: parent; text: "斬"; color: e.tinta; font { family: pincel.name; pixelSize: 40 * e.u } }
                }
            }
        }
    }

    // ================= la imagen partida en dos =================
    Mitades {
        anchors.fill: parent
        fuente: cuadro
        t: e.t; instante: e.corte + 0.12
        y0: e.y0; y1: e.y1
        filo: e.papel
        separa: 7 * e.u * e.grieta + e.height * 1.2 * e.caida
        desliza: e.width * 0.14 * e.caida
    }

    // ================= un solo tajo =================
    Item {
        y: e.y0
        rotation: e.ang * 180 / Math.PI
        transformOrigin: Item.TopLeft
        visible: e.t >= e.corte && e.t < e.corte + 0.5
        component Filo: Shape {
            id: filo
            property real grosor: 10
            property color tono: "#ffffff"
            readonly property real punta: e.largo * e.frena(e.tramo(e.corte, e.corte + 0.11))
            readonly property real g: grosor * e.u * (1 - 0.8 * e.tramo(e.corte + 0.12, e.corte + 0.34))
            opacity: 1 - e.tramo(e.corte + 0.22, e.corte + 0.48)
            ShapePath {
                strokeWidth: -1; fillColor: filo.tono
                startX: 0; startY: 0
                PathLine { x: filo.punta * 0.7; y: -filo.g }
                PathLine { x: filo.punta; y: 0 }
                PathLine { x: filo.punta * 0.7; y: filo.g }
                PathLine { x: 0; y: 0 }
            }
        }
        Filo { grosor: 34; tono: e.acento }
        Filo { grosor: 10 }
    }
}
