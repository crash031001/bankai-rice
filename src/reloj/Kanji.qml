// Kanji grande y tenue al cambiar de espacio de trabajo
import QtQuick
import Quickshell
import Quickshell.Hyprland
import Quickshell.Wayland

Scope {
    id: k
    property bool encendido: false
    property var tema
    property string letra: ""
    property string pantalla: ""
    property bool visibleAhora: false
    property string propio: ""      // paquete con su propio Espacio.qml; si no carga, el kanji de siempre

    FontLoader { id: fm; source: "mincho.ttf" }

    Connections {
        target: Hyprland
        enabled: k.encendido
        function onRawEvent(ev) {
            if (ev.name !== "workspacev2") return
            const nombre = ev.data.slice(ev.data.indexOf(",") + 1)
            if (!"一二三四五六七八九十".includes(nombre)) return
            k.letra = nombre
            k.pantalla = Hyprland.focusedMonitor?.name ?? ""
            k.visibleAhora = true
        }
    }

    Variants {
        model: Quickshell.screens
        PanelWindow {
            id: win
            required property var modelData
            screen: modelData
            readonly property bool mio: k.visibleAhora && k.pantalla === modelData.name
            visible: mio          // solo existe en pantalla mientras dura
            WlrLayershell.layer: WlrLayer.Overlay
            WlrLayershell.namespace: "kanji-espacio"
            WlrLayershell.keyboardFocus: WlrKeyboardFocus.None
            exclusionMode: ExclusionMode.Ignore
            implicitWidth: 420; implicitHeight: 420
            color: "transparent"
            mask: Region {}

            Loader {
                id: suyo
                anchors.fill: parent
                active: k.propio !== ""
                source: active ? "file://" + Quickshell.shellDir + "/../bankai/" + k.propio + "/Espacio.qml" : ""
                onLoaded: { item.letra = Qt.binding(() => k.letra); item.fuente = fm.name }
                Binding { target: suyo.item; property: "tema"; value: k.tema; when: suyo.item !== null }
                Connections { target: suyo.item; function onFin() { k.visibleAhora = false } }
            }
            function empezar() { if (suyo.item) suyo.item.ir(); else anim.restart() }
            Text {
                id: letra
                visible: !suyo.item
                anchors.centerIn: parent
                text: k.letra
                color: k.tema.acento
                style: Text.Outline
                styleColor: Qt.rgba(0, 0, 0, 0.25)
                font { family: fm.name; pixelSize: 300 }
            }
            SequentialAnimation {
                id: anim
                ParallelAnimation {
                    NumberAnimation { target: letra; property: "opacity"; from: 0; to: 0.28; duration: 60 }
                    NumberAnimation { target: letra; property: "scale"; from: 1.08; to: 1; duration: 140; easing.type: Easing.OutQuint }
                }
                PauseAnimation { duration: 40 }
                NumberAnimation { target: letra; property: "opacity"; to: 0; duration: 130; easing.type: Easing.InCubic }
                ScriptAction { script: k.visibleAhora = false }
            }
            onMioChanged: if (mio) empezar()
            Connections { target: k; function onLetraChanged() { if (win.mio) win.empezar() } }
        }
    }
}
