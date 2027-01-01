// Translations, by the English text. The system's language is used, and English if it's not here.
// To add a language, copy "es" with its two-letter code and translate the right-hand side.
const TRANSLATIONS = {
    es: {
        "Not connected": "No conectados",
        "Not responding": "No contestan",
        "Reading…": "Leyendo…",
        "The earbuds did not apply the change.": "Los auriculares no han aplicado el cambio.",
        "The earbuds are not responding": "Los auriculares no contestan",
        "Bring them closer to the computer. It will try again on its own.": "Acércalos al ordenador. Se vuelve a intentar solo.",
        "Earbuds not connected": "Auriculares no conectados",
        "Take them out of the case or connect them from Bluetooth.": "Sácalos de la base o conéctalos desde Bluetooth.",
        "Only the battery is available for this model.": "De este modelo solo se puede ver la batería.",

        "Left": "Izquierdo", "Right": "Derecho", "Case": "Base", "Charging": "Cargando",

        "ANC": "Cancelación", "Off": "Apagado", "Transparency": "Transparencia",
        "Noise cancelling level": "Nivel de cancelación",
        "Adaptive": "Adaptativo", "Light": "Ligero", "Balanced": "Equilibrado", "Deep": "Profundo",
        "Transparency type": "Tipo de transparencia",
        "Regular": "Normal", "Enhance voices": "Realzar voces", "Enhance ambient sound": "Realzar ambiente",
        "Equalizer": "Ecualizador",
        "Standard": "Estándar", "Bass": "Graves", "Treble": "Agudos", "Voice": "Voz", "Volume": "Volumen",
        "Custom": "Personalizado",

        "Adaptive noise cancelling": "Cancelación adaptativa", "Adaptive sound": "Sonido adaptativo",
        "Wear detection": "Detectar si los llevas puestos", "Connect to two devices": "Conexión a dos dispositivos",
        "Answer calls automatically": "Responder llamadas solo",

        "Gestures": "Gestos",
        "Double tap": "Doble toque", "Triple tap": "Triple toque", "Touch and hold": "Mantener pulsado",
        "Play / pause": "Reproducir / pausar", "Next track": "Canción siguiente", "Previous track": "Canción anterior",
        "Volume up": "Subir volumen", "Volume down": "Bajar volumen", "None": "Nada",
        "Change sound mode": "Cambiar modo de sonido", "Voice assistant": "Asistente de voz",
    },
};

function tr(text) {
    for (const locale of Qt.locale().uiLanguages) {
        const language = locale.toLowerCase().split(/[-_]/)[0]; // "es-MX" is also "es"
        if (language === "en") {
            break;
        }
        if (TRANSLATIONS[language]) {
            return TRANSLATIONS[language][text] ?? text;
        }
    }
    return text;
}
