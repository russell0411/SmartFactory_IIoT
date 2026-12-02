# ==========================================
# SMART FACTORY - MASCHINENSIMULATION
# V4: DATA ENGINEERING
# Block 1 + 2
# ==========================================

import random
import time
from pathlib import Path
from datetime import datetime, timedelta


# ==========================================
# Block 1: Grundmodell und Parameter
# ==========================================

grund_drehzahl = 1500
grund_temperatur = 65.0
grund_strom = 10.5
grund_vibration = 2.0
grund_druck = 5.0

anzahl_messungen = 10_000

# Fester Zufallswert: reproduzierbare Daten
random.seed(42)

startzeit = datetime.now()

messdaten = []

print("=== V4 - DATA ENGINEERING ===")
print("Anzahl der Messungen:", anzahl_messungen)


# ==========================================
# Block 2: Simulation und Performance
# ==========================================

startzeit_messung = time.perf_counter()


for messung in range(anzahl_messungen):

    # Zeitstempel
    zeit = startzeit + timedelta(seconds=messung)

    # Alterungsgrad
    alterungsgrad = messung / (anzahl_messungen - 1)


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
    # Maschinenlast
    # ======================================

    if betriebszustand == "NORMALBETRIEB":

        last = random.uniform(0.55, 0.70)

    elif betriebszustand == "BELASTET":

        last = random.uniform(0.75, 0.90)

    else:

        last = random.uniform(0.90, 1.00)


    # ======================================
    # Sensordaten
    # ======================================

    drehzahl = grund_drehzahl * (0.95 + 0.05 * last)

    strom = grund_strom * (0.5 + 0.5 * last)

    temperatur = grund_temperatur + 15 * last

    druck = grund_druck * (0.8 + 0.2 * last)

    vibration = grund_vibration + 2 * alterungsgrad

    # Alterung erhöht auch Temperatur und Strom (wie in V3.1)
    temperatur += 10 * alterungsgrad
    strom += 2 * alterungsgrad


    # ======================================
    # Sensorrauschen
    # ======================================

    drehzahl += random.uniform(-5, 5)

    strom += random.uniform(-0.2, 0.2)

    temperatur += random.uniform(-0.5, 0.5)

    vibration += random.uniform(-0.1, 0.1)

    druck += random.uniform(-0.05, 0.05)


    # ======================================
    # Fehlerverhalten
    # ======================================

    if betriebszustand == "FEHLER":

        vibration += random.uniform(2, 4)

        temperatur += random.uniform(5, 10)

        strom += random.uniform(2, 4)

        drehzahl -= random.uniform(100, 300)

        druck -= random.uniform(0.2, 0.5)


    # ======================================
    # Messdaten speichern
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


# ==========================================
# Performance berechnen
# ==========================================

endzeit_messung = time.perf_counter()

simulationszeit = endzeit_messung - startzeit_messung


# ==========================================
# Ergebnis
# ==========================================

print("\n=== SIMULATION ABGESCHLOSSEN ===")
print("Erzeugte Messungen:", len(messdaten))


print("\n=== PERFORMANCE ===")

print(
    "Simulationszeit:",
    round(simulationszeit, 4),
    "Sekunden"
)

print(
    "Messungen pro Sekunde:",
    round(anzahl_messungen / simulationszeit, 0)
)


print("\nErste Messung:")
print(messdaten[0])


print("\nLetzte Messung:")
print(messdaten[-1])

# ==========================================
# Block 3: DataFrame und Speicherverbrauch
# ==========================================

import pandas as pd


# ==========================================
# Messdaten in DataFrame umwandeln
# ==========================================

daten = pd.DataFrame(messdaten)


# ==========================================
# Datensatz anzeigen
# ==========================================

print("\n=== DATAFRAME ===")

print(daten.head())


# ==========================================
# Informationen über den Datensatz
# ==========================================

print("\n=== DATENINFORMATIONEN ===")

daten.info()


# ==========================================
# Speicherverbrauch messen
# ==========================================

speicher_bytes = daten.memory_usage(deep=True).sum()

speicher_kb = speicher_bytes / 1024

speicher_mb = speicher_kb / 1024


print("\n=== SPEICHERVERBRAUCH ===")

print("Speicherverbrauch:", round(speicher_kb, 2), "KB")

print("Speicherverbrauch:", round(speicher_mb, 2), "MB")

# ==========================================
# Block 4: Daten als CSV speichern
# ==========================================

dateiname = Path(__file__).resolve().parent / "maschinen_daten_V4.csv"


# ==========================================
# DataFrame als CSV speichern
# ==========================================

daten.to_csv(
    dateiname,
    index=False
)


# ==========================================
# Dateigröße ermitteln
# ==========================================

import os

dateigroesse_bytes = os.path.getsize(dateiname)

dateigroesse_kb = dateigroesse_bytes / 1024

dateigroesse_mb = dateigroesse_kb / 1024


# ==========================================
# Ergebnis
# ==========================================

print("\n=== DATENSPEICHERUNG ===")

print("Dateiname:", dateiname)

print(
    "Dateigröße:",
    round(dateigroesse_kb, 2),
    "KB"
)

print(
    "Dateigröße:",
    round(dateigroesse_mb, 2),
    "MB"
)

# ==========================================
# Block 5: CSV wieder einlesen
# ==========================================

print("\n=== CSV WIEDER EINLESEN ===")

# ==========================================
# CSV-Datei laden
# ==========================================

daten_neu = pd.read_csv(dateiname)

# ==========================================
# Anzahl der Daten prüfen
# ==========================================

print("Geladene Messungen:", len(daten_neu))

print("Anzahl der Spalten:", len(daten_neu.columns))

# ==========================================
# Erste Daten anzeigen
# ==========================================

print("\nErste 5 Messungen:")
print(daten_neu.head())

# ==========================================
# Letzte Daten anzeigen
# ==========================================

print("\nLetzte 5 Messungen:")
print(daten_neu.tail())

# ==========================================
# Block 6: Datentypen nach CSV-Import
# ==========================================

print("\n=== DATENTYPEN NACH CSV-IMPORT ===")

print(daten_neu.dtypes)

print("\n=== ZEITDATENTYP ===")
print("Datentyp von 'Zeit':", daten_neu["Zeit"].dtype)

# ==========================================
# Block 7: Zeitstempel konvertieren
# ==========================================

print("\n=== ZEITSTEMPEL KONVERTIEREN ===")

daten_neu["Zeit"] = pd.to_datetime(daten_neu["Zeit"])

print("Datentyp von 'Zeit':", daten_neu["Zeit"].dtype)

print("\nErste Zeitstempel:")
print(daten_neu["Zeit"].head())

# ==========================================
# Block 8: Zeitreihenanalyse
# ==========================================

print("\n=== ZEITREIHENANALYSE ===")

erste_zeit = daten_neu["Zeit"].min()
letzte_zeit = daten_neu["Zeit"].max()

zeitdauer = letzte_zeit - erste_zeit

print("Erste Messung:", erste_zeit)
print("Letzte Messung:", letzte_zeit)
print("Simulationsdauer:", zeitdauer)

print("\nMessintervall:")

messintervall = daten_neu["Zeit"].diff().dropna().mean()

print("Durchschnittliches Messintervall:", messintervall)

# ==========================================
# Block 9: Simulation als Funktion
# ==========================================

def simuliere_maschine(anzahl_messungen):

    startzeit = datetime.now()
    messdaten = []

    for messung in range(anzahl_messungen):

        zeit = startzeit + timedelta(seconds=messung)

        alterungsgrad = messung / (anzahl_messungen - 1)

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

        if betriebszustand == "NORMALBETRIEB":
            last = random.uniform(0.55, 0.70)

        elif betriebszustand == "BELASTET":
            last = random.uniform(0.75, 0.90)

        else:
            last = random.uniform(0.90, 1.00)

        drehzahl = grund_drehzahl * (0.95 + 0.05 * last)
        strom = grund_strom * (0.5 + 0.5 * last)
        temperatur = grund_temperatur + 15 * last
        druck = grund_druck * (0.8 + 0.2 * last)

        vibration = grund_vibration + 2 * alterungsgrad

        # Alterung erhöht auch Temperatur und Strom (wie in V3.1)
        temperatur += 10 * alterungsgrad
        strom += 2 * alterungsgrad

        drehzahl += random.uniform(-5, 5)
        strom += random.uniform(-0.2, 0.2)
        temperatur += random.uniform(-0.5, 0.5)
        vibration += random.uniform(-0.1, 0.1)
        druck += random.uniform(-0.05, 0.05)

        if betriebszustand == "FEHLER":

            vibration += random.uniform(2, 4)
            temperatur += random.uniform(5, 10)
            strom += random.uniform(2, 4)
            drehzahl -= random.uniform(100, 300)
            druck -= random.uniform(0.2, 0.5)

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

    return messdaten


print("\n=== FUNKTION ERSTELLT ===")
print("Die Maschinensimulation kann jetzt mit")
print("unterschiedlichen Datenmengen ausgeführt werden.")

# ==========================================
# Block 10: Performance-Benchmark
# ==========================================

testgroessen = [
    10_000,
    100_000,
    1_000_000
]

print("\n=== PERFORMANCE-BENCHMARK ===")

for anzahl_messungen in testgroessen:

    startzeit_benchmark = time.perf_counter()

    messdaten_test = simuliere_maschine(anzahl_messungen)

    endzeit_benchmark = time.perf_counter()

    dauer = endzeit_benchmark - startzeit_benchmark

    messungen_pro_sekunde = anzahl_messungen / dauer

    print(
        "\nMessungen:",
        f"{anzahl_messungen:,}".replace(",", ".")
    )

    print(
        "Simulationszeit:",
        round(dauer, 3),
        "Sekunden"
    )

    print(
        "Messungen pro Sekunde:",
        round(messungen_pro_sekunde, 0)
    )

    # ==========================================
# Block 11: 1 Million Messungen analysieren
# ==========================================

print("\n=== 1 MILLION MESSUNGEN ===")

daten_1m = pd.DataFrame(messdaten_test)

print("Anzahl der Zeilen:", len(daten_1m))
print("Anzahl der Spalten:", len(daten_1m.columns))

print("\n=== SPEICHERVERBRAUCH ===")

speicher_bytes = daten_1m.memory_usage(deep=True).sum()
speicher_mb = speicher_bytes / 1024 / 1024

print(
    "Speicherverbrauch:",
    round(speicher_mb, 2),
    "MB"
)

print("\n=== DATENSTRUKTUR ===")
daten_1m.info()

# ==========================================
# Block 12: 1 Million Messungen als CSV speichern
# ==========================================

print("\n=== 1 MILLION MESSUNGEN ALS CSV SPEICHERN ===")

dateiname_1m = Path(__file__).resolve().parent / "maschinen_daten_1M.csv"

startzeit_csv = time.perf_counter()

daten_1m.to_csv(
    dateiname_1m,
    index=False
)

endzeit_csv = time.perf_counter()

speicherzeit_csv = endzeit_csv - startzeit_csv


# Dateigröße bestimmen
import os

dateigroesse_bytes = os.path.getsize(dateiname_1m)
dateigroesse_mb = dateigroesse_bytes / 1024 / 1024


print("Dateiname:", dateiname_1m)

print(
    "Schreibzeit:",
    round(speicherzeit_csv, 3),
    "Sekunden"
)

print(
    "Dateigröße:",
    round(dateigroesse_mb, 2),
    "MB"
)

# ==========================================
# Block 13: 1 Million Messungen wieder einlesen
# ==========================================

print("\n=== 1 MILLION MESSUNGEN AUS CSV LADEN ===")

startzeit_laden = time.perf_counter()

daten_1m_neu = pd.read_csv(
    dateiname_1m,
    parse_dates=["Zeit"]
)

endzeit_laden = time.perf_counter()

ladezeit = endzeit_laden - startzeit_laden


print("Geladene Messungen:", len(daten_1m_neu))
print("Anzahl der Spalten:", len(daten_1m_neu.columns))

print(
    "Ladezeit:",
    round(ladezeit, 3),
    "Sekunden"
)

print("\n=== DATENTYPEN ===")
print(daten_1m_neu.dtypes)

# ==========================================
# Block 14: Filtern großer Datensätze
# ==========================================

print("\n=== FILTERUNG DER 1-MILLIONEN-DATEN ===")

startzeit_filter = time.perf_counter()

kritische_messungen = daten_1m_neu[
    daten_1m_neu["Temperatur"] > 90
]

endzeit_filter = time.perf_counter()

filterzeit = endzeit_filter - startzeit_filter


print("Temperaturgrenzwert: > 90 °C")

print(
    "Anzahl kritischer Messungen:",
    len(kritische_messungen)
)

print(
    "Filterzeit:",
    round(filterzeit, 4),
    "Sekunden"
)

print(
    "Anteil kritischer Messungen:",
    round(
        len(kritische_messungen) / len(daten_1m_neu) * 100,
        2
    ),
    "%"
)

print("\n=== ERSTE KRITISCHE MESSUNGEN ===")
print(kritische_messungen.head())

# ==========================================
# Block 15: Mehrere Sensoren analysieren
# ==========================================

print("\n=== MEHRFACHE ANOMALIEERKENNUNG ===")

# Grenzwerte definieren
temperatur_grenzwert = 90.0
vibration_grenzwert = 5.0
strom_grenzwert = 13.0
drehzahl_grenzwert = 1350.0
druck_grenzwert = 4.3
last_grenzwert = 90.0


# Anomalien pro Messgröße
daten_1m_neu["Temperatur_Anomalie"] = (
    daten_1m_neu["Temperatur"] > temperatur_grenzwert
)

daten_1m_neu["Vibration_Anomalie"] = (
    daten_1m_neu["Vibration"] > vibration_grenzwert
)

daten_1m_neu["Strom_Anomalie"] = (
    daten_1m_neu["Strom"] > strom_grenzwert
)

daten_1m_neu["Drehzahl_Anomalie"] = (
    daten_1m_neu["Drehzahl"] < drehzahl_grenzwert
)

daten_1m_neu["Druck_Anomalie"] = (
    daten_1m_neu["Druck"] < druck_grenzwert
)

daten_1m_neu["Last_Anomalie"] = (
    daten_1m_neu["Last"] > last_grenzwert
)


print("\n=== ANZAHL DER ANOMALIEN ===")

print(
    "Temperatur:",
    daten_1m_neu["Temperatur_Anomalie"].sum()
)

print(
    "Vibration:",
    daten_1m_neu["Vibration_Anomalie"].sum()
)

print(
    "Strom:",
    daten_1m_neu["Strom_Anomalie"].sum()
)

print(
    "Drehzahl:",
    daten_1m_neu["Drehzahl_Anomalie"].sum()
)

print(
    "Druck:",
    daten_1m_neu["Druck_Anomalie"].sum()
)

print(
    "Last:",
    daten_1m_neu["Last_Anomalie"].sum()
)

# ==========================================
# Block 16: Sensorwerte und Grenzwerte analysieren
# ==========================================

print("\n=== SENSORWERTE UND GRENZWERTE ===")

sensoren = [
    "Last",
    "Drehzahl",
    "Strom",
    "Temperatur",
    "Vibration",
    "Druck"
]

for sensor in sensoren:

    print(
        "\n",
        sensor,
        "| Minimum:",
        round(daten_1m_neu[sensor].min(), 2),
        "| Maximum:",
        round(daten_1m_neu[sensor].max(), 2),
        "| Mittelwert:",
        round(daten_1m_neu[sensor].mean(), 2)
    )

   # ==========================================
# Block 17: Gesamtanomalie
# ==========================================

print("\n=== GESAMTANOMALIE ===")

daten_1m_neu["Anomalie"] = (
    daten_1m_neu["Temperatur_Anomalie"] |
    daten_1m_neu["Vibration_Anomalie"] |
    daten_1m_neu["Strom_Anomalie"] |
    daten_1m_neu["Drehzahl_Anomalie"] |
    daten_1m_neu["Druck_Anomalie"] |
    daten_1m_neu["Last_Anomalie"]
)

anzahl_anomalien = daten_1m_neu["Anomalie"].sum()

anomaliequote = (
    anzahl_anomalien / len(daten_1m_neu) * 100
)

print("Gesamtzahl Anomalien:", anzahl_anomalien)

print(
    "Anomaliequote:",
    round(anomaliequote, 2),
    "%"
)

print("\n=== ERSTE ANOMALIEN ===")

print(
    daten_1m_neu[
        daten_1m_neu["Anomalie"]
    ].head()
) 

# ==========================================
# Block 18: Anomalie-Score
# ==========================================

print("\n=== ANOMALIE-SCORE ===")

daten_1m_neu["Anomalie_Score"] = (
    daten_1m_neu["Temperatur_Anomalie"].astype(int)
    + daten_1m_neu["Vibration_Anomalie"].astype(int)
    + daten_1m_neu["Strom_Anomalie"].astype(int)
    + daten_1m_neu["Drehzahl_Anomalie"].astype(int)
    + daten_1m_neu["Druck_Anomalie"].astype(int)
    + daten_1m_neu["Last_Anomalie"].astype(int)
)

print("\n=== VERTEILUNG DER SCORES ===")

print(
    daten_1m_neu["Anomalie_Score"].value_counts()
    .sort_index()
)

# ==========================================
# Block 19: Maschinenstatus
# ==========================================

print("\n=== MASCHINENSTATUS ===")

daten_1m_neu["Maschinenstatus"] = "NORMAL"

daten_1m_neu.loc[
    daten_1m_neu["Anomalie_Score"] == 1,
    "Maschinenstatus"
] = "WARNUNG"

daten_1m_neu.loc[
    daten_1m_neu["Anomalie_Score"] == 2,
    "Maschinenstatus"
] = "AUFFÄLLIG"

daten_1m_neu.loc[
    daten_1m_neu["Anomalie_Score"] >= 3,
    "Maschinenstatus"
] = "KRITISCH"


print(
    daten_1m_neu["Maschinenstatus"].value_counts()
)

# ==========================================
# Block 20: V4 Abschlussanalyse
# ==========================================

print("\n=== V4 - ABSCHLUSSANALYSE ===")

gesamt = len(daten_1m_neu)

status_verteilung = (
    daten_1m_neu["Maschinenstatus"]
    .value_counts()
)

print("\n=== MASCHINENSTATUS ===")

for status, anzahl in status_verteilung.items():

    prozent = anzahl / gesamt * 100

    print(
        status,
        ":",
        anzahl,
        "Messungen",
        "(",
        round(prozent, 2),
        "%)"
    )


print("\n=== DATENSATZ ===")

print("Anzahl Messungen:", gesamt)
print("Anzahl Spalten:", len(daten_1m_neu.columns))

print("\n=== V4 ABGESCHLOSSEN ===")

print("Data Engineering Pipeline erfolgreich durchgeführt.")
print("1 Million Maschinendaten wurden simuliert,")
print("gespeichert, geladen, analysiert und bewertet.")