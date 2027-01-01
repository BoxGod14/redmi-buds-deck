# Redmi Buds en la Steam Deck

Controla unos Redmi Buds 3 Pro desde la Steam Deck, tanto en modo juego como en modo escritorio:
batería de cada auricular y de la base, cancelación de ruido, transparencia, ecualizador, gestos
y ajustes.

| Carpeta | Para qué | Instalar o actualizar |
|---|---|---|
| `redmi-buds-decky` | Modo juego: plugin de [Decky Loader](https://decky.xyz) | `sudo bash redmi-buds-decky/instalar.sh` |
| `redmi-buds-plasma` | Modo escritorio: widget de KDE Plasma 6 | `bash redmi-buds-plasma/instalar.sh` |

Los dos usan `redmi-buds-decky/buds.py` para hablar con los auriculares. Tras cambiarlo hay que
volver a instalar ambos.

![Widget de Plasma](capturas/plasma.png)

## Licencia

AGPL-3.0. El protocolo está portado de [Gadgetbridge](https://gadgetbridge.org),
Copyright (C) 2024 Jonathan Gobbo.
