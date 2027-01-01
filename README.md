# Redmi Buds en Linux

Dos programas independientes para manejar unos auriculares Redmi Buds: batería de cada auricular y
de la base y, según el modelo, cancelación de ruido, transparencia, ecualizador, gestos y otros
ajustes. Instala el que necesites, o los dos.

### 🎮 Plugin de Decky

Para la **Steam Deck en modo juego**. Aparece en el menú rápido (…), dentro de Decky.
Necesita [Decky Loader](https://decky.xyz).

```
sudo bash redmi-buds-decky/instalar.sh
```

### 🖥️ Widget de KDE Plasma

Para **cualquier Linux con KDE Plasma 6**, incluido el modo escritorio de la Steam Deck. Aparece en
la bandeja del sistema y también se puede poner en el panel o en el escritorio. Necesita Python 3 y
BlueZ (`bluetoothctl`). De momento solo lo he probado en SteamOS.

```
bash redmi-buds-plasma/instalar.sh
```

![Widget de Plasma](capturas/plasma.png)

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

La batería se muestra en todos. Con otros Redmi Buds que no estén en la lista se intenta leer
solo la batería.

Todavía no se puede editar el ecualizador personalizado, configurar el toque simple ni hacer
sonar los auriculares para encontrarlos.

## ¿Algo va mal? ¿Tienes otro modelo?

Estamos abiertos a cambios. [Abre una incidencia](https://github.com/BoxGod14/redmi-buds-linux/issues)
si algo falla, y también si funciona: así puedo marcar tu modelo como probado. Ayuda mucho incluir
el modelo exacto, si usas el plugin o el widget, y lo que devuelve esta orden con los auriculares conectados:

```
python3 comun/buds.py status
```

Si quieres arreglarlo tú, haz un fork y envía un *pull request*. Reviso todos los cambios antes de
incorporarlos.

## Cómo está hecho

Cada programa tiene su interfaz, y lo único que comparten es `comun/buds.py`, que habla con los
auriculares. Su tabla `MODELS` dice qué admite cada modelo, y las interfaces muestran solo eso. Si
lo cambias, vuelve a instalar el programa que uses. Las pruebas no necesitan auriculares:

```
cd comun && python3 -m unittest -v test_buds
```

## Licencia

AGPL-3.0. El protocolo y los datos de cada modelo están sacados de
[Gadgetbridge](https://gadgetbridge.org), Copyright (C) 2024 Jonathan Gobbo y colaboradores. Este
proyecto no tiene relación con Xiaomi ni con Gadgetbridge.
