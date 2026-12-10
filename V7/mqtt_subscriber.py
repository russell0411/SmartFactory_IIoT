# ==========================================
# SMART FACTORY - INDUSTRIAL IoT
# V7: MQTT
# Block 5: MQTT Subscriber
# ==========================================

import paho.mqtt.client as mqtt

print("=== MQTT SUBSCRIBER ===")


# Nachricht empfangen
def nachricht_empfangen(client, userdata, msg):

    print("\n=== NEUE MQTT-NACHRICHT ===")
    print("Topic:", msg.topic)
    print("Nachricht:", msg.payload.decode())


# MQTT-Client erstellen
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)

# Callback registrieren
client.on_message = nachricht_empfangen

# Verbindung zum Broker
client.connect("localhost", 1883)

print("Mit MQTT-Broker verbunden.")

# Topic abonnieren
client.subscribe("maschine/1/temperatur")
client.subscribe("maschine/1/vibration")
client.subscribe("maschine/1/strom")
client.subscribe("maschine/1/drehzahl")
client.subscribe("maschine/1/druck")

print("Topics abonniert:")
print("- maschine/1/temperatur")
print("- maschine/1/vibration")
print("- maschine/1/strom")
print("- maschine/1/drehzahl")
print("- maschine/1/druck")


# Nachrichten dauerhaft empfangen
client.loop_forever()