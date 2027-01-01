# 🖥️ Redmi Buds for KDE Plasma

Widget to control Redmi Buds on any Linux with Plasma 6. You don't need a Steam Deck, although **it
has only been tested on SteamOS** so far. See the [main README](../README.md) for the supported
models, which ones have actually been tested and what to do if something fails.

![Plasma widget](../screenshots/plasma.png)

## Install or update

You need Plasma 6, Python 3 and BlueZ (`bluetoothctl`). Download the `.plasmoid` file from the
[latest release](https://github.com/BoxGod14/redmi-buds-linux/releases/latest) and run this in the
folder where you saved it, without `sudo`:

```
kpackagetool6 -t Plasma/Applet -i redmi-buds-plasma-*.plasmoid
```

Use `-u` instead of `-i` if you already have it installed. To install or update from source instead,
run `bash install.sh` from this folder.

If you still see the old version after updating, log out and back in.

## Use

- **System tray:** the icon appears when the earbuds connect. Hover over it to see the battery
  levels and click it to open the panel.
- **Panel or desktop:** right-click > "Add Widgets" and search for "Redmi Buds".

If it doesn't show up in the tray, right-click the tray, open its settings and enable "Redmi Buds" in
the list of entries.

The information refreshes every 10 seconds while the panel is open and every 5 minutes while it's
closed.

## Remove

```
kpackagetool6 -t Plasma/Applet -r local.redmibuds
```

## Files

- `package/contents/ui/Buds.qml`: state of the earbuds.
- `package/contents/ui/Panel.qml`: the interface.
- `package/contents/ui/i18n.js`: translations.
- `../common/buds.py`: talks to the earbuds. It's copied into the widget when installing.
