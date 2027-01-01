import QtQuick
import QtQuick.Layouts
import org.kde.plasma.components as PlasmaComponents

RowLayout {
    id: row
    property alias label: title.text
    property var options: [] // [[valor, texto], …]
    property var value
    signal chosen(string value)

    Layout.fillWidth: true

    PlasmaComponents.Label {
        id: title
        elide: Text.ElideRight
        Layout.fillWidth: true
    }
    PlasmaComponents.ComboBox {
        id: combo
        function current() {
            return row.options.findIndex(o => o[0] === row.value);
        }
        objectName: "combo"
        model: row.options.map(o => o[1])
        currentIndex: current()
        onActivated: index => {
            row.chosen(row.options[index][0]);
            currentIndex = Qt.binding(current); // al elegir se pierde el enlace
        }
    }
}
