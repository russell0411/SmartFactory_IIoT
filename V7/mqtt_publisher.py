# ==========================================
# SMART FACTORY - INDUSTRIAL IoT
# V7: MQTT
# Block 6: Mehrere Sensordaten
# ==========================================

import paho.mqtt.client as mqtt

print("=== MQTT PUBLISHER - SENSORDATEN ===")

# MQTT-Broker
broker = "localhost"
port = 1883

# MQTT-Client erstellen
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)

# Verbindung zum Broker
client.connect(broker, port)

print("Verbindung zum MQTT-Broker erfolgreich.")

# Sensordaten
temperatur = 78.4
vibration = 3.2
strom = 10.8
drehzahl = 1485
druck = 4.7

# Sensordaten über MQTT senden
client.publish("maschine/1/temperatur", temperatur)
client.publish("maschine/1/vibration", vibration)
client.publish("maschine/1/strom", strom)
client.publish("maschine/1/drehzahl", drehzahl)
client.publish("maschine/1/druck", druck)

print("\n=== SENSORDATEN GESENDET ===")
print("Temperatur:", temperatur, "°C")
print("Vibration:", vibration, "mm/s")
print("Strom:", strom, "A")
print("Drehzahl:", drehzahl, "U/min")
print("Druck:", druck, "bar")

# Verbindung beenden
client.disconnect()

print("\nVerbindung beendet.")