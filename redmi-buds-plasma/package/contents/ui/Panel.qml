import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PlasmaComponents
import org.kde.plasma.extras as PlasmaExtras
import "i18n.js" as I18n

PlasmaExtras.Representation {
    id: panel

    required property var controller
    readonly property var status: controller.ready ? controller.status : null

    readonly property var options: controller.options // what this model supports

    readonly property var modes: ({
        anc: I18n.tr("ANC"), off: I18n.tr("Off"), transparency: I18n.tr("Transparency")
    })
    readonly property var ancLevels: ({
        adaptive: I18n.tr("Adaptive"), light: I18n.tr("Light"), balanced: I18n.tr("Balanced"), deep: I18n.tr("Deep")
    })
    readonly property var transparencyTypes: ({
        regular: I18n.tr("Regular"), voice: I18n.tr("Enhance voices"), ambient: I18n.tr("Enhance ambient sound")
    })
    readonly property var equalizers: ({
        standard: I18n.tr("Standard"), balanced: I18n.tr("Balanced"), bass: I18n.tr("Bass"), treble: I18n.tr("Treble"),
        voice: I18n.tr("Voice"), volume: I18n.tr("Volume"), custom: I18n.tr("Custom")
    })
    readonly property var tapActions: ({
        play_pause: I18n.tr("Play / pause"), next: I18n.tr("Next track"), previous: I18n.tr("Previous track"),
        volume_up: I18n.tr("Volume up"), volume_down: I18n.tr("Volume down"), none: I18n.tr("None")
    })
    readonly property var longActions: ({
        sound_mode: I18n.tr("Change sound mode"), assistant: I18n.tr("Voice assistant"), none: I18n.tr("None")
    })
    readonly property var switches: [
        ["adaptive_anc", I18n.tr("Adaptive noise cancelling")], ["adaptive_sound", I18n.tr("Adaptive sound")],
        ["wear_detection", I18n.tr("Wear detection")], ["dual_connection", I18n.tr("Connect to two devices")],
        ["auto_answer", I18n.tr("Answer calls automatically")]
    ]
    readonly property var gestures: [
        ["double", I18n.tr("Double tap"), tapActions], ["triple", I18n.tr("Triple tap"), tapActions],
        ["long", I18n.tr("Touch and hold"), longActions]
    ]

    // A setting with several options, only visible if the model has it.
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
        text: panel.controller.linked ? I18n.tr("The earbuds are not responding") : I18n.tr("Earbuds not connected")
        explanation: panel.controller.linked ? I18n.tr("Bring them closer to the computer. It will try again on its own.")
                                             : I18n.tr("Take them out of the case or connect them from Bluetooth.")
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
                Battery { label: I18n.tr("Left"); value: panel.status ? panel.status.battery.left : null }
                Battery { label: I18n.tr("Right"); value: panel.status ? panel.status.battery.right : null }
                Battery { label: I18n.tr("Case"); value: panel.status ? panel.status.battery["case"] : null }
            }

            PlasmaComponents.Label {
                objectName: "onlyBattery"
                text: I18n.tr("Only the battery is available for this model.")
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
                label: I18n.tr("Noise cancelling level")
                names: panel.ancLevels
                relevant: panel.status !== null && panel.status.mode === "anc"
                enabled: panel.status !== null && panel.status.adaptive_anc !== "on"
            }
            Setting {
                key: "transparency_type"
                label: I18n.tr("Transparency type")
                names: panel.transparencyTypes
                relevant: panel.status !== null && panel.status.mode === "transparency"
            }
            Setting {
                key: "eq"
                label: I18n.tr("Equalizer")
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
                text: I18n.tr("Gestures")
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
                    Setting { key: modelData[0] + "_left"; label: I18n.tr("Left"); names: modelData[2] }
                    Setting { key: modelData[0] + "_right"; label: I18n.tr("Right"); names: modelData[2] }
                }
            }
        }
    }
}
