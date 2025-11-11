import json
import mysql.connector
import paho.mqtt.client as mqtt
from datetime import datetime

# === Konfigurasi Database ===
db_conf = {
    'host': '127.0.0.1',
    'user': 'root',
    'password': '',
    'database': 'iot_hidroponik',
    'autocommit': True
}

# === Konfigurasi MQTT ===
MQTT_BROKER = "broker.mqttdashboard.com"
TOPIC = "iot/sensor"

def on_connect(client, userdata, flags, rc):
    print("✅ Terhubung ke broker MQTT")
    client.subscribe(TOPIC)

def on_message(client, userdata, msg):
    try:
        payload = msg.payload.decode()
        data = json.loads(payload)
        suhu = float(data.get("suhu", 0))
        humidity = float(data.get("humidity", 0))
        lux = float(data.get("lux", 0))

        conn = mysql.connector.connect(**db_conf)
        cur = conn.cursor()
        sql = "INSERT INTO data_sensor (suhu, humidity, lux, timestamp) VALUES (%s, %s, %s, %s)"
        cur.execute(sql, (suhu, humidity, lux, datetime.now()))
        cur.close()
        conn.close()

        print(f"💾 Data disimpan: Suhu={suhu}°C, Kelembapan={humidity}%, Lux={lux}")
    except Exception as e:
        print("❌ Error:", e)

# === MQTT Client (versi stabil klasik) ===
client = mqtt.Client("bridge-subscriber")
client.on_connect = on_connect
client.on_message = on_message
client.connect(MQTT_BROKER, 1883, 60)
client.loop_forever()