/*
 * Estación virtual de temperatura y humedad
 * ESP32 + DHT22 en Wokwi (VS Code)
 * Integrantes: DAVILA OCHOCHOQUE, GONZALO · SUAREZ LAVADO, PEDRO JUNIOR
 *
 * Variante del grupo: dos umbrales de temperatura (mínimo y máximo).
 *   TEMP_MIN <= T <= TEMP_MAX  -> estado NORMAL
 *   T < TEMP_MIN  o  T > TEMP_MAX -> estado ALERTA
 * El estado se publica junto con la lectura (MQTT y/o HTTP).
 */
#include <Arduino.h>
#include <WiFi.h>
#include <HTTPClient.h>
#include <PubSubClient.h>
#include <ArduinoJson.h>
#include <DHT.h>

// ---------------- Configuración ----------------
#define DHT_PIN        15
#define DHT_TYPE       DHT22

// Wi-Fi virtual de Wokwi
const char* WIFI_SSID = "Wokwi-GUEST";
const char* WIFI_PASS = "";

// Variante: umbrales de temperatura (°C)
const float TEMP_MIN = 18.0;
const float TEMP_MAX = 30.0;

// Muestreo (el DHT22 admite como máximo 1 lectura cada 2 s)
const unsigned long INTERVALO_MS = 5000;

// Activar/desactivar canales de publicación
#define USAR_MQTT 1
#define USAR_HTTP 1

// MQTT: broker público de pruebas (cambiar el topic si quieren uno único)
const char* MQTT_HOST  = "broker.hivemq.com";
const int   MQTT_PORT  = 1883;
const char* MQTT_TOPIC = "esp32/estacion-virtual/davila-suarez/lectura";
const char* MQTT_TOPIC_ESTADO = "esp32/estacion-virtual/davila-suarez/estado";

// HTTP: servicio de pruebas que devuelve (eco) lo que se le envía
const char* HTTP_URL = "http://httpbin.org/post";

const char* ID_DISPOSITIVO = "esp32-estacion-01";
// -----------------------------------------------

DHT dht(DHT_PIN, DHT_TYPE);
WiFiClient wifiClient;
PubSubClient mqtt(wifiClient);
unsigned long ultimaLectura = 0;
unsigned long contador = 0;

void conectarWiFi() {
  Serial.printf("Conectando a Wi-Fi '%s' ", WIFI_SSID);
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASS, 6);  // canal 6 = más rápido en Wokwi
  while (WiFi.status() != WL_CONNECTED) {
    delay(250);
    Serial.print(".");
  }
  Serial.print("\nWi-Fi conectado. IP: ");
  Serial.println(WiFi.localIP());
}

void conectarMQTT() {
  while (!mqtt.connected()) {
    String clientId = String(ID_DISPOSITIVO) + "-" + String(random(0xffff), HEX);
    Serial.printf("Conectando a MQTT %s:%d ... ", MQTT_HOST, MQTT_PORT);
    if (mqtt.connect(clientId.c_str())) {
      Serial.println("OK");
    } else {
      Serial.printf("falló (rc=%d). Reintento en 3 s\n", mqtt.state());
      delay(3000);
    }
  }
}

const char* evaluarEstado(float t) {
  return (t < TEMP_MIN || t > TEMP_MAX) ? "ALERTA" : "NORMAL";
}

void publicarHTTP(const char* payload) {
  HTTPClient http;
  http.begin(HTTP_URL);
  http.addHeader("Content-Type", "application/json");
  int code = http.POST(payload);
  Serial.printf("[HTTP] POST %s -> código %d\n", HTTP_URL, code);
  if (code > 0) {
    String resp = http.getString();
    // httpbin devuelve el JSON enviado dentro del campo "data"
    Serial.println("[HTTP] Respuesta del servidor (resumen):");
    Serial.println(resp.substring(0, 300));
  }
  http.end();
}

void setup() {
  Serial.begin(115200);
  delay(500);
  Serial.println("\n=== Estación virtual de temperatura y humedad ===");
  Serial.printf("Umbrales: min=%.1f °C | max=%.1f °C\n", TEMP_MIN, TEMP_MAX);
  dht.begin();
  conectarWiFi();
#if USAR_MQTT
  mqtt.setServer(MQTT_HOST, MQTT_PORT);
  mqtt.setBufferSize(512);
#endif
}

void loop() {
#if USAR_MQTT
  if (!mqtt.connected()) conectarMQTT();
  mqtt.loop();
#endif

  unsigned long ahora = millis();
  if (ahora - ultimaLectura < INTERVALO_MS) return;
  ultimaLectura = ahora;

  float h = dht.readHumidity();
  float t = dht.readTemperature();
  if (isnan(h) || isnan(t)) {
    Serial.println("Error al leer el DHT22 (revisar conexión)");
    return;
  }

  contador++;
  const char* estado = evaluarEstado(t);

  Serial.println("----------------------------------------");
  Serial.printf("Muestra #%lu | T = %.1f °C | H = %.1f %% | Estado: %s\n",
                contador, t, h, estado);

  JsonDocument doc;
  doc["dispositivo"]  = ID_DISPOSITIVO;
  doc["muestra"]      = contador;
  doc["temperatura"]  = round(t * 10) / 10.0;
  doc["humedad"]      = round(h * 10) / 10.0;
  doc["estado"]       = estado;
  doc["umbral_min"]   = TEMP_MIN;
  doc["umbral_max"]   = TEMP_MAX;
  char payload[300];
  serializeJson(doc, payload, sizeof(payload));

#if USAR_MQTT
  bool ok = mqtt.publish(MQTT_TOPIC, payload);
  mqtt.publish(MQTT_TOPIC_ESTADO, estado);
  Serial.printf("[MQTT] Topic: %s -> %s\n", MQTT_TOPIC, ok ? "enviado" : "ERROR");
  Serial.printf("[MQTT] Payload: %s\n", payload);
#endif
#if USAR_HTTP
  publicarHTTP(payload);
#endif
}
