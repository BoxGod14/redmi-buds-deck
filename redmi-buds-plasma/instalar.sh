#!/bin/bash
# Instala o actualiza el widget de Plasma para tu usuario. Ejecutar con:  bash instalar.sh   (sin sudo)
set -eu
aqui="$(dirname "$(readlink -f "$0")")"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
cp -r "$aqui/package" "$tmp/"
mkdir -p "$tmp/package/contents/code"
cp "$aqui/../comun/buds.py" "$aqui/../LICENSE" "$tmp/package/contents/code/"
if kpackagetool6 -t Plasma/Applet -s local.redmibuds >/dev/null 2>&1; then
    kpackagetool6 -t Plasma/Applet -u "$tmp/package"
else
    kpackagetool6 -t Plasma/Applet -i "$tmp/package"
fi
