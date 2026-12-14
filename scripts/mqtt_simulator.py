#!/usr/bin/env python3
"""
MQTT Sensors Simulator
Publishes temperature, humidity and motion data
"""
import paho.mqtt.client as mqtt
import json
import time
import random
import os

BROKER = os.getenv("MQTT_BROKER", "mosquitto")
PORT = 1883

client = mqtt.Client(client_id="mqtt-sensors-sim")
client.connect(BROKER, PORT, 60)
client.loop_start()

print("MQTT Sensors Simulator started")

temp = 21.0
humidity = 45.0
motion = False

while True:
    # Temperature with small random walk
    temp += random.uniform(-0.3, 0.3)
    temp = max(15.0, min(35.0, temp))
    
    # Humidity
    humidity += random.uniform(-1, 1)
    humidity = max(20.0, min(80.0, humidity))
    
    # Motion - random events
    if random.random() < 0.05:
        motion = not motion
    
    # Publish
    client.publish("mqtt/sensors/temp", json.dumps({"value": round(temp, 1)}), qos=1)
    client.publish("mqtt/sensors/temp/battery", json.dumps({"value": random.randint(70, 100)}), qos=0)
    client.publish("mqtt/sensors/humidity", json.dumps({"value": round(humidity, 1)}), qos=1)
    client.publish("mqtt/sensors/motion", "ON" if motion else "OFF", qos=1)
    client.publish("mqtt/sensors/temp/availability", "online", qos=1, retain=True)
    
    print(f"MQTT → Temp: {temp:.1f}°C, Hum: {humidity:.1f}%, Motion: {motion}")
    time.sleep(5)
