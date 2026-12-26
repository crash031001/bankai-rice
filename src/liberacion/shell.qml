// La liberación del Bankai, cargada y en espera para no tardar nada.
// Al bloquear se coloca DEBAJO de la pantalla de bloqueo; al desbloquear ya está ahí.
// Nunca recibe clics ni teclado.
import QtQuick
import QtQuick.Window
import Quickshell
import Quickshell.Io
import Quickshell.Wayland

ShellRoot {
    id: root
    // animación del paquete puesto; si no carga, se usa la de siempre: nunca una pantalla tapada
    property string rota: ""
    readonly property bool clasica: efectos.estilo === "clasico"
    readonly property string estilo: clasica ? "clasico" : "minimo"
    readonly property var propia: {
        const p = cfg.propia, a = p ? p[estilo] : null
        return a && rota !== p.id + "-" + estilo ? { id: p.id, clave: p.id + "-" + estilo, pausa: a.pausa, corte: a.corte, fin: a.fin } : null
    }
    readonly property real fin: propia ? propia.fin : clasica ? 4.30 : 2.60
    readonly property real corteEn: propia ? propia.corte : clasica ? 3.67 : 1.32
    readonly property string pista: propia ? propia.clave : clasica ? variante : "minimo"
    property int tarde: 0
    property int cuadrosCorte: 0
    property real tiempoCorte: 0
    // ajustes de efectos.txt
    readonly property real lento: efectos.velocidad === "lenta" ? 1 : efectos.velocidad === "rapida" ? 0.65 : 0.82
    readonly property string vel: efectos.velocidad === "lenta" || efectos.velocidad === "rapida" ? efectos.velocidad : "normal"
    readonly property string variante: efectos.sonido === "taiko" || efectos.sonido === "acero" ? efectos.sonido : "templo"
    property var bankai: ["夜桜一閃", "YOZAKURA ISSEN"]
    readonly property real fijo: Number(Quickshell.env("BANKAI_T") || 0)   // para congelar un fotograma
    readonly property string carpeta: Quickshell.shellDir
    property real t: fijo
    property string estado: fijo > 0 ? "armado" : "oculto"   // oculto | armado | jugando
    property var cfg: ({})
    property var efectos: ({})
    property int libres: 0
    property int cuadros: 0
    property real peor: 0

    FileView {
        path: root.carpeta + "/config.json"; blockLoading: true; watchChanges: true
        onFileChanged: reload()
        onLoaded: { try { root.cfg = JSON.parse(text()) } catch (x) {} }
    }
    FileView {
        path: Quickshell.env("HOME") + "/.config/bankai-rice/efectos.txt"; blockLoading: true; watchChanges: true
        onFileChanged: reload()
        onLoaded: {
            const o = {}
            for (const l of text().split("\n")) { const m = l.match(/^\s*(\w+)\s*=\s*(\w+)/); if (m) o[m[1]] = m[2] }
            root.efectos = o
        }
    }

    FileView {
        path: Quickshell.env("HOME") + "/.config/bankai-rice/bankai-nombre.txt"; blockLoading: true; watchChanges: true
        onFileChanged: reload()
        onLoaded: {
            const l = text().split("\n").map(x => x.trim()).filter(x => x && !x.startsWith(";"))
            if (l.length) root.bankai = [l[0], l[1] ?? ""]
        }
    }

    // ---- al encender: tapa desde el primer momento y aguanta antes del tajo ----
    property bool alEntrar: Quickshell.env("BANKAI_ENTRADA") === "1"
    property bool listo: true           // ¿está ya el escritorio cargado detrás?
    property real retenido: 0           // segundos que lleva aguantando
    readonly property real pausa: propia ? propia.pausa : clasica ? 2.15 : 1.08
    readonly property real esperaMinima: Number(Quickshell.env("BANKAI_ESPERA") || 0)   // solo para pruebas
    property real desde: 0

    function sonar(sufijo) {
        if (efectos.sonido !== "no")
            Quickshell.execDetached(["pw-play", "--volume", "0.65", carpeta + "/../sonidos/" + pista + "-" + vel + sufijo + ".wav"])
    }
    Timer {
        running: root.alEntrar; interval: 20
        onTriggered: {
            if (root.efectos.animacion === "no") { root.alEntrar = false; root.mostrarCursor(); return }
            root.listo = false; root.retenido = 0; root.sonoFinal = false; root.desde = Date.now()
            root.t = 0; root.dibujada = false; root.cuadros = 0; root.peor = 0
            root.cuadrosCorte = 0; root.tiempoCorte = 0; root.tarde = 0
            root.estado = "jugando"
            root.anotar("entrada")
        }
    }
    Process {
        id: capas
        command: ["hyprctl", "layers", "-j"]
        stdout: StdioCollector {
            onStreamFinished: {
                let ok = false
                try {   // Noctalia dibujado y fondo en cada pantalla; a los 6 s basta con Noctalia (hay quien no usa fondo o barra)
                    const m = Object.values(JSON.parse(text))
                    const hay = x => m.some(p => Object.values(p.levels).some(n => n.some(c => c.namespace.startsWith(x))))
                    ok = hay("noctalia-bar") && m.every(p => (p.levels["0"] ?? []).length > 0)
                        || hay("noctalia") && Date.now() - root.desde > 6000
                } catch (x) {}
                if (ok && Date.now() - root.desde >= root.esperaMinima * 1000) asentar.start()
            }
        }
    }
    Timer { running: !root.listo && !asentar.running; repeat: true; interval: 200; onTriggered: capas.running = true }
    Timer { id: asentar; interval: 500; onTriggered: root.soltar("escritorio listo") }   // que el vídeo pinte su primer fotograma
    Timer { running: !root.listo; interval: 12000; onTriggered: root.soltar("tiempo máximo") }
    function soltar(motivo) {
        if (listo) return
        anotar(motivo + " a los " + (Date.now() - desde) + " ms (aguantó " + retenido.toFixed(1) + " s)")
        listo = true
    }

    function armar() {
        if (estado !== "oculto" || efectos.animacion === "no") return
        t = 0; libres = 0; dibujada = false; estado = "armado"
        anotar("colocada")
    }
    function liberar(sonido) {
        espera.stop(); entrada.stop()
        anotar("orden de liberar (" + (sonido || "manual") + "), estado " + estado + (estado === "armado" ? ", ya dibujada: " + dibujada : ""))
        if (estado === "jugando") return
        if (efectos.sonido !== "no")
            Quickshell.execDetached(["pw-play", "--volume", "0.65", carpeta + "/../sonidos/" + pista + "-" + vel + ".wav"])
        if (efectos.animacion === "no") { ocultar(); return }
        t = 0; cuadros = 0; peor = 0; cuadrosCorte = 0; tiempoCorte = 0; tarde = 0; estado = "jugando"
    }
    function anotar(texto) { console.log("bankai " + new Date().toISOString().slice(11, 23) + " " + texto) }
    property bool dibujada: false
    property bool sonoFinal: false
    function ocultar() { if (alEntrar) mostrarCursor(); estado = "oculto"; t = 0; alEntrar = false; listo = true; retenido = 0 }
    // bankai-rice.lua arranca Hyprland con el cursor oculto; vuelve al terminar la entrada
    function mostrarCursor() { Quickshell.execDetached(["hyprctl", "eval", "hl.config({ cursor = { invisible = false } })"]) }

    IpcHandler {
        target: "bankai"
        function preparar(): void { root.anotar("aviso de bloqueo"); espera.restart() }
        function liberar(sonido: string): void { root.liberar(sonido) }
        function entrar(): void { root.armar(); entrada.restart() }   // al entrar al escritorio
        function estado(): string { return root.estado }
    }
    Timer { id: espera; interval: 500; onTriggered: root.armar() }   // que el bloqueo ya esté puesto
    Timer { id: entrada; interval: 700; onTriggered: root.liberar("") }

    FrameAnimation {   // al ritmo de la pantalla (120/144 Hz)
        running: root.estado === "jugando"
        onTriggered: {
            if (root.alEntrar) {
                if (!root.dibujada) return                      // no correr sin estar en pantalla
                if (root.cuadros === 0) root.sonar("-a")
                if (root.t >= root.pausa && !root.listo) { root.retenido += frameTime / root.lento; return }
                if (root.t >= root.pausa && !root.sonoFinal) { root.sonoFinal = true; root.sonar("-b") }
            }
            if (root.cuadros > 2) root.peor = Math.max(root.peor, frameTime)
            root.cuadros++
            if (root.t >= root.corteEn) { root.cuadrosCorte++; root.tiempoCorte += frameTime; if (frameTime > 0.0125) root.tarde++ }
            root.t += Math.min(frameTime, 1 / 30) / root.lento
            if (root.t >= root.fin) {
                console.log("bankai: " + root.cuadros + " fotogramas, el más lento " + Math.round(root.peor * 1000) + " ms · apertura: " + Math.round(root.cuadrosCorte / root.tiempoCorte) + " fps, " + root.tarde + " tardíos")
                root.ocultar()
            }
        }
    }

    // Red de seguridad: nunca tapar un escritorio desbloqueado.
    Process {
        id: consulta
        command: ["noctalia", "msg", "status"]
        stdout: StdioCollector {
            onStreamFinished: {
                if (root.estado !== "armado" || entrada.running) return
                let bloqueado = false
                try { bloqueado = JSON.parse(text).locked === true } catch (x) {}
                root.libres = bloqueado ? 0 : root.libres + 1
                if (root.libres >= 2) root.liberar("madera")
            }
        }
    }
    Timer { running: root.estado === "armado" && root.fijo === 0; repeat: true; interval: 350; onTriggered: consulta.running = true }
    Timer { running: root.estado === "jugando"; interval: root.alEntrar ? 18000 : 9000; onTriggered: root.ocultar() }
    Timer { running: root.fijo > 0; interval: 8000; onTriggered: Qt.quit() }

    Variants {
        model: Quickshell.screens
        PanelWindow {
            required property var modelData
            screen: modelData
            visible: root.estado !== "oculto"
            WlrLayershell.layer: WlrLayer.Overlay
            WlrLayershell.namespace: "bankai"
            WlrLayershell.keyboardFocus: WlrKeyboardFocus.None
            exclusionMode: ExclusionMode.Ignore
            anchors { top: true; bottom: true; left: true; right: true }
            color: "transparent"
            mask: Region {}

            Loader {
                id: delPaquete
                anchors.fill: parent
                active: root.propia !== null
                source: active ? "file://" + root.carpeta + "/../bankai/" + root.propia.id + (root.clasica ? "/Escena.qml" : "/EscenaMinima.qml") : ""
                onStatusChanged: if (status === Loader.Error) { root.anotar("la animación " + root.propia.clave + " no carga: uso la de siempre"); const id = root.propia.clave; Qt.callLater(() => root.rota = id) }
                onLoaded: {
                    const e = item, c = (k, d) => Qt.binding(() => root.cfg[k] ?? d)
                    e.t = Qt.binding(() => root.t); e.espera = Qt.binding(() => root.retenido); e.entrada = Qt.binding(() => root.alEntrar)
                    e.acento = c("acento", "#e6474c"); e.tinta = c("tinta", "#09090b"); e.papel = c("papel", "#f0ebe2"); e.base = c("base", "#0e0e11")
                    e.fondo = Qt.binding(() => root.cfg.fondo ? "file://" + root.cfg.fondo : ""); e.estirar = c("estirar", false)
                    e.relleno = c("relleno", "#000000"); e.velo = c("velo", 0.3)
                    e.nombre = Qt.binding(() => root.bankai[0]); e.lectura = Qt.binding(() => root.bankai[1])
                    if ("aura" in e) e.aura = Qt.binding(() => root.efectos.aura_figura ?? "viva")
                }
            }
            Loader {
                id: escena
                active: root.propia === null
                anchors.fill: parent
                sourceComponent: root.clasica ? completa : minima

                Component {
                    id: completa
                    Escena {
                        espera: root.retenido; t: root.t; acento: root.cfg.acento ?? "#e8919d"; tinta: root.cfg.tinta ?? "#141014"; papel: root.cfg.papel ?? "#f4e8ea"
                        base: root.cfg.base ?? "#1f1a1f"; fondo: root.cfg.fondo ? "file://" + root.cfg.fondo : ""
                        estirar: root.cfg.estirar ?? false; relleno: root.cfg.relleno ?? "#000000"; velo: root.cfg.velo ?? 0.3
                        nombre: root.bankai[0]; lectura: root.bankai[1]; aura: root.efectos.aura_figura ?? "viva"
                    }
                }
                Component {
                    id: minima
                    EscenaMinima {
                        entrada: root.alEntrar; espera: root.retenido; t: root.t; acento: root.cfg.acento ?? "#e8919d"; tinta: root.cfg.tinta ?? "#141014"; papel: root.cfg.papel ?? "#f4e8ea"
                        base: root.cfg.base ?? "#1f1a1f"; fondo: root.cfg.fondo ? "file://" + root.cfg.fondo : ""
                        estirar: root.cfg.estirar ?? false; relleno: root.cfg.relleno ?? "#000000"; velo: root.cfg.velo ?? 0.3
                    }
                }
                Connections {   // ¿llegó a dibujarse estando debajo del bloqueo?
                    target: delPaquete.Window.window
                    function onFrameSwapped() {
                        if (root.estado !== "oculto" && !root.dibujada) { root.dibujada = true; root.anotar("primer fotograma en " + modelData.name) }
                    }
                }
            }
        }
    }
}
