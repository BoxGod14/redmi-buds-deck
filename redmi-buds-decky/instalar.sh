#!/bin/bash
# Instala o actualiza el plugin en Decky. Ejecutar con:  sudo bash instalar.sh
set -eu
[ "$(id -u)" -eq 0 ] || { echo "Ejecútalo con sudo"; exit 1; }
origen="$(dirname "$(readlink -f "$0")")"
destino=/home/deck/homebrew/plugins/redmi-buds-decky
install -d -m 755 "$destino" "$destino/dist"
install -m 644 "$origen"/{plugin.json,package.json,main.py,README.md} "$origen"/../{comun/buds.py,LICENSE} "$destino/"
install -m 644 "$origen/dist/index.js" "$destino/dist/"
systemctl restart plugin_loader
echo "Listo. Abre el menú rápido (…) > Decky > Redmi Buds."
