# ==========================================
# SMART FACTORY - INDUSTRIAL IoT
# V7: SQL-Auslesen und Analyse
# ==========================================

import sqlite3
import pandas as pd


# ==========================================
# Block 1: Verbindung zur SQL-Datenbank
# ==========================================

from pathlib import Path

chemin_base = Path(__file__).resolve().parent.parent / "V6" / "smart_factory.db"

verbindung = sqlite3.connect(chemin_base)

print("=== V7 - SQL-ANALYSE ===")
print("SQL-Datenbank verbunden.")


# ==========================================
# Block 2: Daten aus SQL auslesen
# ==========================================

daten = pd.read_sql_query(
    "SELECT * FROM MQTT_Messungen",
    verbindung
)

print("\n=== DATEN AUS SQL ===")
print(daten.head())


# ==========================================
# Block 3: Anzahl der Messungen
# ==========================================

print("\n=== DATENMENGE ===")
print("Anzahl der Messungen:", len(daten))


# ==========================================
# Block 4: Betriebszustände
# ==========================================

print("\n=== BETRIEBSZUSTÄNDE ===")
print(daten["Betriebszustand"].value_counts())


# ==========================================
# Block 5: Statistische Analyse
# ==========================================

variablen = [
    "Last",
    "Alterungsgrad",
    "Drehzahl",
    "Strom",
    "Temperatur",
    "Vibration",
    "Druck"
]

print("\n=== DURCHSCHNITTSWERTE ===")
print(daten[variablen].mean().round(2))


# ==========================================
# Block 6: Fehlerhafte Messungen
# ==========================================

fehler = daten[daten["Betriebszustand"] == "FEHLER"]

print("\n=== FEHLERMESSUNGEN ===")
print(fehler)


# ==========================================
# Block 7: SQL-Abfrage
# ==========================================

abfrage = """
SELECT *
FROM MQTT_Messungen
WHERE Betriebszustand = 'FEHLER'
"""

fehler_sql = pd.read_sql_query(abfrage, verbindung)

print("\n=== FEHLER ÜBER SQL ===")
print(fehler_sql)


# ==========================================
# Block 8: Datenbank schließen
# ==========================================

verbindung.close()

print("\nSQL-Datenbankverbindung geschlossen.")
print("=== V7 SQL-ANALYSE ABGESCHLOSSEN ===")