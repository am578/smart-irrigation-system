#include <WiFi.h>
#include <HTTPClient.h>
#include <WiFiClientSecure.h>

const char* WIFI_SSID = "D-Link";
const char* WIFI_PASS = "(=souvent.%)+816_/";

const char* DB_URL = "https://smart-irrigation-25dcb-default-rtdb.europe-west1.firebasedatabase.app";

const int SOIL_PIN = 4;

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);

  WiFi.begin(WIFI_SSID, WIFI_PASS);
  Serial.print("Connecting");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println();
  Serial.println("WiFi connected");

  configTime(0, 0, "pool.ntp.org");
}

void loop() {
  long sum = 0;
  for (int i = 0; i < 50; i++) {
    sum += analogRead(SOIL_PIN);
    delay(10);
  }
  int raw = sum / 50;

  time_t now = time(nullptr);

  if (WiFi.status() == WL_CONNECTED) {
    WiFiClientSecure client;
    client.setInsecure();
    HTTPClient http;

    String url = String(DB_URL) + "/readings.json";
    http.begin(client, url);
    http.addHeader("Content-Type", "application/json");

    String body = "{\"raw\":" + String(raw) + ",\"ts\":" + String((long)now) + "}";
    int code = http.POST(body);

    Serial.print("raw=");
    Serial.print(raw);
    Serial.print("  HTTP=");
    Serial.println(code);

    http.end();
  }

  delay(10000);
}