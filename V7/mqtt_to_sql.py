# ==========================================
# SMART FACTORY - INDUSTRIAL IoT
# V7: MQTT → SQL
# ==========================================

import paho.mqtt.client as mqtt
import sqlite3
import json


# ==========================================
# Block 1: Start
# ==========================================

print("=== V7 - MQTT → SQL ===")


# ==========================================
# Block 2: SQL-Datenbank
# ==========================================

from pathlib import Path

chemin_base = Path(__file__).resolve().parent.parent / "V6" / "smart_factory.db"

verbindung = sqlite3.connect(chemin_base)

cursor = verbindung.cursor()

# ==========================================
# Block 3: SQL-Tabelle erstellen
# ==========================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS MQTT_Messungen (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    Zeit TEXT,

    Messung INTEGER,

    Betriebszustand TEXT,

    Last REAL,

    Alterungsgrad REAL,

    Drehzahl REAL,

    Strom REAL,

    Temperatur REAL,

    Vibration REAL,

    Druck REAL

)
""")

# Ältere Datenbanken um Maschine und Lauf ergänzen. Nichts wird gelöscht.
spalten = [z[1] for z in cursor.execute("PRAGMA table_info(MQTT_Messungen)")]

if "Maschine" not in spalten:
    cursor.execute("ALTER TABLE MQTT_Messungen ADD COLUMN Maschine TEXT DEFAULT 'P-001'")

if "Lauf" not in spalten:
    cursor.execute("ALTER TABLE MQTT_Messungen ADD COLUMN Lauf TEXT DEFAULT ''")

verbindung.commit()

print("SQL-Datenbank verbunden.")
print("Tabelle 'MQTT_Messungen' bereit.")

# ==========================================
# Block 4: MQTT-Nachricht empfangen
# ==========================================

def nachricht_empfangen(client, userdata, msg):

    # MQTT-Payload in Text umwandeln
    nachricht = msg.payload.decode()

    # JSON in Python-Dictionary umwandeln
    daten = json.loads(nachricht)


    print("\n=== MQTT-MESSUNG EMPFANGEN ===")

    print("Messung:", daten["Messung"])

    print(
        "Betriebszustand:",
        daten["Betriebszustand"]
    )

    print(
        "Temperatur:",
        daten["Temperatur"],
        "°C"
    )

    print(
        "Vibration:",
        daten["Vibration"],
        "mm/s"
    )

    print(
        "Strom:",
        daten["Strom"],
        "A"
    )

    print(
        "Drehzahl:",
        daten["Drehzahl"],
        "U/min"
    )

    print(
        "Druck:",
        daten["Druck"],
        "bar"
    )


    # ======================================
    # Block 5: Daten in SQL speichern
    # ======================================

    cursor.execute("""
    INSERT INTO MQTT_Messungen
    (
        Zeit,
        Messung,
        Betriebszustand,
        Last,
        Alterungsgrad,
        Drehzahl,
        Strom,
        Temperatur,
        Vibration,
        Druck,
        Maschine,
        Lauf
    )

    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)

    """, (

        daten["Zeit"],

        daten["Messung"],

        daten["Betriebszustand"],

        daten["Last"],

        daten["Alterungsgrad"],

        daten["Drehzahl"],

        daten["Strom"],

        daten["Temperatur"],

        daten["Vibration"],

        daten["Druck"],
        daten.get("Maschine", "P-001"),
        daten.get("Lauf", "")
    ))


    # Änderungen speichern
    verbindung.commit()


    print("→ Messung erfolgreich in SQL gespeichert.")


# ==========================================
# Block 6: MQTT-Client
# ==========================================

client = mqtt.Client(
    mqtt.CallbackAPIVersion.VERSION2
)

client.on_message = nachricht_empfangen


# ==========================================
# Block 7: Verbindung zum MQTT-Broker
# ==========================================

client.connect(
    "localhost",
    1883
)

print("\nMit MQTT-Broker verbunden.")


# ==========================================
# Block 8: Topic abonnieren
# ==========================================

client.subscribe(
    "maschine/+/messung",
    qos=1
)

print("\nTopic abonniert:")

print(
    "maschine/+/messung"
)


# ==========================================
# Block 9: Warten auf Daten
# ==========================================

print("\nWarte auf Maschinendaten...")

print(
    "Starte jetzt mqtt_machine_realtime.py.\n"
)


# ==========================================
# Block 10: MQTT-Endlosschleife
# ==========================================

client.loop_forever()