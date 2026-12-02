# Estación virtual de temperatura y humedad

**Integrantes:** DAVILA OCHOCHOQUE, GONZALO · SUAREZ LAVADO, PEDRO JUNIOR
**Entorno:** ESP32 · Wokwi + Visual Studio Code (PlatformIO)
**Variante del grupo:** dos umbrales de temperatura y estado NORMAL / ALERTA publicado con la lectura.

---

## PARTE 1. Investigación

### 1.1 Sensor DHT22 (AM2302)
| Característica | Valor típico |
|---|---|
| Temperatura | −40 a 80 °C, precisión ±0.5 °C, resolución 0.1 °C |
| Humedad relativa | 0 a 100 %, precisión ±2 a 5 %, resolución 0.1 % |
| Alimentación | 3.3 – 5.5 V |
| Interfaz | Un solo hilo (single-wire), digital |
| Frecuencia máxima de muestreo | 0.5 Hz (1 lectura cada 2 s) |
| Pines | VCC, DATA (SDA), NC, GND (se usa resistencia pull-up de 4.7–10 kΩ en módulos sueltos) |

Dentro lleva un sensor capacitivo de humedad y un termistor NTC, y un chip que digitaliza ambos valores.

### 1.2 Lectura digital
1. El microcontrolador baja la línea DATA ≥ 1 ms (señal de inicio) y luego la libera.
2. El DHT22 responde con un pulso bajo/alto de ~80 µs cada uno.
3. Envía **40 bits**: 16 bits de humedad, 16 bits de temperatura y 8 bits de checksum (suma de los 4 bytes anteriores).
4. El bit 0 y el bit 1 se distinguen por la **duración del pulso alto** (~26–28 µs = 0; ~70 µs = 1).
5. La temperatura usa bit de signo (bit 15) para valores negativos. Valor real = dato / 10.

La librería *Adafruit DHT* implementa este protocolo y valida el checksum; si falla devuelve `NaN`, por eso el código verifica `isnan()`.

### 1.3 Muestreo
- El sensor necesita ≥ 2 s entre lecturas; leer más rápido da datos repetidos o errores.
- La temperatura y humedad ambiente varían lentamente, por lo que 5 s (o más) es suficiente y ahorra ancho de banda/energía.
- Se usa `millis()` en lugar de `delay()` para no bloquear el cliente MQTT (`mqtt.loop()`).

### 1.4 Transmisión de datos por Wi-Fi
- El ESP32 se conecta como estación (STA) a un punto de acceso. En Wokwi la red virtual es **`Wokwi-GUEST`** (sin contraseña) con acceso a Internet.
- **HTTP:** modelo petición/respuesta (cliente → servidor). Se envía un `POST` con JSON. Sencillo, pero cada envío abre una conexión y lleva cabeceras pesadas.
- **MQTT:** modelo publicar/suscribir sobre TCP. Un *broker* recibe mensajes en *topics* y los reenvía a los suscriptores. Cabecera de 2 bytes mínimo, ideal para IoT. Puerto 1883 (sin cifrar), 8883 (TLS).
- **Formato:** JSON (`{"temperatura":25.0,"humedad":60.0,"estado":"NORMAL"}`), legible y fácil de procesar.
- Este proyecto publica por **ambos** canales: MQTT (broker público HiveMQ) y HTTP (httpbin.org, que devuelve el mensaje como eco, útil como evidencia).

---

## PARTE 2. Variante del grupo: umbrales y estado

| Condición | Estado |
|---|---|
| `TEMP_MIN` (18 °C) ≤ T ≤ `TEMP_MAX` (30 °C) | **NORMAL** |
| T < 18 °C **o** T > 30 °C | **ALERTA** |

Los umbrales están en `src/main.cpp` (`TEMP_MIN`, `TEMP_MAX`). El estado va en el JSON junto con temperatura, humedad y los umbrales, y también en un topic aparte (`.../estado`).

> Si su docente entiende "dos umbrales" como *precaución* y *crítico* (por ejemplo, solo calor), basta con cambiar la función `evaluarEstado()`.

---

## PARTE 3. Guía de ejecución paso a paso

### 3.1 Instalar herramientas (una sola vez)
1. Instalar **Visual Studio Code**: https://code.visualstudio.com
2. En VS Code → Extensiones (Ctrl+Shift+X) instalar:
   - **PlatformIO IDE**
   - **Wokwi Simulator**
3. Reiniciar VS Code. PlatformIO tardará unos minutos en descargar su núcleo la primera vez.
4. **Licencia de Wokwi:** pulsar `F1` → `Wokwi: Request a New License` y completar el inicio de sesión/solicitud en el navegador.
5. Si VS Code solicita la clave, abrir la vista **Wokwi Simulator** → **Enter License Key** e introducir allí la clave proporcionada por Wokwi. No compartirla en el chat ni subirla al repositorio. Usa **View License Information** para confirmar que quedó activa.
6. Cuando aparezcan las acciones rápidas de Wokwi, iniciar la simulación. Si pide configuración, seleccionar el `wokwi.toml` de este proyecto.

### 3.2 Abrir el proyecto
1. Descomprimir `estacion-virtual.zip`.
2. VS Code → `File > Open Folder` → seleccionar la carpeta **`estacion-virtual`** (la que contiene `platformio.ini`).
3. Esperar a que PlatformIO termine de indexar (barra inferior azul).

Estructura:
```
estacion-virtual/
├── platformio.ini     # placa, framework y librerías
├── wokwi.toml         # le dice a Wokwi qué firmware ejecutar
├── diagram.json       # circuito: ESP32 + DHT22
└── src/main.cpp       # código
```

### 3.3 Compilar
- Icono ✔ (Build) en la barra inferior de PlatformIO, o en terminal: `pio run`
- Debe terminar con **SUCCESS** y generar `.pio/build/esp32dev/firmware.bin` y `firmware.elf`.
- La primera compilación descarga librerías y puede tardar unos minutos.

### 3.4 Simular en Wokwi
1. `F1` → **Wokwi: Start Simulator** (o abrir `diagram.json` y pulsar ▶).
2. Se muestra el circuito y el **monitor serial** integrado. Deberían verse mensajes como:
```
=== Estación virtual de temperatura y humedad ===
Umbrales: min=18.0 °C | max=30.0 °C
Conectando a Wi-Fi 'Wokwi-GUEST' ....
Wi-Fi conectado. IP: 10.13.37.2
Conectando a MQTT broker.hivemq.com:1883 ... OK
----------------------------------------
Muestra #1 | T = 25.0 °C | H = 60.0 % | Estado: NORMAL
[MQTT] Topic: esp32/estacion-virtual/davila-suarez/lectura -> enviado
[MQTT] Payload: {"dispositivo":"esp32-estacion-01",...,"estado":"NORMAL",...}
[HTTP] POST http://httpbin.org/post -> código 200
```

### 3.5 Probar la variante (NORMAL → ALERTA)
1. Con la simulación corriendo, **clic sobre el DHT22** en el diagrama: aparecen controles de temperatura y humedad.
2. Subir la temperatura a **35 °C** → en el monitor serial el estado pasa a **ALERTA**.
3. Bajarla a **10 °C** → también **ALERTA** (umbral inferior).
4. Volver a **25 °C** → **NORMAL**.
5. Tomar capturas de cada caso.

### 3.6 Demostrar los mensajes recibidos (evidencia MQTT)
1. En MQTTX Desktop, crea una conexión nueva con **Host** `broker.hivemq.com`, **Port** `1883`, protocolo MQTT y TLS desactivado. Deja usuario y contraseña vacíos; usa un Client ID propio.
2. Conecta y crea una suscripción QoS 0 al filtro `esp32/estacion-virtual/davila-suarez/#`.
3. Con Wokwi corriendo, MQTTX recibe el JSON en `/lectura` y el estado de texto en `/estado` cada 5 segundos.
4. Captura los mensajes para `NORMAL` y `ALERTA`. Las capturas reales de la ejecución están en `docs/assets/`.

> Es un broker **público**: cualquiera puede ver sus mensajes. Cambien el topic por uno propio (ej. agregando sus códigos) para evitar mezclarse con otros grupos.

### 3.7 Evidencia HTTP
En el monitor serial aparece el código `200` y el eco de httpbin con el JSON enviado dentro del campo `"data"`. Capturar esa salida.

### 3.8 Explicación del código fuente
El programa completo está en [`src/main.cpp`](./src/main.cpp). No es necesario modificarlo para compilar o ejecutar la simulación.

| Bloque | Función |
|---|---|
| Configuración | Define GPIO 15 para DATA del DHT22, la red `Wokwi-GUEST`, los umbrales 18–30 °C, el periodo de 5 s y los destinos MQTT/HTTP. |
| `conectarWiFi()` | Activa el modo estación y espera la conexión Wi-Fi virtual antes de continuar. |
| `conectarMQTT()` | Reintenta la conexión con `broker.hivemq.com:1883` hasta que el cliente esté conectado. |
| `evaluarEstado(t)` | Devuelve `ALERTA` si T < 18 °C o T > 30 °C; los límites se consideran `NORMAL`. |
| `publicarHTTP(payload)` | Envía el JSON mediante POST a httpbin.org y muestra el código HTTP y parte de la respuesta. |
| `setup()` | Inicializa el puerto serial a 115200 baudios, el sensor y la configuración MQTT. |
| `loop()` | Mantiene MQTT activo, muestrea cada 5 s, descarta lecturas inválidas y publica las lecturas por MQTT y HTTP. |

El documento JSON contiene `dispositivo`, `muestra`, `temperatura`, `humedad`, `estado`, `umbral_min` y `umbral_max`. El topic `/lectura` recibe ese JSON; `/estado` recibe únicamente `NORMAL` o `ALERTA`.

### 3.9 Capturas existentes y discrepancia de etiquetas
Las capturas son archivos preexistentes de MQTTX. Los nombres `mqttx-normal.png` y `mqttx-alerta.png` no coinciden con el contenido visible:

**Conexión al broker**

![MQTTX conectado a HiveMQ](./docs/assets/mqttx-conectado.png)

**Archivo `mqttx-normal.png`: no se ve un mensaje MQTT**

![Mensaje MQTT con estado NORMAL](./docs/assets/mqttx-normal.png)

**Archivo `mqttx-alerta.png`: el mensaje visible es NORMAL, muestra 42, 25 °C y 60 %**

![Mensaje MQTT visible con estado NORMAL](./docs/assets/mqttx-alerta.png)

La guía de trabajo reportó una lectura ALERTA con muestra 49 y 31.4 °C, pero la captura disponible con ese nombre muestra NORMAL y muestra 42. Por lo tanto, la evidencia visual de ALERTA queda pendiente de reemplazo por una captura real coincidente.

En Wokwi también se observó la conexión a `Wokwi-GUEST` y una respuesta HTTP 200. Al llegar a la publicación HTTP, el flujo ya había completado la conexión MQTT.

### 3.10 Solución de problemas
| Problema | Solución |
|---|---|
| `Wokwi: Start Simulator` dice que no encuentra el firmware | Compilar primero (3.3) y verificar rutas en `wokwi.toml` |
| Pide licencia | `F1` → *Wokwi: Request a New License* |
| Wokwi pide seleccionar configuración | Seleccionar `wokwi.toml` de la carpeta del proyecto |
| Wi-Fi no conecta | El SSID debe ser exactamente `Wokwi-GUEST`, contraseña vacía |
| MQTT `rc=-2` o falla repetida | Broker saturado/lento: esperar y reintentar, o cambiar `MQTT_HOST` a `test.mosquitto.org` |
| HTTP devuelve código negativo | Servicio caído momentáneamente; poner `USAR_HTTP 0` y quedarse con MQTT |
| `Error al leer el DHT22` | Revisar que SDA esté al pin **15** en `diagram.json` |
| Error de compilación con ArduinoJson | Usar ArduinoJson 7.x (el código usa `JsonDocument`) |

### 3.11 Lista de entregables
- [x] Simulación Wokwi: [`diagram.json`](./diagram.json) y [`wokwi.toml`](./wokwi.toml)
- [x] Código fuente completo: [`src/main.cpp`](./src/main.cpp)
- [x] Tutorial técnico con evidencias: este documento
- [x] Presentación: [`docs/diapositivas.html`](./docs/diapositivas.html)
- [x] Tríptico digital imprimible: [`docs/triptico.html`](./docs/triptico.html)
- [ ] Video explicativo: excluido según lo solicitado
