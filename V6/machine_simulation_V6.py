#===========================================
# SMART FACTORY - MASCHINENSIMULATION 
# V6: SQL-DATENBANK
#===========================================

import sqlite3
from pathlib import Path

# Pfade relativ zu diesem Skript, unabhängig vom Startordner
ordner = Path(__file__).resolve().parent
db_pfad = ordner / "smart_factory.db"

# Verbindung zur SQL-Datenbank herstellen
verbindung = sqlite3.connect(db_pfad)

print("=== V6  -  SQL-Datenbank ===")
print("Verbindung zur Datenbank erfolgreich.")

# Datenbankverbindung schließen
verbindung.close()

#=============================================
# Block 2: SQL-Tabelle erstellen 
#=============================================

verbindung = sqlite3.connect(db_pfad)

cursor = verbindung.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS Messungen (
     Id INTEGER PRIMARY KEY AUTOINCREMENT,
    Zeit TEXT,
    Messung INTEGER,
    Temperatur REAL,
    Vibration REAL,
    Strom REAL,
    Drehzahl REAL,
    Druck REAL
)
""")

verbindung.commit()

print("\n=== SQL-TABELLE ===")
print("Tabelle 'Messungen' wurde erfolgreich erstellt.")

verbindung.close()

# ==========================================
# Block 5: 1 Mio. Messungen aus V4 importieren
# ==========================================

import sqlite3
import pandas as pd
import time

print("\n=== BLOCK 5: IMPORT DER V4-DATEN ===")

# ------------------------------------------
# 1. V4-Datensatz laden
# ------------------------------------------

dateiname = ordner.parent / "V4" / "maschinen_daten_1M.csv"

startzeit = time.perf_counter()

daten = pd.read_csv(dateiname)

print("CSV-Datei geladen.")
print("Anzahl Messungen:", len(daten))
print("Spalten:", list(daten.columns))


# ------------------------------------------
# 2. Verbindung zur SQLite-Datenbank
# ------------------------------------------

verbindung = sqlite3.connect(db_pfad)

cursor = verbindung.cursor()


# ------------------------------------------
# 3. Alte Test-Tabelle löschen
# ------------------------------------------

cursor.execute("DROP TABLE IF EXISTS Messungen")


# ------------------------------------------
# 4. Neue Tabelle mit V4-Struktur erstellen
# ------------------------------------------

cursor.execute("""
CREATE TABLE Messungen (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    Zeit TEXT,
    Messung INTEGER,
    Last REAL,
    Alterungsgrad REAL,
    Betriebszustand TEXT,
    Drehzahl REAL,
    Strom REAL,
    Temperatur REAL,
    Vibration REAL,
    Druck REAL
)
""")


# ------------------------------------------
# 5. 1 Mio. Messungen in SQL speichern
# ------------------------------------------

daten.to_sql(
    "Messungen",
    verbindung,
    if_exists="append",
    index=False,
    chunksize=10_000
)

verbindung.commit()


# ------------------------------------------
# 6. Anzahl der Datensätze überprüfen
# ------------------------------------------

cursor.execute("""
SELECT COUNT(*)
FROM Messungen
""")

anzahl_messungen = cursor.fetchone()[0]

dauer = time.perf_counter() - startzeit

print("\n=== SQL-IMPORT ABGESCHLOSSEN ===")
print("Anzahl Messungen in SQL:", anzahl_messungen)
print("Importdauer:", round(dauer, 2), "Sekunden")


verbindung.close()

# ==========================================
# Block 6: Echte SQL-Abfragen
# ==========================================

print("\n=== BLOCK 6: SQL-ABFRAGEN ===")

verbindung = sqlite3.connect(db_pfad)
cursor = verbindung.cursor()


# ------------------------------------------
# 1. Kritische Temperaturen
# ------------------------------------------

cursor.execute("""
SELECT Zeit, Temperatur, Betriebszustand
FROM Messungen
WHERE Temperatur > 90
""")

temperatur_kritisch = cursor.fetchall()

print("\n=== TEMPERATUR ÜBER 90 °C ===")
print("Anzahl:", len(temperatur_kritisch))

print("Erste 5 Ergebnisse:")

for messung in temperatur_kritisch[:5]:
    print(messung)


# ------------------------------------------
# 2. Fehlerzustände
# ------------------------------------------

cursor.execute("""
SELECT Zeit, Betriebszustand, Temperatur, Vibration
FROM Messungen
WHERE Betriebszustand = 'FEHLER'
""")

fehler = cursor.fetchall()

print("\n=== FEHLERZUSTÄNDE ===")
print("Anzahl:", len(fehler))

print("Erste 5 Ergebnisse:")

for messung in fehler[:5]:
    print(messung)


# ------------------------------------------
# 3. Höchste Vibrationen
# ------------------------------------------

cursor.execute("""
SELECT Zeit, Vibration, Betriebszustand
FROM Messungen
ORDER BY Vibration DESC
LIMIT 5
""")

hoechste_vibration = cursor.fetchall()

print("\n=== HÖCHSTE VIBRATIONEN ===")

for messung in hoechste_vibration:
    print(messung)


verbindung.close()

# ==========================================
# Block 7: Statistische SQL-Auswertung
# ==========================================

print("\n=== BLOCK 7: STATISTISCHE AUSWERTUNG ===")

verbindung = sqlite3.connect(db_pfad)
cursor = verbindung.cursor()

# Durchschnittliche Temperatur
cursor.execute("""
SELECT AVG(Temperatur)
FROM Messungen
""")

durchschnitt_temperatur = cursor.fetchone()[0]

# Maximale Vibration
cursor.execute("""
SELECT MAX(Vibration)
FROM Messungen
""")

max_vibration = cursor.fetchone()[0]

# Anzahl der Fehler
cursor.execute("""
SELECT COUNT(*)
FROM Messungen
WHERE Betriebszustand = 'FEHLER'
""")

anzahl_fehler = cursor.fetchone()[0]

print("Durchschnittliche Temperatur:",
      round(durchschnitt_temperatur, 2), "°C")

print("Maximale Vibration:",
      round(max_vibration, 2), "mm/s")

print("Anzahl Fehlerzustände:",
      anzahl_fehler)

verbindung.close()
