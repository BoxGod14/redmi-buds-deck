import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PlasmaComponents
import org.kde.plasma.extras as PlasmaExtras

PlasmaExtras.Representation {
    id: panel

    required property var controller
    readonly property var status: controller.ready ? controller.status : null

    readonly property var options: controller.options // lo que admite este modelo

    readonly property var modes: ({ anc: "Cancelación", off: "Apagado", transparency: "Transparencia" })
    readonly property var ancLevels: ({ adaptive: "Adaptativa", light: "Ligera", balanced: "Equilibrada", deep: "Profunda" })
    readonly property var transparencyTypes: ({ regular: "Normal", voice: "Realzar voces", ambient: "Realzar ambiente" })
    readonly property var equalizers: ({
        standard: "Estándar", balanced: "Equilibrado", bass: "Graves", treble: "Agudos",
        voice: "Voz", volume: "Volumen", custom: "Personalizado"
    })
    readonly property var tapActions: ({
        play_pause: "Reproducir / pausar", next: "Canción siguiente", previous: "Canción anterior",
        volume_up: "Subir volumen", volume_down: "Bajar volumen", none: "Nada"
    })
    readonly property var longActions: ({ sound_mode: "Cambiar modo de sonido", assistant: "Asistente de voz", none: "Nada" })
    readonly property var switches: [
        ["adaptive_anc", "Cancelación adaptativa"], ["adaptive_sound", "Sonido adaptativo"],
        ["wear_detection", "Detectar si los llevas puestos"], ["dual_connection", "Conexión a dos dispositivos"],
        ["auto_answer", "Responder llamadas solo"]
    ]
    readonly property var gestures: [
        ["double", "Doble toque", tapActions], ["triple", "Triple toque", tapActions], ["long", "Mantener pulsado", longActions]
    ]

    // Un ajuste con varias opciones, visible solo si el modelo lo tiene.
    component Setting: Choice {
        property string key
        property bool relevant: true
        objectName: key
        visible: relevant && key in panel.options
        options: panel.options[key] ?? []
        value: panel.status ? panel.status[key] : undefined
        onChosen: value => panel.controller.set(key, value)
    }

    Layout.minimumWidth: Kirigami.Units.gridUnit * 18
    Layout.minimumHeight: Kirigami.Units.gridUnit * 18
    Layout.preferredWidth: Kirigami.Units.gridUnit * 21
    Layout.preferredHeight: Kirigami.Units.gridUnit * 24

    PlasmaComponents.BusyIndicator {
        anchors.centerIn: parent
        visible: panel.controller.linked && !panel.controller.status
    }

    PlasmaExtras.PlaceholderMessage {
        anchors.centerIn: parent
        width: parent.width - Kirigami.Units.gridUnit * 4
        visible: !panel.controller.linked || (panel.controller.status !== null && !panel.controller.ready)
        iconName: "audio-headphones"
        text: panel.controller.linked ? "Los auriculares no contestan" : "Auriculares no conectados"
        explanation: panel.controller.linked ? "Acércalos al ordenador. Se vuelve a intentar solo."
                                             : "Sácalos de la base o conéctalos desde Bluetooth."
    }

    PlasmaComponents.ScrollView {
        id: scroll
        anchors.fill: parent
        visible: panel.status !== null
        contentWidth: availableWidth

        ColumnLayout {
            width: scroll.availableWidth
            spacing: Kirigami.Units.largeSpacing

            Kirigami.InlineMessage {
                type: Kirigami.MessageType.Warning
                text: panel.controller.warning
                visible: text !== ""
                Layout.fillWidth: true
            }

            RowLayout {
                spacing: Kirigami.Units.gridUnit
                Battery { label: "Izquierdo"; value: panel.status ? panel.status.battery.left : null }
                Battery { label: "Derecho"; value: panel.status ? panel.status.battery.right : null }
                Battery { label: "Base"; value: panel.status ? panel.status.battery["case"] : null }
            }

            PlasmaComponents.Label {
                objectName: "onlyBattery"
                text: "De este modelo solo se puede ver la batería."
                visible: Object.keys(panel.options).length === 0
                opacity: 0.75
                wrapMode: Text.Wrap
                horizontalAlignment: Text.AlignHCenter
                Layout.fillWidth: true
            }

            RowLayout {
                spacing: Kirigami.Units.smallSpacing
                visible: "mode" in panel.options
                Repeater {
                    model: panel.options.mode ?? []
                    PlasmaComponents.Button {
                        required property string modelData
                        function active() {
                            return panel.status !== null && panel.status.mode === modelData;
                        }
                        objectName: "mode_" + modelData
                        text: panel.modes[modelData]
                        checkable: true
                        checked: active()
                        onClicked: {
                            panel.controller.set("mode", modelData);
                            checked = Qt.binding(active);
                        }
                        Layout.fillWidth: true
                        Layout.preferredWidth: 1
                    }
                }
            }

            Setting {
                key: "anc_level"
                label: "Nivel de cancelación"
                names: panel.ancLevels
                relevant: panel.status !== null && panel.status.mode === "anc"
                enabled: panel.status !== null && panel.status.adaptive_anc !== "on"
            }
            Setting {
                key: "transparency_type"
                label: "Tipo de transparencia"
                names: panel.transparencyTypes
                relevant: panel.status !== null && panel.status.mode === "transparency"
            }
            Setting {
                key: "eq"
                label: "Ecualizador"
                names: panel.equalizers
            }

            Kirigami.Separator {
                visible: panel.switches.some(s => s[0] in panel.options)
                Layout.fillWidth: true
            }

            Repeater {
                model: panel.switches
                Toggle {
                    required property var modelData
                    objectName: modelData[0]
                    label: modelData[1]
                    visible: modelData[0] in panel.options
                    value: panel.status ? panel.status[modelData[0]] : undefined
                    onChosen: value => panel.controller.set(modelData[0], value)
                }
            }

            PlasmaComponents.Button {
                id: gesturesButton
                objectName: "gestures"
                text: "Gestos"
                icon.name: checked ? "arrow-up" : "arrow-down"
                checkable: true
                visible: "double_left" in panel.options
                Layout.fillWidth: true
            }

            Repeater {
                model: panel.gestures
                ColumnLayout {
                    required property var modelData
                    visible: gesturesButton.checked && gesturesButton.visible
                    Layout.fillWidth: true
                    PlasmaExtras.Heading { level: 5; text: modelData[1] }
                    Setting { key: modelData[0] + "_left"; label: "Izquierdo"; names: modelData[2] }
                    Setting { key: modelData[0] + "_right"; label: "Derecho"; names: modelData[2] }
                }
            }
        }
    }
}
