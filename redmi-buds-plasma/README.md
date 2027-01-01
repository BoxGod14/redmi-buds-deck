# 🖥️ Redmi Buds para KDE Plasma

Widget para manejar unos Redmi Buds en cualquier Linux con Plasma 6. No hace falta una Steam Deck,
aunque de momento **solo está probado en SteamOS**. Los modelos compatibles, cuáles están probados
de verdad y qué hacer si algo falla están en el [README principal](../README.md).

![Widget de Plasma](../capturas/plasma.png)

## Instalar o actualizar

Necesitas Plasma 6, Python 3 y BlueZ (`bluetoothctl`). Desde esta carpeta, sin `sudo`:

```
bash instalar.sh
```

Si al actualizar sigue saliendo la versión anterior, cierra sesión y vuelve a entrar.

## Usar

- **Bandeja del sistema:** el icono aparece solo al conectar los auriculares. Pasa el ratón por
  encima para ver la batería y haz clic para abrir el panel.
- **Panel o escritorio:** clic derecho > «Añadir widgets» y busca «Redmi Buds».

Si no sale en la bandeja, haz clic derecho en ella, entra en su configuración y activa «Redmi Buds»
en la lista de elementos.

La información se actualiza cada 10 segundos con el panel abierto y cada 5 minutos con él cerrado.

## Quitar

```
kpackagetool6 -t Plasma/Applet -r local.redmibuds
```

## Archivos

- `package/contents/ui/Buds.qml`: estado de los auriculares.
- `package/contents/ui/Panel.qml`: la interfaz.
- `../comun/buds.py`: habla con los auriculares. El instalador lo copia dentro del widget.
