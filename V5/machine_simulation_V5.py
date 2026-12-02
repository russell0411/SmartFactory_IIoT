# ==========================================
# SMART FACTORY - MASCHINENSIMULATION
# V5: ADVANCED ANOMALY DETECTION
# ==========================================

from pathlib import Path

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


# ==========================================
# Block 1: V4-Daten laden
# ==========================================

dateiname = Path(__file__).resolve().parent.parent / "V4" / "maschinen_daten_1M.csv"

daten = pd.read_csv(
    dateiname,
    parse_dates=["Zeit"]
)

print("=== V5 - ADVANCED ANOMALY DETECTION ===")

print("\n=== DATENSATZ ===")
print("Anzahl Messungen:", len(daten))
print("Anzahl Spalten:", len(daten.columns))

print("\nErste Messungen:")
print(daten.head())


# Statistische Grundlagen

sensoren = [
    "Temperatur",
    "Vibration",
    "Strom",
    "Drehzahl",
    "Druck"
]

print("\n=== STATISTISCHE GRUNDLAGEN ===")

for sensor in sensoren:

    mittelwert = daten[sensor].mean()
    standardabweichung = daten[sensor].std()

    print(
        sensor,
        "| Mittelwert:",
        round(mittelwert, 2),
        "| Standardabweichung:",
        round(standardabweichung, 2)
    )

 # ==========================================
# Block 2: Z-Score berechnen
# ==========================================

print("\n=== Z-SCORE BERECHNUNG ===")

for sensor in sensoren:

    mittelwert = daten[sensor].mean()
    standardabweichung = daten[sensor].std()

    daten[f"{sensor}_ZScore"] = (
        (daten[sensor] - mittelwert)
        / standardabweichung
    )


print("\n=== TEMPERATUR - Z-SCORE ===")

print(
    daten[
        [
            "Temperatur",
            "Temperatur_ZScore"
        ]
    ].head(10)
)

# ==========================================
# Block 3: Statistische Anomalien erkennen
# ==========================================

print("\n=== STATISTISCHE ANOMALIEN ===")

z_grenzwert = 3.0

for sensor in sensoren:

    daten[f"{sensor}_StatAnomalie"] = (
        daten[f"{sensor}_ZScore"].abs()
        > z_grenzwert
    )


print("\n=== ANZAHL STATISTISCHER ANOMALIEN ===")

for sensor in sensoren:

    anzahl = daten[f"{sensor}_StatAnomalie"].sum()

    print(
        sensor,
        ":",
        anzahl
    )

    # ==========================================
# Block 4: Rolling Statistics
# ==========================================

print("\n=== ROLLING STATISTICS ===")

fenstergroesse = 1000

daten["Temperatur_RollingMean"] = (
    daten["Temperatur"]
    .rolling(fenstergroesse)
    .mean()
)

daten["Temperatur_RollingStd"] = (
    daten["Temperatur"]
    .rolling(fenstergroesse)
    .std()
)


print("\n=== ROLLING STATISTIK ===")

print(
    daten[
        [
            "Messung",
            "Temperatur",
            "Temperatur_RollingMean",
            "Temperatur_RollingStd"
        ]
    ].tail(10)
)

# ==========================================
# Block 5: Multivariate Anomalie
# ==========================================

print("\n=== MULTIVARIATE ANOMALIEERKENNUNG ===")


daten["StatAnomalie_Score"] = (
    daten["Temperatur_StatAnomalie"].astype(int)
    + daten["Vibration_StatAnomalie"].astype(int)
    + daten["Strom_StatAnomalie"].astype(int)
    + daten["Drehzahl_StatAnomalie"].astype(int)
    + daten["Druck_StatAnomalie"].astype(int)
)


print("\n=== VERTEILUNG DES STATISTISCHEN SCORES ===")

print(
    daten["StatAnomalie_Score"]
    .value_counts()
    .sort_index()
)


daten["StatAnomalie"] = (
    daten["StatAnomalie_Score"] > 0
)


anzahl_stat_anomalien = (
    daten["StatAnomalie"].sum()
)

quote_stat_anomalien = (
    anzahl_stat_anomalien
    / len(daten)
    * 100
)


print("\n=== STATISTISCHE GESAMTANOMALIEN ===")

print(
    "Anzahl statistischer Anomalien:",
    anzahl_stat_anomalien
)

print(
    "Anomaliequote:",
    round(quote_stat_anomalien, 2),
    "%"
)

# ==========================================
# Block 5b: Wie gut ist die Erkennung?
# ==========================================

# Das Label der Simulation dient nur zur Kontrolle, nicht zur Erkennung.
ist_fehler = daten["Betriebszustand"] == "FEHLER"
erkannt = (daten["StatAnomalie"] & ist_fehler).sum()
fehlalarme = (daten["StatAnomalie"] & ~ist_fehler).sum()

print("\n=== QUALITÄT DER ERKENNUNG ===")
print("Fehler in den Daten:", ist_fehler.sum())
print("Davon erkannt:", erkannt, "(", round(erkannt / ist_fehler.sum() * 100, 2), "%)")
print("Fehlalarme:", fehlalarme)

for sensor in sensoren:
    treffer = daten.loc[ist_fehler, f"{sensor}_StatAnomalie"].mean() * 100
    print("Nur", sensor, ":", round(treffer, 1), "% der Fehler")

# ==========================================
# Block 6: Visualisierung und Vergleich
# ==========================================

print("\n=== VISUALISIERUNG ===")


# ------------------------------------------
# Grafik 1: Alle Sensoren
# ------------------------------------------

sensoren = [
    "Temperatur",
    "Vibration",
    "Strom",
    "Drehzahl",
    "Druck"
]

for sensor in sensoren:

    plt.figure(figsize=(12, 5))

    plt.plot(
        daten["Messung"],
        daten[sensor]
    )

    plt.xlabel("Messung")
    plt.ylabel(sensor)
    plt.title(f"{sensor} - Zeitverlauf")
    plt.grid()


# ------------------------------------------
# Grafik 2: Anomalie-Score
# ------------------------------------------

plt.figure(figsize=(12, 5))

plt.plot(
    daten["Messung"],
    daten["StatAnomalie_Score"]
)

plt.xlabel("Messung")
plt.ylabel("Anomalie-Score")
plt.title("Statistischer Anomalie-Score")
plt.grid()


# ------------------------------------------
# Grafik 3: Temperatur + Rolling Mean
# ------------------------------------------

plt.figure(figsize=(12, 5))

plt.plot(
    daten["Messung"],
    daten["Temperatur"],
    label="Temperatur"
)

plt.plot(
    daten["Messung"],
    daten["Temperatur_RollingMean"],
    label="Rolling Mean"
)

plt.xlabel("Messung")
plt.ylabel("Temperatur [°C]")
plt.title("Temperatur mit Rolling Mean")
plt.legend()
plt.grid()


plt.show()


# ==========================================
# V5 ABSCHLUSS
# ==========================================

print("\n=== V5 ABGESCHLOSSEN ===")

print(
    "Statistische Anomalieerkennung erfolgreich durchgeführt."
)

print(
    "Z-Score, Rolling Statistics und",
    "multivariate Anomalieerkennung wurden implementiert."
)

