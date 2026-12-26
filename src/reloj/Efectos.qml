// Lee qué efectos del tema japonés están encendidos
import QtQuick
import Quickshell
import Quickshell.Io

Item {
    id: e
    property bool activo: false
    property var opciones: ({})
    readonly property bool viento: activo && opciones.viento !== "no"
    readonly property bool kanji: activo && opciones.kanji !== "no"

    FileView {
        path: Quickshell.env("HOME") + "/.local/state/bankai-rice/efectos.json"
        watchChanges: true
        onFileChanged: reload()
        onLoaded: { try { e.activo = JSON.parse(text()).activo } catch (x) {} }
    }
    FileView {
        path: Quickshell.env("HOME") + "/.config/bankai-rice/efectos.txt"
        watchChanges: true
        onFileChanged: reload()
        onLoaded: {
            const o = {}
            for (const linea of text().split("\n")) {
                const m = linea.match(/^\s*(\w+)\s*=\s*([\w-]+)/)
                if (m) o[m[1]] = m[2]
            }
            e.opciones = o
        }
    }
}
