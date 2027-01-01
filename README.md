# Redmi Buds on Linux

Two independent programs to control Redmi Buds earbuds: battery level of each earbud and the case
and, depending on the model, noise cancelling, transparency, equalizer, gestures and other
settings. Install the one you need, or both.

> **So far this has only been validated with Redmi Buds 3 Pro.** The other [models](#models) are
> included, but have not been tested with real earbuds.

| | 🎮 Decky plugin | 🖥️ KDE Plasma widget |
|---|---|---|
| **For** | Steam Deck in Gaming Mode | Any Linux with Plasma 6, including the Deck's Desktop Mode |
| **Where it shows up** | Quick Access Menu (…) > Decky | System tray, panel or desktop |
| **Requires** | [Decky Loader](https://decky.xyz) | Python 3 and BlueZ (`bluetoothctl`) |
| **Tested on** | SteamOS, Decky 3.2.6 | SteamOS, Plasma 6.7.3 |
| **More information** | [redmi-buds-decky](redmi-buds-decky) | [redmi-buds-plasma](redmi-buds-plasma) |

Both follow the language of your system: Spanish if it is set to Spanish, and English otherwise.
Other languages are [easy to add](#how-it-works).

![Plasma widget](screenshots/plasma.png)

## Installation

Pair and connect the earbuds as usual, from your Bluetooth settings. Then download the program you
need from the [latest release](https://github.com/BoxGod14/redmi-buds-linux/releases/latest):

- **Decky:** download the `.zip` file and don't extract it. Enable developer mode in Decky's
  settings, then use the developer section to install a plugin from a ZIP file.
- **KDE Plasma:** download the `.plasmoid` file and run this in the folder where you saved it,
  without `sudo`:

  ```
  kpackagetool6 -t Plasma/Applet -i redmi-buds-plasma-*.plasmoid
  ```

To **update**, download the new version and repeat the steps. For the widget, use `-u` instead of
`-i`. Each program's page explains how to remove it.

### From source

```
git clone https://github.com/BoxGod14/redmi-buds-linux.git
cd redmi-buds-linux
sudo bash redmi-buds-decky/install.sh  # Decky plugin
bash redmi-buds-plasma/install.sh      # KDE Plasma widget
```

To update, run `git pull` and install again.

## Models

**I have only been able to test this with Redmi Buds 3 Pro.** I don't own the other models: what
each one supports is taken from the [Gadgetbridge](https://gadgetbridge.org) source code, which I
trust, and has only been checked against simulated earbuds. Some things may not work as expected.

| Model | Tested | Noise cancelling and transparency | Equalizer | Gestures | Other settings |
|---|---|---|---|---|---|
| Redmi Buds 3 Pro | ✅ Yes | Yes, with levels | Yes | Yes | Wear detection, dual connection, auto-answer |
| Redmi Buds 5 Pro, 6 and 6 Pro | ❔ No | Yes, with levels | Yes | Yes | Same as the 3 Pro, plus adaptive noise cancelling and adaptive sound |
| Redmi Buds 6 Lite | ❔ No | Yes | No | Yes | Auto-answer |
| Redmi Buds 6 Active | ❔ No | No | Yes | Yes | No |
| Redmi Buds 8 Active | ❔ No | No | Yes | Yes | Dual connection, adaptive sound |
| Redmi Buds 8 Lite | ❔ No | No | Yes | Yes | No |
| Redmi Buds 4 Active | ❔ No | No | No | No | No |

- Battery levels should work on all of them. For Redmi Buds that are not on the list, only the
  battery is read, if possible.
- The name has to match exactly: "Redmi Buds 5" are not "Redmi Buds 5 Pro". You can find yours in
  your Bluetooth settings.

Editing the custom equalizer, configuring the single tap and making the earbuds ring to find them
are not supported yet.

## Troubleshooting

- **Not connected:** connect the earbuds from your Bluetooth settings. These
  programs don't connect them for you.
- **Not responding:** bring them closer and wait a few seconds.
- **Only the battery is shown:** your model is not on the list, or the earbuds have a different name.
- **The noise cancelling level or transparency type is missing:** each one only appears while its
  mode is active, because the earbuds don't report the other one.
- **The case battery doesn't change:** it is probably the last value the earbuds know, from when
  they were inside the case.
- **Two pairs of Redmi Buds are connected at once:** only one is controlled. Disconnect the other.

## Still not working? Have another model?

Contributions are welcome. [Open an issue](https://github.com/BoxGod14/redmi-buds-linux/issues) if
something goes wrong, and also if it works, so I can mark your model as tested. It helps a lot to
include:

- The exact model.
- Whether you use the plugin or the widget, and on which system.
- The output of this command with the earbuds connected, run from a copy of this repository. It only
  reads, it doesn't change anything, and it doesn't include their Bluetooth address:

  ```
  python3 common/buds.py status
  ```

If you want to fix it yourself, fork the repository and send a pull request. I review every change
before merging it.

## How it works

| Folder | Contents |
|---|---|
| `common` | `buds.py`, which talks to the earbuds, and its tests. It's the only part both programs share |
| `redmi-buds-decky` | Decky plugin |
| `redmi-buds-plasma` | KDE Plasma widget |

You can also use `buds.py` from the terminal:

```
python3 common/buds.py status
python3 common/buds.py set mode transparency
```

The settings and values your model supports are listed under `options` in the output of `status`.

**To add a model**, add it to the `MODELS` table in `common/buds.py` with the settings it supports.
Both interfaces adapt to it automatically. Then run the tests, which use simulated earbuds, and
reinstall the program you use:

```
cd common && python3 -m unittest -v test_buds
```

**To add a language**, copy the `es` block in the `TRANSLATIONS` table, change `es` to the two-letter
code of the language and translate the texts. Each program has its own table: it's at the top of
`redmi-buds-decky/dist/index.js` and in `redmi-buds-plasma/package/contents/ui/i18n.js`. Anything
left untranslated is shown in English.

## License

AGPL-3.0. The protocol and the data for each model come from
[Gadgetbridge](https://gadgetbridge.org), Copyright (C) 2024 Jonathan Gobbo and contributors. This
project is not affiliated with Xiaomi or Gadgetbridge.
