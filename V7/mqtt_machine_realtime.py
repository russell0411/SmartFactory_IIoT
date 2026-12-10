import argparse
import random
import json
import time
from datetime import datetime, timedelta
import paho.mqtt.client as mqtt


# ==========================================
# SMART FACTORY - MQTT MACHINE REALTIME
# V7 - REALISTISCHE MASCHINENSIMULATION
# ==========================================

broker = "localhost"
port = 1883

# Beispiel: python mqtt_machine_realtime.py --maschine P-002 --seed 2
parser = argparse.ArgumentParser()
parser.add_argument("--maschine", default="P-001")
parser.add_argument("--seed", type=int, default=None)
parser.add_argument(
    "--verschleiss", type=float, default=0.001,
    help="Zunahme des Alterungsgrads pro Messung (0.001 = 0,1 %%)"
)
parser.add_argument("--messungen", type=int, default=0, help="0 = endlos")
parser.add_argument("--tempo", type=float, default=1.0, help="Messungen pro Sekunde")
args = parser.parse_args()

random.seed(args.seed)
topic = f"maschine/{args.maschine}/messung"
startzeit = datetime.now()
lauf = startzeit.isoformat(timespec="microseconds")


# ==========================================
# MQTT VERBINDUNG
# ==========================================

mqtt_client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
mqtt_client.connect(broker, port)
mqtt_client.loop_start()

print("=== SMART FACTORY - MQTT MACHINE ===")
print("Verbindung zum MQTT-Broker erfolgreich.")
print("Simulation gestartet.")
print("Strg + C zum Beenden.\n")


# ==========================================
# STARTWERTE
# ==========================================

temperatur = 76.0
vibration = 2.8
strom = 10.0
drehzahl = 1475.0
druck = 4.7

messung = 0
alterungsgrad = 0.0


# ==========================================
# SIMULATION
# ==========================================

try:

    while args.messungen == 0 or messung < args.messungen:

        messung += 1
        # Verschleiß endet bei 100 %
        alterungsgrad = min(1.0, alterungsgrad + args.verschleiss)

        # Bei Tempo 1 entspricht das der Echtzeit
        zeit = startzeit + timedelta(seconds=messung)


        # ==========================================
        # BETRIEBSZUSTAND
        # ==========================================

        if messung < 60:

            betriebszustand = "NORMALBETRIEB"

        elif messung < 100:

            betriebszustand = "BELASTET"

        elif messung < 130:

            betriebszustand = "FEHLER"

        else:

            betriebszustand = "NORMALBETRIEB"


        # ==========================================
        # LAST
        # ==========================================

        if betriebszustand == "NORMALBETRIEB":

            last = random.uniform(0.60, 0.75)

        elif betriebszustand == "BELASTET":

            last = random.uniform(0.80, 0.90)

        else:

            last = random.uniform(0.90, 1.00)


        # ==========================================
        # ZIELWERTE DER MASCHINE
        # ==========================================

        if betriebszustand == "NORMALBETRIEB":

            ziel_temperatur = 76.0
            ziel_vibration = 2.8
            ziel_strom = 10.5
            ziel_drehzahl = 1475.0
            ziel_druck = 4.7

        elif betriebszustand == "BELASTET":

            ziel_temperatur = 82.0
            ziel_vibration = 3.4
            ziel_strom = 11.5
            ziel_drehzahl = 1450.0
            ziel_druck = 4.6

        else:

            ziel_temperatur = 105.0
            ziel_vibration = 7.0
            ziel_strom = 15.0
            ziel_drehzahl = 1250.0
            ziel_druck = 4.1


        # ==========================================
        # MASCHINENDYNAMIK
        # ==========================================

        temperatur += (
            ziel_temperatur - temperatur
        ) * 0.08

        temperatur += random.uniform(-0.15, 0.15)


        vibration += (
            ziel_vibration - vibration
        ) * 0.15

        vibration += random.uniform(-0.05, 0.05)


        strom += (
            ziel_strom - strom
        ) * 0.15

        strom += random.uniform(-0.10, 0.10)


        drehzahl += (
            ziel_drehzahl - drehzahl
        ) * 0.20

        drehzahl += random.uniform(-3, 3)


        druck += (
            ziel_druck - druck
        ) * 0.20

        druck += random.uniform(-0.03, 0.03)


        # ==========================================
        # ALTERUNG
        # ==========================================

        temperatur += alterungsgrad * 2.0
        vibration += alterungsgrad * 0.3
        strom += alterungsgrad * 0.5


        # ==========================================
        # DATENPAKET
        # ==========================================

        daten = {
            "Maschine": args.maschine,
            "Lauf": lauf,

            "Zeit": zeit.isoformat(),

            "Messung": messung,

            "Betriebszustand": betriebszustand,

            "Last": round(last * 100, 1),

            "Alterungsgrad": round(alterungsgrad, 3),

            "Drehzahl": round(drehzahl, 2),

            "Strom": round(strom, 2),

            "Temperatur": round(temperatur, 2),

            "Vibration": round(vibration, 2),

            "Druck": round(druck, 2)

        }


        # ==========================================
        # MQTT SENDEN
        # ==========================================

        # qos=1: der Broker bestätigt jede Nachricht
        mqtt_client.publish(
            topic,
            json.dumps(daten),
            qos=1
        ).wait_for_publish(10)


        # ==========================================
        # TERMINAL-AUSGABE
        # ==========================================

        print(

            f"{zeit.strftime('%H:%M:%S')} | "

            f"Messung {messung:05d} | "

            f"{betriebszustand:15} | "

            f"Temp: {temperatur:6.2f} °C | "

            f"Vibration: {vibration:5.2f} mm/s | "

            f"Strom: {strom:5.2f} A | "

            f"Drehzahl: {drehzahl:7.2f} U/min | "

            f"Druck: {druck:4.2f} bar"

        )


        time.sleep(1 / args.tempo)


# ==========================================
# BEENDEN
# ==========================================

except KeyboardInterrupt:
    print("\n\nSimulation beendet.")

finally:
    mqtt_client.loop_stop()
    mqtt_client.disconnect()
    print("MQTT-Verbindung geschlossen.")
