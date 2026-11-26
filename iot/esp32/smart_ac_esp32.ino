/*
 * ======================================================================================
 * Smart Air-Conditioner Energy Optimization - ESP32 Firmware
 * ======================================================================================
 * Project: IoT & Deep Neural Network (DNN) AC Energy Optimization
 * Target Microcontroller: ESP32 Development Board (ESP-WROOM-32)
 *
 * HARDWARE SENSORS & PIN CONFIGURATION:
 * 1. DHT22 Temperature & Humidity Sensor:
 *    - VCC -> 3.3V / 5V
 *    - GND -> GND
 *    - DATA -> GPIO 4 (10k Pull-up resistor to VCC recommended)
 *
 * 2. PIR Motion Sensor (Occupancy):
 *    - VCC -> 5V
 *    - GND -> GND
 *    - OUT -> GPIO 15
 *
 * 3. PZEM-004T AC Power & Energy Sensor (via Hardware Serial2):
 *    - VCC -> 5V
 *    - GND -> GND
 *    - TX  -> GPIO 16 (ESP32 RX2)
 *    - RX  -> GPIO 17 (ESP32 TX2)
 *
 * REQUIRED ARDUINO LIBRARIES:
 * - WiFi.h (Built-in ESP32 core)
 * - HTTPClient.h (Built-in ESP32 core)
 * - ArduinoJson.h (by Benoit Blanchon - install via Library Manager)
 * - DHT sensor library (by Adafruit)
 * - PZEM004Tv30 (by Jakub Mandel)
 * ======================================================================================
 */

#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>
#include "DHT.h"
#include <PZEM004Tv30.h>

// ======================================================================================
// CONFIGURATION PARAMETERS (Update before flashing!)
// ======================================================================================
const char* WIFI_SSID     = "YOUR_WIFI_SSID";
const char* WIFI_PASSWORD = "YOUR_WIFI_PASSWORD";

// Server Endpoint (Replace with your Laptop/Server local IP address)
const char* BACKEND_API_URL = "http://192.168.1.100:8000/api/sensor/data";

// Sensor Pin Definitions
#define DHTPIN 4
#define DHTTYPE DHT22
#define PIRPIN 15

// Hardware Serial 2 for PZEM-004T Power Sensor
#define PZEM_RX_PIN 16
#define PZEM_TX_PIN 17

// ======================================================================================
// GLOBAL OBJECTS & VARIABLES
// ======================================================================================
DHT dht(DHTPIN, DHTTYPE);
PZEM004Tv30 pzem(Serial2, PZEM_RX_PIN, PZEM_TX_PIN);

// Global AC state variables (can be dynamically altered via backend commands)
float current_ac_setpoint = 23.0; // Default AC setpoint in °C
int current_ac_mode = 0;          // 0: Cool mode
int current_fan_speed = 2;        // 2: Medium speed
unsigned long startTime = 0;

void setup() {
  Serial.begin(115200);
  delay(1000);
  
  Serial.println("\n==================================================");
  Serial.println("  Smart AC Energy Optimization - ESP32 Node Booting  ");
  Serial.println("==================================================");

  // Initialize Pins & Sensors
  pinMode(PIRPIN, INPUT);
  dht.begin();
  
  // Initialize WiFi connection
  connectToWiFi();
  
  startTime = millis();
}

void loop() {
  // Check WiFi Connection
  if (WiFi.status() != WL_CONNECTED) {
    connectToWiFi();
  }

  // 1. Read DHT22 Temperature & Humidity
  float room_temp = dht.readTemperature();
  float room_humidity = dht.readHumidity();

  // Check if DHT read failed
  if (isnan(room_temp) || isnan(room_humidity)) {
    Serial.println("[ERROR] Failed to read from DHT sensor! Retrying...");
    delay(2000);
    return;
  }

  // 2. Read PIR Occupancy Sensor
  int pirState = digitalRead(PIRPIN);
  int occupancy_count = (pirState == HIGH) ? 2 : 0; // Simple binary count / motion logic

  // 3. Read Power Sensor (PZEM-004T)
  float power_kw = pzem.power(); // Read power in Watts or kW
  if (isnan(power_kw) || power_kw <= 0) {
    // Fallback baseline estimate if PZEM hardware is offline
    power_kw = 1.45 + (room_temp - current_ac_setpoint) * 0.15;
  } else {
    power_kw = power_kw / 1000.0; // Convert Watts to kW
  }

  // Calculate AC runtime in minutes
  float ac_runtime = (millis() - startTime) / 60000.0;

  // Assume ambient outdoor conditions (or fetch from optional secondary outdoor sensor)
  float outside_temp = 32.5;
  float outside_hum = 65.0;

  Serial.println("\n--- Telemetry Reading ---");
  Serial.printf("Room Temp : %.2f °C | Humidity: %.2f %%\n", room_temp, room_humidity);
  Serial.printf("Occupancy : %d people | AC Setpoint: %.1f °C\n", occupancy_count, current_ac_setpoint);
  Serial.printf("AC Power  : %.2f kW | Runtime: %.1f mins\n", power_kw, ac_runtime);

  // 4. Construct JSON Payload using ArduinoJson
  StaticJsonDocument<300> doc;
  doc["room_temperature"]   = room_temp;
  doc["room_humidity"]      = room_humidity;
  doc["outside_temperature"] = outside_temp;
  doc["outside_humidity"]   = outside_hum;
  doc["occupancy"]          = occupancy_count;
  doc["ac_setpoint"]        = current_ac_setpoint;
  doc["ac_mode"]            = current_ac_mode;
  doc["fan_speed"]          = current_fan_speed;
  doc["power_consumption"]  = power_kw;
  doc["ac_runtime"]         = ac_runtime;
  doc["source"]             = "esp32";

  String jsonString;
  serializeJson(doc, jsonString);

  // 5. Send HTTP POST request to FastAPI Backend
  HTTPClient http;
  http.begin(BACKEND_API_URL);
  http.addHeader("Content-Type", "application/json");

  int httpResponseCode = http.POST(jsonString);

  if (httpResponseCode > 0) {
    String response = http.getString();
    Serial.printf("[HTTP] POST Success Code: %d\n", httpResponseCode);
    Serial.println("[HTTP] Server Response: " + response);
    
    // Parse response for recommended setpoint if available
    StaticJsonDocument<512> responseDoc;
    DeserializationError error = deserializeJson(responseDoc, response);
    if (!error) {
      float recommended = responseDoc["data"]["recommendation"]["recommended_setpoint"];
      if (recommended > 0) {
        Serial.printf("[OPTIMIZATION] DNN Recommended Setpoint: %.1f °C\n", recommended);
        // Optional: Trigger IR transmitter signal to adjust AC thermostat setpoint!
      }
    }
  } else {
    Serial.printf("[HTTP] POST Failed, Error Code: %s\n", http.errorToString(httpResponseCode).c_str());
  }

  http.end();

  // Send reading every 5 seconds
  delay(5000);
}

void connectToWiFi() {
  Serial.print("[WiFi] Connecting to network ");
  Serial.println(WIFI_SSID);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);

  int attempts = 0;
  while (WiFi.status() != WL_CONNECTED && attempts < 20) {
    delay(500);
    Serial.print(".");
    attempts++;
  }

  if (WiFi.status() == WL_CONNECTED) {
    Serial.println("\n[WiFi] Connected! IP Address: ");
    Serial.println(WiFi.localIP());
  } else {
    Serial.println("\n[WiFi] Connection Failed! Retrying in loop...");
  }
}
