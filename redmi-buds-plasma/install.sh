#!/bin/bash
# Installs or updates the Plasma widget for your user. Run with:  bash install.sh   (no sudo)
set -eu
here="$(dirname "$(readlink -f "$0")")"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
cp -r "$here/package" "$tmp/"
mkdir -p "$tmp/package/contents/code"
cp "$here/../common/buds.py" "$here/../LICENSE" "$tmp/package/contents/code/"
if kpackagetool6 -t Plasma/Applet -s local.redmibuds >/dev/null 2>&1; then
    kpackagetool6 -t Plasma/Applet -u "$tmp/package"
else
    kpackagetool6 -t Plasma/Applet -i "$tmp/package"
fi
