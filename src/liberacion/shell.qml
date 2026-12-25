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
    readonly property bool clasica: efectos.estilo === "clasico"
    readonly property real fin: clasica ? 4.30 : 2.60
    readonly property real corteEn: clasica ? 3.67 : 1.32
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
            Quickshell.execDetached(["pw-play", "--volume", "0.65", carpeta + "/../sonidos/" + (clasica ? variante : "minimo") + "-" + vel + ".wav"])
        if (efectos.animacion === "no") { ocultar(); return }
        t = 0; cuadros = 0; peor = 0; cuadrosCorte = 0; tiempoCorte = 0; tarde = 0; estado = "jugando"
    }
    function anotar(texto) { console.log("bankai " + new Date().toISOString().slice(11, 23) + " " + texto) }
    property bool dibujada: false
    function ocultar() { estado = "oculto"; t = 0 }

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
    Timer { running: root.estado === "jugando"; interval: 9000; onTriggered: root.ocultar() }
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
                id: escena
                anchors.fill: parent
                sourceComponent: root.clasica ? completa : minima

                Component {
                    id: completa
                    Escena {
                        t: root.t; acento: root.cfg.acento ?? "#e8919d"; tinta: root.cfg.tinta ?? "#141014"; papel: root.cfg.papel ?? "#f4e8ea"
                        base: root.cfg.base ?? "#1f1a1f"; fondo: root.cfg.fondo ? "file://" + root.cfg.fondo : ""
                        estirar: root.cfg.estirar ?? false; relleno: root.cfg.relleno ?? "#000000"; velo: root.cfg.velo ?? 0.3
                        nombre: root.bankai[0]; lectura: root.bankai[1]
                    }
                }
                Component {
                    id: minima
                    EscenaMinima {
                        t: root.t; acento: root.cfg.acento ?? "#e8919d"; tinta: root.cfg.tinta ?? "#141014"; papel: root.cfg.papel ?? "#f4e8ea"
                        base: root.cfg.base ?? "#1f1a1f"; fondo: root.cfg.fondo ? "file://" + root.cfg.fondo : ""
                        estirar: root.cfg.estirar ?? false; relleno: root.cfg.relleno ?? "#000000"; velo: root.cfg.velo ?? 0.3
                    }
                }
                Connections {   // ¿llegó a dibujarse estando debajo del bloqueo?
                    target: escena.Window.window
                    function onFrameSwapped() {
                        if (root.estado === "armado" && !root.dibujada) { root.dibujada = true; root.anotar("primer fotograma en " + modelData.name) }
                    }
                }
            }
        }
    }
}
