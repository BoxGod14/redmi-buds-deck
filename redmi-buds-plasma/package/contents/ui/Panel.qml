import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PlasmaComponents
import org.kde.plasma.extras as PlasmaExtras

PlasmaExtras.Representation {
    id: panel

    required property var controller
    readonly property var status: controller.ready ? controller.status : null

    readonly property var modes: [["anc", "Cancelación"], ["off", "Apagado"], ["transparency", "Transparencia"]]
    readonly property var ancLevels: [["adaptive", "Adaptativa"], ["light", "Ligera"], ["balanced", "Equilibrada"], ["deep", "Profunda"]]
    readonly property var transparencyTypes: [["regular", "Normal"], ["voice", "Realzar voces"]]
    readonly property var equalizers: [["standard", "Estándar"], ["bass", "Graves"], ["treble", "Agudos"], ["voice", "Voz"]]
    readonly property var tapActions: [
        ["play_pause", "Reproducir / pausar"], ["next", "Canción siguiente"], ["previous", "Canción anterior"],
        ["volume_up", "Subir volumen"], ["volume_down", "Bajar volumen"], ["none", "Nada"]
    ]
    readonly property var longActions: [["sound_mode", "Cambiar modo de sonido"], ["assistant", "Asistente de voz"], ["none", "Nada"]]
    readonly property var gestures: [
        ["double", "Doble toque", tapActions], ["triple", "Triple toque", tapActions], ["long", "Mantener pulsado", longActions]
    ]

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
        explanation: panel.controller.linked ? "Acércalos a la Deck. Se vuelve a intentar solo."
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

            RowLayout {
                spacing: Kirigami.Units.smallSpacing
                Repeater {
                    model: panel.modes
                    PlasmaComponents.Button {
                        required property var modelData
                        function active() {
                            return panel.status !== null && panel.status.mode === modelData[0];
                        }
                        objectName: "mode_" + modelData[0]
                        text: modelData[1]
                        checkable: true
                        checked: active()
                        onClicked: {
                            panel.controller.set("mode", modelData[0]);
                            checked = Qt.binding(active);
                        }
                        Layout.fillWidth: true
                        Layout.preferredWidth: 1
                    }
                }
            }

            Choice {
                label: "Nivel de cancelación"
                visible: panel.status !== null && panel.status.mode === "anc"
                options: panel.ancLevels
                value: panel.status ? panel.status.anc_level : undefined
                onChosen: value => panel.controller.set("anc_level", value)
            }
            Choice {
                label: "Tipo de transparencia"
                visible: panel.status !== null && panel.status.mode === "transparency"
                options: panel.transparencyTypes
                value: panel.status ? panel.status.transparency_type : undefined
                onChosen: value => panel.controller.set("transparency_type", value)
            }
            Choice {
                objectName: "eq"
                label: "Ecualizador"
                options: panel.equalizers
                value: panel.status ? panel.status.eq : undefined
                onChosen: value => panel.controller.set("eq", value)
            }

            Kirigami.Separator { Layout.fillWidth: true }

            Toggle {
                label: "Detectar si los llevas puestos"
                value: panel.status ? panel.status.wear_detection : undefined
                onChosen: value => panel.controller.set("wear_detection", value)
            }
            Toggle {
                label: "Conexión a dos dispositivos"
                value: panel.status ? panel.status.dual_connection : undefined
                onChosen: value => panel.controller.set("dual_connection", value)
            }
            Toggle {
                objectName: "auto_answer"
                label: "Responder llamadas solo"
                value: panel.status ? panel.status.auto_answer : undefined
                onChosen: value => panel.controller.set("auto_answer", value)
            }

            PlasmaComponents.Button {
                id: gesturesButton
                objectName: "gestures"
                text: "Gestos"
                icon.name: checked ? "arrow-up" : "arrow-down"
                checkable: true
                Layout.fillWidth: true
            }

            Repeater {
                model: panel.gestures
                ColumnLayout {
                    required property var modelData
                    visible: gesturesButton.checked
                    Layout.fillWidth: true
                    PlasmaExtras.Heading { level: 5; text: modelData[1] }
                    Choice {
                        label: "Izquierdo"
                        options: modelData[2]
                        value: panel.status ? panel.status[modelData[0] + "_left"] : undefined
                        onChosen: value => panel.controller.set(modelData[0] + "_left", value)
                    }
                    Choice {
                        label: "Derecho"
                        options: modelData[2]
                        value: panel.status ? panel.status[modelData[0] + "_right"] : undefined
                        onChosen: value => panel.controller.set(modelData[0] + "_right", value)
                    }
                }
            }
        }
    }
}
