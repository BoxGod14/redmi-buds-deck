// Estado de los auriculares. Lo lee y lo cambia a través de buds.py.
import QtQuick
import org.kde.bluezqt as BluezQt
import org.kde.plasma.plasma5support as P5Support

Item {
    id: root

    property bool watching: false // hay un panel a la vista
    property var status: null
    property string warning: ""

    // Mismo criterio que buds.py: unos "Buds" con el servicio de control de Xiaomi.
    readonly property string address: {
        const devices = BluezQt.Manager.connectedDevices;
        for (let i = 0; i < devices.length; ++i) {
            const uuids = Array.from(devices[i].uuids);
            if (/buds/i.test(devices[i].remoteName) && uuids.some(u => u.toLowerCase().startsWith("0000fd2d-"))) {
                return devices[i].address;
            }
        }
        return "";
    }
    readonly property bool linked: address !== ""
    readonly property bool ready: linked && status !== null && status.connected
    readonly property string model: ready ? status.model : "Redmi Buds"
    // Lo que admite el modelo. Pasa por texto para que las listas no se rehagan en cada lectura.
    readonly property string optionsText: JSON.stringify(ready ? status.options : {})
    readonly property var options: JSON.parse(optionsText)
    readonly property string summary: {
        if (!linked) {
            return "No conectados";
        }
        if (!ready) {
            return status ? "No contestan" : "Leyendo…";
        }
        const level = side => status.battery[side] ? status.battery[side].level + "%" : "—";
        return `Izquierdo ${level("left")} · Derecho ${level("right")} · Base ${level("case")}`;
    }

    property int changes: 0 // una lectura que empezó antes de un cambio ya no vale
    property int calls: 0
    property var pending: ({})
    readonly property string script: decodeURIComponent(Qt.resolvedUrl("../code/buds.py").toString().replace(/^file:\/\//, ""))

    function run(args, previous) {
        const quoted = [script, ...args].map(a => "'" + a.replace(/'/g, "'\\''") + "'").join(" ");
        // El comentario final hace única cada orden: Plasma ignora las repetidas.
        const command = `timeout 30 /usr/bin/python3 -I ${quoted} # ${++calls}`;
        pending[command] = { changes, previous };
        shell.connectSource(command);
    }

    function refresh() {
        run(["status"], null);
    }

    function set(key, value) {
        if (!ready || status[key] === value) {
            return;
        }
        const previous = status;
        changes += 1;
        warning = "";
        status = Object.assign({}, previous, { [key]: value });
        run(["set", key, value], previous);
    }

    function finished(call, data) {
        if (call.changes !== changes || !linked) {
            return;
        }
        let result;
        try {
            result = JSON.parse(data.stdout);
        } catch (e) {
            console.warn("redmibuds:", data.stderr);
            result = { connected: false, reason: "internal" };
        }
        if (call.previous && (!result.connected || result.error)) {
            warning = "Los auriculares no han aplicado el cambio.";
            if (result.reason === "rejected" || result.reason === "bad_request") {
                result = call.previous;
            }
        }
        status = result;
        poll.interval = watching ? 10000 : result.connected ? 300000 : 15000;
        poll.restart();
    }

    onWatchingChanged: {
        warning = "";
        if (watching && linked) {
            refresh();
        }
    }
    onAddressChanged: {
        status = null;
        changes += 1;
        if (address !== "") { // "linked" puede no haberse actualizado todavía
            poll.interval = 1500; // recién conectados tardan un poco en contestar
            poll.restart();
        } else {
            poll.stop();
        }
    }

    Timer {
        id: poll
        onTriggered: root.refresh()
    }

    P5Support.DataSource {
        id: shell
        engine: "executable"
        onNewData: (source, data) => {
            disconnectSource(source);
            const call = root.pending[source];
            delete root.pending[source];
            if (call) {
                root.finished(call, data);
            }
        }
    }
}
