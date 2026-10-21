# ==========================================
# SMART FACTORY - INDUSTRIAL IoT
# V7: V3.1 + MQTT
# ==========================================

import random
import json
from datetime import datetime, timedelta

import pandas as pd
import matplotlib.pyplot as plt
import paho.mqtt.client as mqtt


# ==========================================
# Block 1: MQTT-Verbindung
# ==========================================

broker = "localhost"
port = 1883

mqtt_client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
mqtt_client.connect(broker, port)

print("=== V3.1 + MQTT ===")
print("Verbindung zum MQTT-Broker erfolgreich.")


# ==========================================
# Block 2: Grundmodell der Maschine
# ==========================================

grund_drehzahl = 1500          # U/min
grund_temperatur = 65.0        # °C
grund_strom = 10.5              # A
grund_vibration = 2.0           # mm/s
grund_druck = 5.0               # bar

startzeit = datetime.now()

messdaten = []

print("Maschine: Elektromotor + Pumpe")


# ==========================================
# Block 3: Zeitabhängige Simulation
# ==========================================

simulationsdauer = 100

for messung in range(simulationsdauer):

    # ======================================
    # Zeitstempel
    # ======================================

    zeit = startzeit + timedelta(seconds=messung)

    # Alterungsgrad: 0 % → 100 %
    alterungsgrad = messung / (simulationsdauer - 1)


    # ======================================
    # Betriebszustand
    # ======================================

    if alterungsgrad < 0.50:

        betriebszustand = random.choices(
            ["NORMALBETRIEB", "BELASTET"],
            weights=[80, 20]
        )[0]

    else:

        betriebszustand = random.choices(
            ["NORMALBETRIEB", "BELASTET", "FEHLER"],
            weights=[65, 25, 10]
        )[0]


    # ======================================
    # Last
    # ======================================

    if betriebszustand == "NORMALBETRIEB":

        last = random.uniform(0.55, 0.70)

    elif betriebszustand == "BELASTET":

        last = random.uniform(0.75, 0.90)

    else:

        last = random.uniform(0.90, 1.00)


    # ======================================
    # Sensorwerte abhängig von der Last
    # ======================================

    drehzahl = grund_drehzahl * (0.95 + 0.05 * last)

    strom = grund_strom * (0.5 + 0.5 * last)

    temperatur = grund_temperatur + 15 * last

    druck = grund_druck * (0.8 + 0.2 * last)


    # ======================================
    # Alterung der Maschine
    # ======================================

    temperatur += 10 * alterungsgrad

    strom += 2 * alterungsgrad

    vibration = grund_vibration + 2 * alterungsgrad


    # ======================================
    # Sensorrauschen
    # ======================================

    temperatur += random.uniform(-0.5, 0.5)

    strom += random.uniform(-0.2, 0.2)

    vibration += random.uniform(-0.1, 0.1)

    drehzahl += random.uniform(-5, 5)

    druck += random.uniform(-0.05, 0.05)


    # ======================================
    # Fehlerverhalten
    # ======================================

    if betriebszustand == "FEHLER":

        vibration += random.uniform(2.0, 4.0)

        temperatur += random.uniform(5.0, 10.0)

        strom += random.uniform(2.0, 4.0)

        drehzahl -= random.uniform(100.0, 300.0)

        druck -= random.uniform(0.2, 0.5)


    # ======================================
    # MQTT: Komplette Messung vorbereiten
    # ======================================

    daten_mqtt = {
        "Zeit": zeit.isoformat(),
        "Messung": messung + 1,
        "Betriebszustand": betriebszustand,
        "Last": round(last * 100, 1),
        "Alterungsgrad": round(alterungsgrad * 100, 1),
        "Drehzahl": round(drehzahl, 2),
        "Strom": round(strom, 2),
        "Temperatur": round(temperatur, 2),
        "Vibration": round(vibration, 2),
        "Druck": round(druck, 2)
    }


    # ======================================
    # MQTT: Komplette Messung senden
    # ======================================

    mqtt_client.publish(
        "maschine/1/messung",
        json.dumps(daten_mqtt)
    )


    # ======================================
    # Messdaten lokal speichern
    # ======================================

    messdaten.append({
        "Zeit": zeit,
        "Messung": messung + 1,
        "Betriebszustand": betriebszustand,
        "Last": round(last * 100, 1),
        "Alterungsgrad": round(alterungsgrad * 100, 1),
        "Drehzahl": round(drehzahl, 2),
        "Strom": round(strom, 2),
        "Temperatur": round(temperatur, 2),
        "Vibration": round(vibration, 2),
        "Druck": round(druck, 2)
    })


    # ======================================
    # Ausgabe
    # ======================================

    print(
        "Messung:", messung + 1,
        "| Zustand:", betriebszustand,
        "| Temperatur:", round(temperatur, 2), "°C",
        "| Vibration:", round(vibration, 2), "mm/s"
    )


# ==========================================
# Block 4: MQTT-Verbindung beenden
# ==========================================

mqtt_client.disconnect()

print("\nMQTT-Verbindung beendet.")


# ==========================================
# Block 5: Pandas DataFrame
# ==========================================

daten = pd.DataFrame(messdaten)

print("\n=== SIMULATION ABGESCHLOSSEN ===")
print("Anzahl der Messungen:", len(daten))


# ==========================================
# Block 6: Datensatz anzeigen
# ==========================================

print("\n=== DATENSATZ ===")
print(daten.head())

print("\n=== DATENINFORMATIONEN ===")
daten.info()


# ==========================================
# Block 7: Statistische Analyse
# ==========================================

print("\n=== STATISTISCHE ANALYSE ===")

variablen = [
    "Last",
    "Alterungsgrad",
    "Drehzahl",
    "Strom",
    "Temperatur",
    "Vibration",
    "Druck"
]

print("\nDurchschnittswerte:")
print(daten[variablen].mean().round(2))

print("\nMinimalwerte:")
print(daten[variablen].min().round(2))

print("\nMaximalwerte:")
print(daten[variablen].max().round(2))

print("\nStandardabweichung:")
print(daten[variablen].std().round(2))


# ==========================================
# Block 8: Korrelationsanalyse
# ==========================================

print("\n=== KORRELATIONSANALYSE ===")

korrelationen = daten.corr(numeric_only=True)

print(korrelationen.round(2))


# ==========================================
# Block 9: Visualisierung
# ==========================================

# Figure 1: Last

plt.figure(1, figsize=(10, 5))
plt.plot(daten["Messung"], daten["Last"])
plt.xlabel("Messung")
plt.ylabel("Last [%]")
plt.title("Maschinenlast")
plt.grid()


# Figure 2: Alterungsgrad

plt.figure(2, figsize=(10, 5))
plt.plot(daten["Messung"], daten["Alterungsgrad"])
plt.xlabel("Messung")
plt.ylabel("Alterungsgrad [%]")
plt.title("Alterung der Maschine")
plt.grid()


# Figure 3: Drehzahl

plt.figure(3, figsize=(10, 5))
plt.plot(daten["Messung"], daten["Drehzahl"])
plt.xlabel("Messung")
plt.ylabel("Drehzahl [U/min]")
plt.title("Drehzahlverlauf")
plt.grid()


# Figure 4: Strom

plt.figure(4, figsize=(10, 5))
plt.plot(daten["Messung"], daten["Strom"])
plt.xlabel("Messung")
plt.ylabel("Strom [A]")
plt.title("Stromverlauf")
plt.grid()


# Figure 5: Temperatur

plt.figure(5, figsize=(10, 5))
plt.plot(daten["Messung"], daten["Temperatur"])
plt.xlabel("Messung")
plt.ylabel("Temperatur [°C]")
plt.title("Temperaturverlauf")
plt.grid()


# Figure 6: Vibration

plt.figure(6, figsize=(10, 5))
plt.plot(daten["Messung"], daten["Vibration"])
plt.xlabel("Messung")
plt.ylabel("Vibration [mm/s]")
plt.title("Vibrationsverlauf")
plt.grid()


# Figure 7: Druck

plt.figure(7, figsize=(10, 5))
plt.plot(daten["Messung"], daten["Druck"])
plt.xlabel("Messung")
plt.ylabel("Druck [bar]")
plt.title("Druckverlauf")
plt.grid()


# Alle Figures gleichzeitig anzeigen

plt.show()