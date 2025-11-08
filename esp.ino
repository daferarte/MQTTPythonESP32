#include <WiFi.h>
#include <PubSubClient.h>

const char* ssid = "TuSSID";
const char* password = "TuClaveWiFi";

const char* mqtt_server = "broker.hivemq.com"; // o tu Mosquitto local
const int mqtt_port = 1883;

WiFiClient espClient;
PubSubClient client(espClient);

void callback(char* topic, byte* payload, unsigned int length) {
  Serial.print("Mensaje recibido en topic: ");
  Serial.println(topic);
  String msg;
  for (int i = 0; i < length; i++) {
    msg += (char)payload[i];
  }
  Serial.println("Contenido: " + msg);
}

void reconnect() {
  while (!client.connected()) {
    Serial.print("Intentando conexión MQTT...");
    if (client.connect("ESP32_Demo")) {
      Serial.println("Conectado!");
      client.subscribe("server/ack");
    } else {
      Serial.print("Error, rc=");
      Serial.print(client.state());
      delay(5000);
    }
  }
}

void setup() {
  Serial.begin(115200);
  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nWiFi conectado");

  client.setServer(mqtt_server, mqtt_port);
  client.setCallback(callback);
}

void loop() {
  if (!client.connected()) reconnect();
  client.loop();

  String payload = "{\"temperatura\": 25.7}";
  client.publish("sensor/temp", payload.c_str());
  delay(5000);
}
