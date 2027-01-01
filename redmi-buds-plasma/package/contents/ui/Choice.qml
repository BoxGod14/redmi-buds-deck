import QtQuick
import QtQuick.Layouts
import org.kde.plasma.components as PlasmaComponents

RowLayout {
    id: row
    property alias label: title.text
    property var options: [] // valores que se pueden elegir
    property var names: ({}) // texto de cada valor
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
            return row.options.indexOf(row.value);
        }
        objectName: "combo"
        model: row.options.map(o => row.names[o])
        currentIndex: current()
        onModelChanged: currentIndex = Qt.binding(current)
        onActivated: index => {
            row.chosen(row.options[index]);
            currentIndex = Qt.binding(current); // al elegir se pierde el enlace
        }
    }
}
