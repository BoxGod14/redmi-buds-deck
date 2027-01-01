import QtQuick
import org.kde.kirigami as Kirigami
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasmoid

PlasmoidItem {
    id: root

    Plasmoid.icon: "audio-headphones-symbolic"
    Plasmoid.status: buds.linked ? PlasmaCore.Types.ActiveStatus : PlasmaCore.Types.PassiveStatus
    toolTipMainText: buds.model
    toolTipSubText: buds.summary
    switchWidth: Kirigami.Units.gridUnit * 12
    switchHeight: Kirigami.Units.gridUnit * 12

    Buds {
        id: buds
        watching: root.expanded || Plasmoid.formFactor === PlasmaCore.Types.Planar
    }

    fullRepresentation: Panel {
        controller: buds
    }
}
