# 🎮 Redmi Buds for Decky

[Decky Loader](https://decky.xyz) plugin to control Redmi Buds from the Steam Deck's Quick Access
Menu. See the [main README](../README.md) for the supported models, **which ones have actually been
tested** and what to do if something fails.

## Install or update

You need Decky Loader already installed. Download the `.zip` file from the
[latest release](https://github.com/BoxGod14/redmi-buds-linux/releases/latest) without extracting
it, enable developer mode in Decky's settings and install the plugin from the ZIP file.

To install from source instead, run this from this folder:

```
sudo bash instalar.sh
```

The script copies the plugin to `/home/deck/homebrew/plugins` and restarts Decky, so it's best not
to have a game open.

## Use

Open the Quick Access Menu (…) > Decky > **Redmi Buds**. The information refreshes every 10 seconds
while the panel is open. Nothing is queried while it's closed.

## Remove

From the plugin list in Decky's settings, or with:

```
sudo rm -r /home/deck/homebrew/plugins/redmi-buds-decky
sudo systemctl restart plugin_loader
```

## Files

- `main.py`: backend. Runs `buds.py` with the system's Python.
- `dist/index.js`: interface, written by hand (nothing to build).
- `../comun/buds.py`: talks to the earbuds. It's copied next to the plugin when installing.

Logs are in `/home/deck/homebrew/logs/redmi-buds-decky`.
