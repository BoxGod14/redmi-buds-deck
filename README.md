# Redmi Buds en Linux

Dos programas independientes para manejar unos auriculares Redmi Buds: batería de cada auricular y
de la base y, según el modelo, cancelación de ruido, transparencia, ecualizador, gestos y otros
ajustes. Instala el que necesites, o los dos.

> **Por ahora solo está validado con unos Redmi Buds 3 Pro.** Los demás [modelos](#modelos) están
> incluidos, pero sin probar con auriculares de verdad.

| | 🎮 Plugin de Decky | 🖥️ Widget de KDE Plasma |
|---|---|---|
| **Para** | Steam Deck en modo juego | Cualquier Linux con Plasma 6, incluido el modo escritorio de la Deck |
| **Dónde sale** | Menú rápido (…) > Decky | Bandeja del sistema, panel o escritorio |
| **Necesita** | [Decky Loader](https://decky.xyz) | Python 3 y BlueZ (`bluetoothctl`) |
| **Instalación** | Con `sudo` | Sin `sudo`, solo para tu usuario |
| **Probado en** | SteamOS, Decky 3.2.6 | SteamOS, Plasma 6.7.3 |
| **Más información** | [redmi-buds-decky](redmi-buds-decky) | [redmi-buds-plasma](redmi-buds-plasma) |

![Widget de Plasma](capturas/plasma.png)

## Instalación

Descarga el código:

```
git clone https://github.com/BoxGod14/redmi-buds-linux.git
cd redmi-buds-linux
```

Instala el plugin de Decky, el widget o los dos:

```
sudo bash redmi-buds-decky/instalar.sh
bash redmi-buds-plasma/instalar.sh
```

Para **actualizar**, ejecuta `git pull` en esa carpeta y repite la instalación. Cómo quitarlos está
en la página de cada uno.

Los auriculares se emparejan y conectan como siempre, desde los ajustes de Bluetooth.

## Modelos

**Solo he podido probarlo con unos Redmi Buds 3 Pro.** No tengo los demás modelos: lo que admite
cada uno está sacado del código de [Gadgetbridge](https://gadgetbridge.org), del que me fío, y
comprobado únicamente con auriculares simulados. Puede que algo no funcione como debería.

| Modelo | Probado | Ruido y transparencia | Ecualizador | Gestos | Otros ajustes |
|---|---|---|---|---|---|
| Redmi Buds 3 Pro | ✅ Sí | Sí, con niveles | Sí | Sí | Detección de uso, conexión doble, respuesta automática |
| Redmi Buds 5 Pro, 6 y 6 Pro | ❔ No | Sí, con niveles | Sí | Sí | Los de los 3 Pro, cancelación y sonido adaptativos |
| Redmi Buds 6 Lite | ❔ No | Sí | No | Sí | Respuesta automática |
| Redmi Buds 6 Active | ❔ No | No | Sí | Sí | No |
| Redmi Buds 8 Active | ❔ No | No | Sí | Sí | Conexión doble, sonido adaptativo |
| Redmi Buds 8 Lite | ❔ No | No | Sí | Sí | No |
| Redmi Buds 4 Active | ❔ No | No | No | No | No |

- La batería debería verse en todos. Con otros Redmi Buds que no estén en la lista se intenta leer
  solo la batería.
- El nombre tiene que coincidir entero: unos «Redmi Buds 5» no son unos «Redmi Buds 5 Pro». El tuyo
  sale en los ajustes de Bluetooth.

Todavía no se puede editar el ecualizador personalizado, configurar el toque simple ni hacer
sonar los auriculares para encontrarlos.

## Si algo no funciona

- **«No conectados»:** conéctalos desde los ajustes de Bluetooth. Estos programas no los conectan.
- **«No contestan»:** acércalos y espera unos segundos.
- **Solo sale la batería:** tu modelo no está en la lista o los auriculares tienen otro nombre.
- **Falta el nivel de cancelación o el tipo de transparencia:** cada uno aparece solo con su modo
  activado, porque los auriculares no informan del otro.
- **La batería de la base no cambia:** probablemente sea la última que conocen los auriculares, de
  cuando estuvieron dentro.
- **Hay dos Redmi Buds conectados a la vez:** solo se manejan unos. Desconecta los otros.

## ¿Sigue fallando? ¿Tienes otro modelo?

Estamos abiertos a cambios. [Abre una incidencia](https://github.com/BoxGod14/redmi-buds-linux/issues)
si algo va mal, y también si funciona: así puedo marcar tu modelo como probado. Ayuda mucho incluir:

- El modelo exacto.
- Si usas el plugin o el widget, y en qué sistema.
- Lo que devuelve esta orden con los auriculares conectados. Solo lee, no cambia nada, y no incluye
  su dirección Bluetooth:

  ```
  python3 comun/buds.py status
  ```

Si quieres arreglarlo tú, haz un fork y envía un *pull request*. Reviso todos los cambios antes de
incorporarlos.

## Cómo está hecho

| Carpeta | Contenido |
|---|---|
| `comun` | `buds.py`, que habla con los auriculares, y sus pruebas. Es lo único que comparten |
| `redmi-buds-decky` | Plugin de Decky |
| `redmi-buds-plasma` | Widget de KDE Plasma |

`buds.py` también se puede usar desde la terminal:

```
python3 comun/buds.py status
python3 comun/buds.py set mode transparency
```

Los ajustes y valores que admite tu modelo salen en `options` al ejecutar `status`.

**Para añadir un modelo**, ponlo en la tabla `MODELS` de `comun/buds.py` con lo que admite. Las
interfaces se adaptan solas. Después pasa las pruebas, que usan auriculares simulados, y vuelve a
instalar el programa que uses:

```
cd comun && python3 -m unittest -v test_buds
```

## Licencia

AGPL-3.0. El protocolo y los datos de cada modelo están sacados de
[Gadgetbridge](https://gadgetbridge.org), Copyright (C) 2024 Jonathan Gobbo y colaboradores. Este
proyecto no tiene relación con Xiaomi ni con Gadgetbridge.
