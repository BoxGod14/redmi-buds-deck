# 🎮 Redmi Buds para Decky

Plugin de [Decky Loader](https://decky.xyz) para manejar unos Redmi Buds desde el menú rápido de la
Steam Deck. Los modelos compatibles, **cuáles están probados de verdad** y qué hacer si algo falla
están en el [README principal](../README.md).

## Instalar o actualizar

Necesitas Decky Loader ya instalado y la contraseña de `sudo`. Desde esta carpeta:

```
sudo bash instalar.sh
```

El script copia el plugin a `/home/deck/homebrew/plugins` y reinicia Decky, así que mejor sin ningún
juego abierto.

## Usar

Abre el menú rápido (…) > Decky > **Redmi Buds**. La información se actualiza cada 10 segundos
mientras el panel está abierto; con el panel cerrado no consulta nada.

## Quitar

Desde los ajustes de Decky, en la lista de plugins, o con:

```
sudo rm -r /home/deck/homebrew/plugins/redmi-buds-decky
sudo systemctl restart plugin_loader
```

## Archivos

- `main.py`: backend. Ejecuta `buds.py` con el Python del sistema.
- `dist/index.js`: interfaz, escrita a mano (no hay que compilar nada).
- `../comun/buds.py`: habla con los auriculares. El instalador lo copia junto al plugin.

Los registros están en `/home/deck/homebrew/logs/redmi-buds-decky`.
