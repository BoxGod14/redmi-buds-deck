// Decky plugin for Redmi Buds. Written by hand: there is nothing to build.
const React = window.SP_REACT;
const DFL = window.DFL;
const h = React.createElement;
const { useState, useEffect, useRef } = React;

const NAME = "Redmi Buds"; // must match plugin.json
const loader = window.__DECKY_SECRET_INTERNALS_DO_NOT_USE_OR_YOU_WILL_BE_FIRED_deckyLoaderAPIInit;
if (!loader) throw new Error("Decky Loader API not found");
let api;
try {
    api = loader.connect(2, NAME);
} catch {
    api = loader.connect(1, NAME);
}
const getStatus = api.callable("status");
const setOption = api.callable("set_option");

const REFRESH_MS = 10000;

// Translations, by the English text. Steam's language is used, and English if it's not here.
// To add a language, copy "es" with its two-letter code and translate the right-hand side.
const TRANSLATIONS = {
    es: {
        "ANC": "Ruido", "Off": "Apagado", "Transp.": "Transp.",
        "Adaptive": "Adaptativo", "Light": "Ligero", "Balanced": "Equilibrado", "Deep": "Profundo",
        "Regular": "Normal", "Enhance voices": "Realzar voces", "Enhance ambient sound": "Realzar ambiente",
        "Standard": "Estándar", "Bass": "Graves", "Treble": "Agudos", "Voice": "Voz", "Volume": "Volumen",
        "Custom": "Personalizado",
        "Play / pause": "Reproducir / pausar", "Next track": "Canción siguiente", "Previous track": "Canción anterior",
        "Volume up": "Subir volumen", "Volume down": "Bajar volumen", "None": "Nada",
        "Change sound mode": "Cambiar modo de sonido", "Voice assistant": "Asistente de voz",
        "Adaptive noise cancelling": "Cancelación adaptativa", "Adaptive sound": "Sonido adaptativo",
        "Wear detection": "Detectar si los llevas puestos", "Connect to two devices": "Conexión a dos dispositivos",
        "Answer calls automatically": "Responder llamadas solo",
        "Double tap": "Doble toque", "Triple tap": "Triple toque", "Touch and hold": "Mantener pulsado",
        "Left earbud": "Auricular izquierdo", "Right earbud": "Auricular derecho",
        "Left": "Izquierdo", "Right": "Derecho", "Case": "Base", "Charging": "Cargando",
        "Sound": "Sonido", "ANC level": "Nivel de ANC", "Transparency": "Transparencia", "Equalizer": "Ecualizador",
        "Settings": "Ajustes", "Set up gestures": "Configurar gestos", "Hide gestures": "Ocultar gestos",
        "Only the battery is available for this model.": "De este modelo solo se puede ver la batería.",
        "Try again": "Reintentar",
        "The change was not applied.": "El cambio no se ha aplicado.",
        "The earbuds are not connected to the Deck. Take them out of the case or connect them from the Bluetooth menu.":
            "Los auriculares no están conectados a la Deck. Sácalos de la base o conéctalos desde el menú de Bluetooth.",
        "There are no Redmi Buds paired with this Deck.": "No hay unos Redmi Buds emparejados con esta Deck.",
        "The earbuds are not responding. Bring them closer to the Deck and try again.":
            "Los auriculares no contestan. Acércalos a la Deck y vuelve a intentarlo.",
        "The earbuds rejected the change.": "Los auriculares han rechazado el cambio.",
        "That setting is not valid.": "Ese ajuste no es válido.",
        "Something went wrong in the plugin. See Decky's logs for details.":
            "Algo ha fallado en el plugin. El detalle está en los registros de Decky.",
    },
};

function tr(text) {
    for (const locale of window.LocalizationManager?.m_rgLocalesToUse ?? []) {
        const language = locale.toLowerCase().split("-")[0]; // "es-419" is also "es"
        if (language === "en") break;
        if (TRANSLATIONS[language]) return TRANSLATIONS[language][text] ?? text;
    }
    return text;
}

// Text of each value, translated when shown. buds.py says in "options" which ones each model has.
const MODES = { anc: "ANC", off: "Off", transparency: "Transp." };
const ANC_LEVELS = { adaptive: "Adaptive", light: "Light", balanced: "Balanced", deep: "Deep" };
const TRANSPARENCY = { regular: "Regular", voice: "Enhance voices", ambient: "Enhance ambient sound" };
const EQ = {
    standard: "Standard", balanced: "Balanced", bass: "Bass", treble: "Treble",
    voice: "Voice", volume: "Volume", custom: "Custom",
};
const TAP = {
    play_pause: "Play / pause", next: "Next track", previous: "Previous track",
    volume_up: "Volume up", volume_down: "Volume down", none: "None",
};
const LONG = { sound_mode: "Change sound mode", assistant: "Voice assistant", none: "None" };
const SWITCHES = {
    adaptive_anc: "Adaptive noise cancelling", adaptive_sound: "Adaptive sound",
    wear_detection: "Wear detection", dual_connection: "Connect to two devices",
    auto_answer: "Answer calls automatically",
};
const GESTURES = [["double", "Double tap", TAP], ["triple", "Triple tap", TAP], ["long", "Touch and hold", LONG]];
const SIDES = [["left", "Left earbud"], ["right", "Right earbud"]];

const PROBLEMS = {
    not_connected: "The earbuds are not connected to the Deck. Take them out of the case or connect them from the Bluetooth menu.",
    not_paired: "There are no Redmi Buds paired with this Deck.",
    no_response: "The earbuds are not responding. Bring them closer to the Deck and try again.",
    rejected: "The earbuds rejected the change.",
    bad_request: "That setting is not valid.",
    internal: "Something went wrong in the plugin. See Decky's logs for details.",
};

const Icon = () =>
    h("svg", { viewBox: "0 0 24 24", width: "1em", height: "1em", fill: "currentColor" },
        h("path", { d: "M7.5 3A4.5 4.5 0 0 0 3 7.5 4.5 4.5 0 0 0 6 11.7V19a2 2 0 0 0 4 0V7.5A4.5 4.5 0 0 0 7.5 3Zm9 0A4.5 4.5 0 0 0 14 7.5V19a2 2 0 0 0 4 0v-7.3a4.5 4.5 0 0 0 3-4.2A4.5 4.5 0 0 0 16.5 3Z" }));

const batteryColor = (level) => (level <= 20 ? "#e35e5e" : level <= 40 ? "#e0a840" : "#59bf40");

function Battery({ label, value }) {
    const level = value ? value.level : 0;
    return h("div", { style: { flex: 1, minWidth: 0, textAlign: "center" } },
        h("div", { style: { fontSize: "12px", opacity: 0.7 } }, label),
        h("div", { style: { fontSize: "20px", fontWeight: 700, lineHeight: "28px" } }, value ? `${level}%` : "—"),
        h("div", { style: { height: "4px", borderRadius: "2px", background: "rgba(255,255,255,.15)", overflow: "hidden" } },
            h("div", { style: { width: `${level}%`, height: "100%", background: batteryColor(level) } })),
        h("div", { style: { fontSize: "11px", opacity: 0.7, height: "16px", lineHeight: "16px" } },
            value && value.charging ? tr("Charging") : ""));
}

function ModeButtons({ modes, value, onChange }) {
    return h(DFL.Focusable, { "flow-children": "row", style: { display: "flex", gap: "6px", width: "100%" } },
        modes.map((mode) => h(DFL.DialogButton, {
            key: mode,
            onClick: () => mode !== value && onChange(mode),
            style: {
                flex: 1, minWidth: 0, width: "auto", padding: "10px 2px", fontSize: "13px",
                borderBottom: `3px solid ${mode === value ? "#1a9fff" : "transparent"}`,
                fontWeight: mode === value ? 700 : 400,
                opacity: mode === value ? 1 : 0.75,
            },
        }, tr(MODES[mode]))));
}

const Row = ({ children }) => h(DFL.PanelSectionRow, null, children);

const Choice = ({ label, names, options, value, disabled, onChange }) =>
    h(Row, null, h(DFL.DropdownItem, {
        label, disabled,
        rgOptions: options.map((data) => ({ data, label: tr(names[data]) })),
        selectedOption: value,
        onChange: (option) => option.data !== value && onChange(option.data),
    }));

const Toggle = ({ label, value, onChange }) =>
    h(Row, null, h(DFL.ToggleField, {
        label, checked: value === "on", onChange: (on) => onChange(on ? "on" : "off"),
    }));

function Content() {
    const [status, setStatus] = useState(null);
    const [showGestures, setShowGestures] = useState(false);
    const alive = useRef(true);
    const changes = useRef(0); // a read started before a change is out of date

    const fetchStatus = (call, previous) => {
        const turn = changes.current;
        return call
            .catch((e) => ({ connected: false, reason: "internal", detail: String(e) }))
            .then((result) => {
                if (!alive.current || turn !== changes.current) return;
                const failedChange = previous && (!result.connected || result.error);
                if (failedChange) {
                    api.toaster.toast({ title: NAME, body: tr(PROBLEMS[result.reason] || "The change was not applied.") });
                }
                // If a change is rejected the earbuds are still there: go back to the previous state.
                const stillThere = result.reason === "rejected" || result.reason === "bad_request";
                setStatus(failedChange && stillThere ? previous : result);
            });
    };
    const refresh = () => fetchStatus(getStatus());
    const change = (key) => (value) => {
        changes.current += 1;
        setStatus({ ...status, [key]: value });
        fetchStatus(setOption(key, value), status);
    };

    useEffect(() => {
        alive.current = true;
        let timer;
        const loop = () => refresh().then(() => {
            if (alive.current) timer = setTimeout(loop, REFRESH_MS);
        });
        loop();
        return () => {
            alive.current = false;
            clearTimeout(timer);
        };
    }, []);

    if (!status) {
        return h(DFL.PanelSection, null, h(Row, null,
            h("div", { style: { display: "flex", justifyContent: "center", padding: "16px" } },
                h(DFL.Spinner, { style: { width: "32px", height: "32px" } }))));
    }
    if (!status.connected) {
        return h(DFL.PanelSection, null,
            h(Row, null, h("div", { style: { padding: "8px 0", fontSize: "14px" } }, tr(PROBLEMS[status.reason] || PROBLEMS.internal))),
            h(Row, null, h(DFL.ButtonItem, {
                layout: "below",
                onClick: () => {
                    setStatus(null);
                    refresh();
                },
            }, tr("Try again"))));
    }

    const { battery, options } = status;
    const choice = (key, label, names, disabled) => options[key] &&
        h(Choice, { key, label, names, disabled, options: options[key], value: status[key], onChange: change(key) });
    const switches = Object.keys(SWITCHES).filter((key) => options[key]);
    return h(React.Fragment, null,
        h(DFL.PanelSection, { title: status.model },
            h(Row, null, h("div", { style: { display: "flex", gap: "12px", padding: "4px 0" } },
                h(Battery, { label: tr("Left"), value: battery.left }),
                h(Battery, { label: tr("Right"), value: battery.right }),
                h(Battery, { label: tr("Case"), value: battery.case }))),
            !Object.keys(options).length && h(Row, null,
                h("div", { style: { fontSize: "13px", opacity: 0.7 } }, tr("Only the battery is available for this model.")))),
        (options.mode || options.eq) && h(DFL.PanelSection, { title: tr("Sound") },
            options.mode && h(Row, null, h(ModeButtons, { modes: options.mode, value: status.mode, onChange: change("mode") })),
            status.mode === "anc" && choice("anc_level", tr("ANC level"), ANC_LEVELS, status.adaptive_anc === "on"),
            status.mode === "transparency" && choice("transparency_type", tr("Transparency"), TRANSPARENCY),
            choice("eq", tr("Equalizer"), EQ)),
        (switches.length > 0 || options.double_left) && h(DFL.PanelSection, { title: tr("Settings") },
            switches.map((key) => h(Toggle, { key, label: tr(SWITCHES[key]), value: status[key], onChange: change(key) })),
            options.double_left && h(Row, null,
                h(DFL.ButtonItem, { layout: "below", onClick: () => setShowGestures(!showGestures) },
                    tr(showGestures ? "Hide gestures" : "Set up gestures")))),
        showGestures && options.double_left && GESTURES.map(([gesture, title, names]) =>
            h(DFL.PanelSection, { key: gesture, title: tr(title) },
                SIDES.map(([side, label]) => choice(`${gesture}_${side}`, tr(label), names)))));
}

const plugin = () => ({
    name: NAME,
    titleView: h("div", { className: DFL.staticClasses.Title }, NAME),
    content: h(Content),
    icon: h(Icon),
});

export { plugin as default };
