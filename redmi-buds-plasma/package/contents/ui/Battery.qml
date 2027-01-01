import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PlasmaComponents
import org.kde.plasma.extras as PlasmaExtras

ColumnLayout {
    property alias label: title.text
    property var value: null // { level, charging } o null si no se sabe

    spacing: Kirigami.Units.smallSpacing
    Layout.fillWidth: true
    Layout.preferredWidth: 1

    PlasmaComponents.Label {
        id: title
        opacity: 0.75
        Layout.alignment: Qt.AlignHCenter
    }
    PlasmaExtras.Heading {
        level: 2
        text: value ? value.level + "%" : "—"
        color: value && value.level <= 20 && !value.charging ? Kirigami.Theme.negativeTextColor : Kirigami.Theme.textColor
        Layout.alignment: Qt.AlignHCenter
    }
    PlasmaComponents.ProgressBar {
        from: 0
        to: 100
        value: parent.value ? parent.value.level : 0
        Layout.fillWidth: true
    }
    PlasmaComponents.Label {
        text: "Cargando"
        opacity: value && value.charging ? 0.75 : 0
        font: Kirigami.Theme.smallFont
        Layout.alignment: Qt.AlignHCenter
    }
}
