# Redmi Buds para Decky

Controla unos Redmi Buds 3 Pro desde el menú rápido de la Steam Deck: batería de cada
auricular y de la base, modo de sonido, ecualizador, gestos y ajustes.

- `buds.py`: habla con los auriculares. También funciona solo:
  `python3 buds.py status` o `python3 buds.py set mode transparency`
- `main.py`: backend de Decky
- `dist/index.js`: interfaz, escrita a mano (no hay que compilar nada)

Instalar o actualizar: `sudo bash instalar.sh`

El protocolo está portado de [Gadgetbridge](https://gadgetbridge.org), así que este plugin
se distribuye con su misma licencia, AGPL-3.0.
