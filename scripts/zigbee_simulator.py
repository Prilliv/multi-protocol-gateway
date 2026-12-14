#!/usr/bin/env python3
"""
Zigbee Devices Simulator (emulates coordinator + devices via MQTT)
Simulates mesh network, pairing and device states
"""
import paho.mqtt.client as mqtt
import json
import time
import random
import os
import threading

BROKER = os.getenv("MQTT_BROKER", "mosquitto")
PORT = 1883

client = mqtt.Client(client_id="zigbee-sim")
client.connect(BROKER, PORT, 60)

# Device states
light_state = "OFF"
light_brightness = 50
switch_state = "OFF"
zigbee_temp = 22.5
linkquality = 120
pairing_mode = False

def on_message(client, userdata, msg):
    global light_state, light_brightness, switch_state, pairing_mode
    topic = msg.topic
    payload = msg.payload.decode()
    
    if topic == "zigbee/light/set":
        light_state = payload
        client.publish("zigbee/light/state", light_state, qos=1, retain=True)
        print(f"Zigbee Light set to {light_state}")
    
    elif topic == "zigbee/light/brightness/set":
        try:
            light_brightness = int(payload)
            client.publish("zigbee/light/brightness", str(light_brightness), qos=1, retain=True)
        except:
            pass
    
    elif topic == "zigbee/switch/set":
        switch_state = payload
        client.publish("zigbee/switch/state", switch_state, qos=1, retain=True)
        print(f"Zigbee Switch set to {switch_state}")
    
    elif topic == "zigbee/coordinator/pair":
        pairing_mode = (payload == "ON")
        print(f"Pairing mode: {pairing_mode}")

client.on_message = on_message
client.subscribe("zigbee/+/set")
client.subscribe("zigbee/+/+/set")
client.subscribe("zigbee/coordinator/#")
client.loop_start()

print("Zigbee Simulator started (emulated coordinator)")

# Initial availability
client.publish("zigbee/light/availability", "online", retain=True)
client.publish("zigbee/switch/availability", "online", retain=True)
client.publish("zigbee/temp/availability", "online", retain=True)
client.publish("zigbee/light/state", light_state, retain=True)
client.publish("zigbee/switch/state", switch_state, retain=True)

while True:
    # Simulate temperature drift
    zigbee_temp += random.uniform(-0.2, 0.2)
    zigbee_temp = max(16.0, min(32.0, zigbee_temp))
    
    # Mesh link quality fluctuation
    linkquality = max(50, min(200, linkquality + random.randint(-10, 10)))
    
    # Publish temperature
    client.publish("zigbee/temp/value", json.dumps({
        "temperature": round(zigbee_temp, 1),
        "linkquality": linkquality
    }), qos=1)
    
    client.publish("zigbee/temp/linkquality", json.dumps({"linkquality": linkquality}), qos=0)
    
    print(f"Zigbee → Temp: {zigbee_temp:.1f}°C, LQ: {linkquality}, Light: {light_state}")
    time.sleep(8)
