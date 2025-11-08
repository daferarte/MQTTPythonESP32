from fastapi import FastAPI
import paho.mqtt.client as mqtt
import json

# ============================================================
# 🚀 Configuración base
# ============================================================
app = FastAPI(title="API MQTT con FastAPI y ESP32")

# Puedes usar un broker público o local
broker = "broker.hivemq.com"   # Cambia por tu IP local si usas Mosquitto
port = 1883

# Topics MQTT
topic_sub = "sensor/temp"      # Donde el ESP32 publica
topic_pub = "server/ack"       # Donde la API responde

# ============================================================
# 🧩 Configuración del cliente MQTT
# ============================================================
client = mqtt.Client()

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("✅ Conectado al broker MQTT:", broker)
        client.subscribe(topic_sub)
        print(f"📡 Suscrito al topic: {topic_sub}")
    else:
        print("❌ Error al conectar al broker MQTT. Código:", rc)

def on_message(client, userdata, msg):
    print(f"\n📩 Mensaje recibido en topic '{msg.topic}': {msg.payload.decode()}")

    try:
        # Intentar decodificar JSON
        data = json.loads(msg.payload.decode())

        if "temperatura" in data:
            print(f"🌡️  Temperatura recibida: {data['temperatura']} °C")
        else:
            print("⚠️  El JSON no contiene la clave 'temperatura'.")
        
    except json.JSONDecodeError:
        # Si no es JSON, solo mostrar texto
        print("💬 Mensaje recibido no es JSON, probablemente un ACK o texto simple.")
        print("Contenido:", msg.payload.decode())

    # Publicar respuesta al ESP32
    client.publish(topic_pub, "ACK recibido correctamente")
    print(f"📤 Enviado ACK al topic '{topic_pub}'")

# Asignar callbacks
client.on_connect = on_connect
client.on_message = on_message

# Conectarse y comenzar el loop en un hilo
client.connect(broker, port, 60)
client.loop_start()

# ============================================================
# 🌐 Endpoints FastAPI
# ============================================================
@app.get("/")
def root():
    return {
        "status": "API funcionando correctamente 🚀",
        "broker": broker,
        "topics": {
            "publica": topic_sub,
            "responde": topic_pub
        }
    }

@app.post("/send")
def send_message(data: dict):
    """
    Envía un mensaje manual al topic del ESP32 (útil para pruebas)
    Ejemplo JSON:
    {
      "mensaje": "Encender LED"
    }
    """
    payload = json.dumps(data)
    client.publish(topic_pub, payload)
    return {"status": "Mensaje enviado", "payload": data}
