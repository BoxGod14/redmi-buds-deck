// Plugin de Decky para los Redmi Buds. Escrito a mano: no necesita compilarse.
const React = window.SP_REACT;
const DFL = window.DFL;
const h = React.createElement;
const { useState, useEffect, useRef } = React;

const NAME = "Redmi Buds"; // debe coincidir con plugin.json
const loader = window.__DECKY_SECRET_INTERNALS_DO_NOT_USE_OR_YOU_WILL_BE_FIRED_deckyLoaderAPIInit;
if (!loader) throw new Error("No se encuentra la API de Decky Loader");
let api;
try {
    api = loader.connect(2, NAME);
} catch {
    api = loader.connect(1, NAME);
}
const getStatus = api.callable("status");
const setOption = api.callable("set_option");

const REFRESH_MS = 10000;

// Textos de cada valor. Lo que se puede elegir en cada modelo lo dice buds.py en "options".
const MODES = { anc: "Ruido", off: "Apagado", transparency: "Transp." };
const ANC_LEVELS = { adaptive: "Adaptativa", light: "Ligera", balanced: "Equilibrada", deep: "Profunda" };
const TRANSPARENCY = { regular: "Normal", voice: "Realzar voces", ambient: "Realzar ambiente" };
const EQ = {
    standard: "Estándar", balanced: "Equilibrado", bass: "Graves", treble: "Agudos",
    voice: "Voz", volume: "Volumen", custom: "Personalizado",
};
const TAP = {
    play_pause: "Reproducir / pausar", next: "Canción siguiente", previous: "Canción anterior",
    volume_up: "Subir volumen", volume_down: "Bajar volumen", none: "Nada",
};
const LONG = { sound_mode: "Cambiar modo de sonido", assistant: "Asistente de voz", none: "Nada" };
const SWITCHES = {
    adaptive_anc: "Cancelación adaptativa", adaptive_sound: "Sonido adaptativo",
    wear_detection: "Detectar si los llevas puestos", dual_connection: "Conexión a dos dispositivos",
    auto_answer: "Responder llamadas solo",
};
const GESTURES = [["double", "Doble toque", TAP], ["triple", "Triple toque", TAP], ["long", "Mantener pulsado", LONG]];
const SIDES = [["left", "izquierdo"], ["right", "derecho"]];

const PROBLEMS = {
    not_connected: "Los auriculares no están conectados a la Deck. Sácalos de la base o conéctalos desde el menú de Bluetooth.",
    not_paired: "No hay unos Redmi Buds emparejados con esta Deck.",
    no_response: "Los auriculares no contestan. Acércalos a la Deck y vuelve a intentarlo.",
    rejected: "Los auriculares han rechazado el cambio.",
    bad_request: "Ese ajuste no es válido.",
    internal: "Algo ha fallado en el plugin. El detalle está en los registros de Decky.",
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
            value && value.charging ? "Cargando" : ""));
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
        }, MODES[mode])));
}

const Row = ({ children }) => h(DFL.PanelSectionRow, null, children);

const Choice = ({ label, names, options, value, disabled, onChange }) =>
    h(Row, null, h(DFL.DropdownItem, {
        label, disabled,
        rgOptions: options.map((data) => ({ data, label: names[data] })),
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
    const changes = useRef(0); // una lectura que empezo antes de un cambio ya no vale

    const fetchStatus = (call, previous) => {
        const turn = changes.current;
        return call
            .catch((e) => ({ connected: false, reason: "internal", detail: String(e) }))
            .then((result) => {
                if (!alive.current || turn !== changes.current) return;
                const failedChange = previous && (!result.connected || result.error);
                if (failedChange) {
                    api.toaster.toast({ title: NAME, body: PROBLEMS[result.reason] || "El cambio no se ha aplicado." });
                }
                // Si se rechaza un cambio los auriculares siguen ahi: se vuelve a lo que habia.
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
            h(Row, null, h("div", { style: { padding: "8px 0", fontSize: "14px" } }, PROBLEMS[status.reason] || PROBLEMS.internal)),
            h(Row, null, h(DFL.ButtonItem, {
                layout: "below",
                onClick: () => {
                    setStatus(null);
                    refresh();
                },
            }, "Reintentar")));
    }

    const { battery, options } = status;
    const choice = (key, label, names, disabled) => options[key] &&
        h(Choice, { key, label, names, disabled, options: options[key], value: status[key], onChange: change(key) });
    const switches = Object.keys(SWITCHES).filter((key) => options[key]);
    return h(React.Fragment, null,
        h(DFL.PanelSection, { title: status.model },
            h(Row, null, h("div", { style: { display: "flex", gap: "12px", padding: "4px 0" } },
                h(Battery, { label: "Izquierdo", value: battery.left }),
                h(Battery, { label: "Derecho", value: battery.right }),
                h(Battery, { label: "Base", value: battery.case }))),
            !Object.keys(options).length && h(Row, null,
                h("div", { style: { fontSize: "13px", opacity: 0.7 } }, "De este modelo solo se puede ver la batería."))),
        (options.mode || options.eq) && h(DFL.PanelSection, { title: "Sonido" },
            options.mode && h(Row, null, h(ModeButtons, { modes: options.mode, value: status.mode, onChange: change("mode") })),
            status.mode === "anc" && choice("anc_level", "Cancelación", ANC_LEVELS, status.adaptive_anc === "on"),
            status.mode === "transparency" && choice("transparency_type", "Transparencia", TRANSPARENCY),
            choice("eq", "Ecualizador", EQ)),
        (switches.length > 0 || options.double_left) && h(DFL.PanelSection, { title: "Ajustes" },
            switches.map((key) => h(Toggle, { key, label: SWITCHES[key], value: status[key], onChange: change(key) })),
            options.double_left && h(Row, null,
                h(DFL.ButtonItem, { layout: "below", onClick: () => setShowGestures(!showGestures) },
                    showGestures ? "Ocultar gestos" : "Configurar gestos"))),
        showGestures && options.double_left && GESTURES.map(([gesture, title, names]) =>
            h(DFL.PanelSection, { key: gesture, title },
                SIDES.map(([side, label]) => choice(`${gesture}_${side}`, `Auricular ${label}`, names)))));
}

const plugin = () => ({
    name: NAME,
    titleView: h("div", { className: DFL.staticClasses.Title }, NAME),
    content: h(Content),
    icon: h(Icon),
});

export { plugin as default };
