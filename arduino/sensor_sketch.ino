/*
 * Smart IoT Sensor Dashboard - Arduino Sketch
 * Reads temperature, humidity, and light intensity from sensors
 * Sends data over Serial to Python backend every 2 seconds
 *
 * Hardware:
 *   - DHT11/DHT22 for Temperature & Humidity (Pin 2)
 *   - LDR (Photoresistor) for Light (Analog Pin A0)
 *
 * Serial Output Format (JSON):
 *   {"temperature": 25.4, "humidity": 60.2, "light": 512, "timestamp": <millis>}
 */

#include <DHT.h>

#define DHTPIN 2
#define DHTTYPE DHT11
#define LDR_PIN A0
#define LED_PIN 13    // On-board LED blinks on each transmission

DHT dht(DHTPIN, DHTTYPE);

unsigned long lastSend = 0;
const unsigned long INTERVAL = 2000; // 2 seconds

void setup() {
  Serial.begin(9600);
  dht.begin();
  pinMode(LED_PIN, OUTPUT);
  Serial.println("Arduino IoT Sensor Ready");
}

void loop() {
  unsigned long now = millis();
  if (now - lastSend >= INTERVAL) {
    lastSend = now;

    float temperature = dht.readTemperature();
    float humidity    = dht.readHumidity();
    int   light       = analogRead(LDR_PIN);

    // Check if DHT reading failed
    if (isnan(temperature) || isnan(humidity)) {
      Serial.println("{\"error\": \"DHT sensor read failed\"}");
      return;
    }

    // Blink LED to indicate transmission
    digitalWrite(LED_PIN, HIGH);
    delay(100);
    digitalWrite(LED_PIN, LOW);

    // Output JSON-formatted data
    Serial.print("{");
    Serial.print("\"temperature\": "); Serial.print(temperature, 1); Serial.print(", ");
    Serial.print("\"humidity\": ");    Serial.print(humidity, 1);    Serial.print(", ");
    Serial.print("\"light\": ");       Serial.print(light);           Serial.print(", ");
    Serial.print("\"uptime_ms\": ");   Serial.print(now);
    Serial.println("}");
  }
}
