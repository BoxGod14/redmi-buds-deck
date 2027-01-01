import QtQuick
import QtQuick.Layouts
import org.kde.plasma.components as PlasmaComponents

RowLayout {
    id: row
    property alias label: title.text
    property var value // "on" or "off"
    signal chosen(string value)

    Layout.fillWidth: true

    PlasmaComponents.Label {
        id: title
        elide: Text.ElideRight
        Layout.fillWidth: true
    }
    PlasmaComponents.Switch {
        objectName: "switch"
        checked: row.value === "on"
        onToggled: {
            row.chosen(checked ? "on" : "off");
            checked = Qt.binding(() => row.value === "on");
        }
    }
}
