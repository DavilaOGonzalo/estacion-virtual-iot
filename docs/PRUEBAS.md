# Evidencias y pruebas

## Evidencia disponible en el proyecto

Estas imágenes son capturas reales existentes de MQTTX. GUIA.md las identifica como evidencia de una sesión previa al cierre de entregables:

| Archivo | Alcance que muestra |
|---|---|
| `assets/mqttx-conectado.png` | Cliente MQTTX conectado al broker público HiveMQ |
| `assets/mqttx-normal.png` | Cliente conectado, sin mensaje MQTT visible |
| `assets/mqttx-alerta.png` | El payload visible corresponde a NORMAL, muestra 42, 25 °C y 60 %, pese al nombre del archivo |

## Resultados registrados en GUIA.md

- NORMAL: `mqttx-alerta.png` muestra muestra 42, temperatura 25 °C, humedad 60 % y estado NORMAL.
- ALERTA: GUIA.md reporta muestra 49 y 31.4 °C, pero ninguna captura disponible muestra ese mensaje. La imagen etiquetada como alerta muestra NORMAL.
- La guía describe una conexión MQTT y una respuesta HTTP 200 en una sesión previa, sin una captura HTTP disponible.

## Limitaciones de la verificación de cierre

El workspace conserva `firmware.bin` y `firmware.elf` en `.pio/build/esp32dev/`, con sello de modificación del 1 de diciembre de 2026. No se pudo volver a compilar con `pio run` porque PlatformIO no estaba disponible en `PATH`. Tampoco había una sesión visible de VS Code/Wokwi desde la cual tomar capturas nuevas del circuito en ejecución, del monitor serial, de las variables del DHT22 o de la respuesta HTTP. Esos resultados quedan pendientes de captura real. No se simularon ni generaron capturas para reemplazarlos.
