// Sticker de reloj (arriba a la derecha de la laptop). Clic en la tira: calendario.
// Lo arranca y lo para el interruptor del tema.
import QtQuick
import Quickshell
import Quickshell.Io
import Quickshell.Wayland

ShellRoot {
    id: root
    readonly property int margenDerecha: 14
    // monitor de efectos.txt; si no, la pantalla del portátil; si no, la primera
    readonly property var pantalla: {
        const s = Quickshell.screens
        return s.find(x => x.name === efectos.opciones.monitor) ?? s.find(x => x.name.startsWith("eDP")) ?? s[0] ?? null
    }

    // Colores: los mismos que usa la animación (los escribe tema.py)
    property var tema: ({ acento: "#e8919d", fondo: "#201a1f", texto: "#f0e1e4" })
    FileView {
        path: Quickshell.shellDir + "/../liberacion/config.json"
        watchChanges: true
        onFileChanged: reload()
        onLoaded: { try { const c = JSON.parse(text()); root.tema = { acento: c.acento, fondo: c.base, texto: c.papel } } catch (x) {} }
    }

    // Iconos de la tira: uno por línea, hasta cuatro. Se actualizan al guardar.
    property var iconos: ["cafe", "musica", "codigo"]
    FileView {
        path: Quickshell.env("HOME") + "/.config/bankai-rice/iconos.txt"
        watchChanges: true
        onFileChanged: reload()
        onLoaded: {
            root.iconos = text().split("\n").map(l => l.trim()).filter(l => l && !l.startsWith(";"))
                .map(l => l.startsWith("~/") ? Quickshell.env("HOME") + l.slice(1) : l)
                .filter(l => l !== "ninguno").slice(0, 4)
        }
    }

    SystemClock { id: reloj; precision: SystemClock.Minutes }

    Efectos { id: efectos }
    Kanji { encendido: efectos.kanji; tema: root.tema }

    Variants {
        model: root.pantalla ? [root.pantalla] : []
        PanelWindow {
            id: panel
            required property var modelData
            screen: modelData
            WlrLayershell.layer: WlrLayer.Bottom
            WlrLayershell.namespace: "reloj-escritorio"
            exclusionMode: ExclusionMode.Ignore
            anchors { top: true; right: true }
            margins.right: root.margenDerecha
            implicitWidth: 340
            implicitHeight: 600     // sitio para que caigan los pétalos
            color: "transparent"
            mask: Region { item: reloj_tira.zona }   // solo la tira recibe clics

            Reloj {
                id: reloj_tira; fecha: reloj.date; tema: root.tema; iconos: root.iconos
                onPulsado: if (efectos.viento) { mecer(); panel.soltar(3) }
            }

            ListModel { id: petalos }
            function soltar(n) {
                for (let i = 0; i < n && petalos.count < 8; i++)
                    petalos.append({ px: 225 + Math.random() * 80, py: 90 + Math.random() * 200,
                                     pd: -40 - Math.random() * 130, pg: (Math.random() - 0.5) * 700,
                                     pt: 3600 + Math.random() * 2200 })
            }
            Repeater {
                model: petalos
                Petalo {
                    required property int index
                    required property real px
                    required property real py
                    required property real pd
                    required property real pg
                    required property int pt
                    tono: Qt.lighter(root.tema.acento, 1.12)
                    desdeX: px; desdeY: py; deriva: pd; giro: pg; dura: pt
                    onCaido: petalos.remove(index)
                }
            }
            // de vez en cuando cae uno solo (y la tira se mece apenas)
            Timer {
                running: efectos.viento; repeat: true
                interval: 30000
                onTriggered: { panel.soltar(1); interval = 22000 + Math.random() * 25000 }
            }
        }
    }
}
