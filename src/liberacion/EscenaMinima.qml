import QtQuick

// Liberación mínima: tinta, 卍解 a un lado, Bankai al otro, un solo tajo y pétalos de cerezo.
Item {
    id: e
    property real t: 0
    property real espera: 0          // al encender: tiempo parado mientras carga el escritorio
    property bool entrada: false     // al encender: sale de la tinta y reposa con todo escrito y sin rastro del tajo
    property color acento: "#e8919d"
    property color tinta: "#141014"
    property color papel: "#f4e8ea"
    property color base: "#1f1a1f"
    property string fondo: ""
    property bool estirar: false
    property color relleno: "#000000"
    property real velo: 0

    // ---- partitura (segundos) ----
    readonly property real golpe: 1.20       // el tajo
    readonly property real abre: 1.66        // las dos mitades salen despedidas
    readonly property real fin: 2.60
    readonly property real aviso: entrada ? 0.12 : 0.24        // cuánto antes del tajo asoma el hilo de luz
    readonly property real selloFin: entrada ? 1.08 : 1.20     // el reposo es en 1.08: ahí el sello ya está quieto

    function tramo(a, b) { return Math.max(0, Math.min(1, (t - a) / (b - a))) }
    function frena(x) { return 1 - Math.pow(1 - x, 4) }
    function suave(x) { return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2 }

    readonly property real u: height / 1000
    readonly property real y0: height * 0.72
    readonly property real y1: height * 0.28
    readonly property real largo: Math.hypot(width, y1 - y0)
    readonly property real ang: Math.atan2(y1 - y0, width)
    readonly property real temblor: t >= golpe ? Math.pow(1 - tramo(golpe, golpe + 0.3), 2) : 0

    FontLoader { id: pincel; source: "YujiSyuku-Regular.ttf" }

    Item {
        id: cuadro
        width: e.width; height: e.height

        Rectangle { anchors.fill: parent; color: e.relleno }
        Image {
            anchors.fill: parent
            source: e.fondo; fillMode: e.estirar ? Image.Stretch : Image.PreserveAspectFit
            mipmap: true
            visible: e.t < 0.6 && !e.entrada
        }
        Rectangle { anchors.fill: parent; color: e.base; opacity: e.velo }
        Rectangle { anchors.fill: parent; color: e.tinta; opacity: e.entrada ? 1 : e.suave(e.tramo(0.02, 0.42)) }

        Item {
            anchors.fill: parent
            transform: Translate { x: Math.sin(e.t * 83) * 10 * e.u * e.temblor; y: Math.cos(e.t * 97) * 7 * e.u * e.temblor }

            // 卍 y 解: cada uno cae suave en su sitio
            Column {
                x: e.width * 0.22 - width / 2
                anchors.verticalCenter: parent.verticalCenter
                spacing: -20 * e.u
                Repeater {
                    model: ["卍", "解"]
                    Text {
                        required property string modelData
                        required property int index
                        readonly property real v: e.frena(e.tramo(0.22 + index * 0.22, 0.72 + index * 0.22))
                        text: modelData; color: e.papel
                        font { family: pincel.name; pixelSize: 270 * e.u }
                        opacity: v
                        transform: Translate { y: (1 - v) * -46 * e.u }
                    }
                }
            }

            // «Bankai», escrito de izquierda a derecha
            Item {
                id: firma
                readonly property real ancho: 640 * e.u
                readonly property real alto: ancho * dibujo.sourceSize.height / Math.max(1, dibujo.sourceSize.width)
                x: e.width * 0.73 - ancho / 2
                y: e.height * 0.5 - alto / 2
                width: ancho; height: alto
                Item {
                    width: firma.ancho * e.suave(e.tramo(0.46, 1.08)); height: firma.alto; clip: true
                    Image { id: dibujo; width: firma.ancho; height: firma.alto; source: "rotulo.png"; mipmap: true }
                }
                Rectangle {       // sello 斬
                    x: firma.ancho * 0.9; y: firma.alto * 0.94
                    width: 58 * e.u; height: width; radius: 6 * e.u; color: e.acento
                    scale: 1 + 0.5 * (1 - e.frena(e.tramo(0.98, e.selloFin)))
                    opacity: e.tramo(0.98, 1.04) * (1 - 0.4 * Math.pow(Math.sin(e.espera * 1.6), 2))   // late mientras espera
                    Text { anchors.centerIn: parent; text: "斬"; color: e.tinta; font { family: pincel.name; pixelSize: 38 * e.u } }
                }
            }
        }

        // destello muy corto en el instante del tajo
        Rectangle {
            anchors.fill: parent; color: e.papel
            opacity: e.t >= e.golpe ? 0.5 * (1 - e.tramo(e.golpe, e.golpe + 0.14)) : 0
        }
    }

    // tapa las rendijas de los bordes mientras las mitades aún no han salido
    Rectangle { anchors.fill: parent; color: e.tinta; visible: e.t >= e.golpe + 0.12 && e.t < e.abre }

    // al cortar, la imagen queda un instante "desencajada" y luego sale despedida
    Mitades {
        anchors.fill: parent
        fuente: cuadro
        t: e.t; instante: e.golpe + 0.12
        y0: e.y0; y1: e.y1
        filo: e.papel
        readonly property real salida: Math.pow(e.tramo(e.abre, e.fin - 0.18), 2.3)   // acelera hasta salir
        separa: 4 * e.u * e.frena(e.tramo(e.golpe + 0.12, e.golpe + 0.2)) + e.height * 1.2 * salida
        desliza: 26 * e.u * e.frena(e.tramo(e.golpe + 0.12, e.abre)) + e.width * 0.12 * salida
    }

    // ---- el tajo ----
    Item {
        y: e.y0
        rotation: e.ang * 180 / Math.PI
        transformOrigin: Item.TopLeft
        Rectangle {       // anticipación: un hilo de luz
            y: -e.u; height: 1.5 * e.u; color: "#ffffff"
            width: e.largo * e.suave(e.tramo(e.golpe - e.aviso, e.golpe - 0.02))
            opacity: e.t < e.golpe ? 0.55 * e.tramo(e.golpe - e.aviso, e.golpe - e.aviso * 0.4) : 0
        }
        Item {            // el trazo cruza en 0,09 s y se consume adelgazando
            readonly property real grosor: 1 - 0.86 * e.suave(e.tramo(e.golpe + 0.14, e.abre))
            readonly property real punta: e.frena(e.tramo(e.golpe, e.golpe + 0.09))
            visible: e.t >= e.golpe
            opacity: 1 - e.tramo(e.abre - 0.05, e.abre + 0.14)
            y: -height / 2
            width: e.largo * punta; height: 330 * e.u * grosor
            Image { anchors.fill: parent; source: "trazo.png"; mipmap: true }      // se estira: la punta siempre es punta
        }
    }

    // ---- pétalos: flotan, el tajo los lanza y siguen cayendo sobre el escritorio ----
    Repeater {
        model: 34
        Image {
            required property int index
            readonly property bool delCorte: index >= 14
            readonly property real r1: (index * 0.618034) % 1
            readonly property real r2: (index * 0.754877) % 1
            readonly property real nace: delCorte ? e.golpe + 0.04 + r2 * 0.08 : 0.2 + r2 * 0.7
            // los que flotan siguen cayendo mientras la escena aguanta
            readonly property real v: Math.max(0, e.t - nace) + (!delCorte && e.t > nace ? e.espera : 0)
            readonly property real caeY: py + empuje * lado * (110 + r2 * 210) * e.u + v * (90 + r1 * 120) * e.u
            readonly property real empuje: delCorte ? 1 - Math.exp(-v * 4.2) : 0
            // los del corte salen de puntos repartidos por la línea, hacia un lado u otro
            readonly property real px: delCorte ? r1 * e.width : r1 * e.width * 1.1
            readonly property real py: delCorte ? e.y0 + (e.y1 - e.y0) * r1 : e.height * (r2 * 0.8 - 0.08)
            readonly property real lado: index % 2 ? 1 : -1
            source: "petalo-" + index % 3 + ".png"
            width: (26 + (index * 7 % 5) * 9) * e.u; height: width
            x: px + empuje * (lado * 120 + (r2 - 0.5) * 260) * e.u - (v - (delCorte ? 0 : e.espera * 0.8)) * (50 + r2 * 90) * e.u + Math.sin(v * 3 + index) * 24 * e.u
            y: e.espera > 0 && !delCorte ? (caeY + 100) % (e.height * 1.15) - 100 : caeY
            rotation: index * 51 + v * (90 + index * 13 % 120)
            opacity: (e.t < nace ? 0 : Math.min(1, v * 7)) * (1 - e.tramo(e.fin - 0.4, e.fin))
            transform: Scale { origin.x: width / 2; xScale: 0.3 + 0.7 * Math.abs(Math.cos(v * 4 + index)) }   // revoloteo
        }
    }
}
