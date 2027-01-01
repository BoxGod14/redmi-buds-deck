// State of the earbuds. Reads and changes it through buds.py.
import QtQuick
import org.kde.bluezqt as BluezQt
import org.kde.plasma.plasma5support as P5Support
import "i18n.js" as I18n

Item {
    id: root

    property bool watching: false // a panel is in view
    property var status: null
    property string warning: ""

    // Same criteria as buds.py: some "Buds" with Xiaomi's control service.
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
    // What the model supports. Goes through text so the lists are not rebuilt on every read.
    readonly property string optionsText: JSON.stringify(ready ? status.options : {})
    readonly property var options: JSON.parse(optionsText)
    readonly property string summary: {
        if (!linked) {
            return I18n.tr("Not connected");
        }
        if (!ready) {
            return status ? I18n.tr("Not responding") : I18n.tr("Reading…");
        }
        const level = (name, value) => I18n.tr(name) + " " + (value ? value.level + "%" : "—");
        const battery = status.battery;
        return [level("Left", battery.left), level("Right", battery.right), level("Case", battery["case"])].join(" · ");
    }

    property int changes: 0 // a read started before a change is out of date
    property int calls: 0
    property var pending: ({})
    readonly property string script: decodeURIComponent(Qt.resolvedUrl("../code/buds.py").toString().replace(/^file:\/\//, ""))

    function run(args, previous) {
        const quoted = [script, ...args].map(a => "'" + a.replace(/'/g, "'\\''") + "'").join(" ");
        // The trailing comment makes each command unique: Plasma ignores repeated ones.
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
            warning = I18n.tr("The earbuds did not apply the change.");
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
        if (address !== "") { // "linked" may not be updated yet
            poll.interval = 1500; // they take a moment to answer after connecting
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
