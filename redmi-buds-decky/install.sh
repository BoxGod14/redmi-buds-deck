#!/bin/bash
# Installs or updates the Decky plugin. Run with:  sudo bash install.sh
set -eu
[ "$(id -u)" -eq 0 ] || { echo "Run it with sudo"; exit 1; }
here="$(dirname "$(readlink -f "$0")")"
target=/home/deck/homebrew/plugins/redmi-buds-decky
install -d -m 755 "$target" "$target/dist"
install -m 644 "$here"/{plugin.json,package.json,main.py,README.md} "$here"/../{common/buds.py,LICENSE} "$target/"
install -m 644 "$here/dist/index.js" "$target/dist/"
systemctl restart plugin_loader
echo "Done. Open the Quick Access Menu (…) > Decky > Redmi Buds."
