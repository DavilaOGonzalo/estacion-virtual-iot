# Estación virtual IoT de temperatura y humedad

Proyecto de ESP32 y DHT22 en Wokwi. El firmware clasifica la temperatura como `NORMAL` o `ALERTA` según dos umbrales y publica lecturas por MQTT y HTTP.

**Integrantes:** Gonzalo Davila Ochochoque y Pedro Junior Suarez Lavado  
**Docente:** Juan Michael Dávila Galindo

## Funcionalidad

- Lee temperatura y humedad desde un DHT22 conectado al GPIO 15.
- Muestrea cada 5 segundos y descarta lecturas inválidas.
- Asigna `NORMAL` cuando 18 °C ≤ T ≤ 30 °C y `ALERTA` fuera de ese rango.
- Publica un JSON en `esp32/estacion-virtual/davila-suarez/lectura` y el estado en `.../estado`.
- Envía el JSON por HTTP POST a `http://httpbin.org/post`.

## Componentes

| Elemento | Detalle |
|---|---|
| ESP32 DevKit | `esp32dev`, framework Arduino |
| DHT22 | Sensor virtual de temperatura y humedad |
| GPIO | VCC a 3V3, SDA a GPIO 15, GND a GND |
| Wi-Fi | Red virtual `Wokwi-GUEST`, sin contraseña |
| MQTT | `broker.hivemq.com:1883`, topics del proyecto |
| HTTP | `httpbin.org/post`, endpoint de eco |

## Estructura

```text
.
├── .vscode/                 # Recomendaciones y tareas locales de VS Code
├── src/main.cpp             # Firmware original del proyecto
├── platformio.ini           # Placa, framework y librerías
├── diagram.json             # Circuito Wokwi
├── wokwi.toml               # Firmware que carga el simulador
├── docs/assets/             # Capturas existentes de MQTTX
├── docs/diapositivas.html   # Presentación HTML existente
├── docs/triptico.html       # Tríptico existente, conservado
├── GUIA.md                  # Guía de implementación y funcionamiento
└── ENTREGABLES-FINALES/     # Tutorial, presentaciones, guion y evidencias
```

## Instalación

1. Instala Visual Studio Code, PlatformIO IDE y Wokwi Simulator.
2. Abre en VS Code la carpeta raíz que contiene `platformio.ini`.
3. PlatformIO instala las dependencias declaradas en `lib_deps` la primera vez que compilas.
4. Si Wokwi solicita una licencia, configúrala en el cliente local. No subas la licencia al repositorio.

## Compilación y simulación

Desde la terminal de PlatformIO ejecuta:

```sh
pio run
```

Luego ejecuta `F1` → `Wokwi: Start Simulator`. Wokwi lee `wokwi.toml` y usa `.pio/build/esp32dev/firmware.bin`. Abre el monitor serial a 115200 baudios. Para iniciar la comprobación MQTT, conecta MQTTX a `broker.hivemq.com`, puerto `1883`, sin TLS, y suscribe `esp32/estacion-virtual/davila-suarez/#` con QoS 0.

En el panel del DHT22 prueba 25 °C, 31.4 °C y 10 °C. El código debería imprimir `NORMAL`, `ALERTA` y `ALERTA` para esas temperaturas. Las capturas actuales en `docs/assets/` y `ENTREGABLES-FINALES/Evidencias/` pertenecen a una sesión previa de MQTTX; no incluyen una captura de Wokwi o serial de la ejecución de preparación de estos entregables.

## Pruebas y resultados documentados

| Evidencia del proyecto | Resultado descrito en `GUIA.md` |
|---|---|
| `mqttx-normal.png` | MQTTX conectado, sin mensaje visible |
| `mqttx-alerta.png` | Muestra 42, 25 °C, 60 % y `NORMAL`, aunque el nombre incluye alerta |
| `mqttx-conectado.png` | MQTTX conectado al broker, sin mensaje visible |
| `firmware.bin`, `firmware.elf` | Artefactos compilados existentes, con fecha de modificación 1-12-2026 |

La captura disponible respalda una lectura NORMAL de 25 °C. `GUIA.md` reporta una lectura ALERTA a 31.4 °C, pero el archivo rotulado `mqttx-alerta.png` muestra NORMAL, no ALERTA. Ese resultado no queda verificado visualmente. En esta sesión no se pudo repetir `pio run` porque la orden `pio` no estaba disponible en `PATH`, ni iniciar Wokwi desde una ventana de VS Code. Consulta `ENTREGABLES-FINALES/02_Tutorial_Digital.docx` para el detalle de alcance y las pruebas pendientes.

## Seguridad

El ejemplo conserva la red abierta de Wokwi y utiliza MQTT público en el puerto 1883 sin TLS. No publiques credenciales, claves de Wokwi, certificados privados ni secretos. Añade esos valores a archivos locales ignorados por Git. Los topics MQTT de demostración son públicos.

## Archivos de entrega

- `ENTREGABLES-FINALES/01_Presentacion_Video_YouTube.pptx`
- `ENTREGABLES-FINALES/02_Tutorial_Digital.docx`
- `ENTREGABLES-FINALES/03_Presentacion_Diseno_Programa_Pruebas.pptx`
- `ENTREGABLES-FINALES/04_Guion_Video_YouTube.docx`
- `ENTREGABLES-FINALES/Evidencias/`
