# ==========================================
# SMART FACTORY - MASCHINENSIMULATION
# V3: Realistischere Maschinensimulation
# ==========================================

import random
from datetime import datetime, timedelta


# ==========================================
# Block 1: Grundmodell der Maschine
# ==========================================

# Startparameter der Maschine
grund_drehzahl = 1500          # U/min
grund_temperatur = 65.0        # °C
grund_strom = 10.5             # A
grund_vibration = 2.0          # mm/s
grund_druck = 5.0              # bar

# Startzeit der Simulation
startzeit = datetime.now()

# Liste für die Messdaten
messdaten = []

print("=== V3 - REALISTISCHE MASCHINENSIMULATION ===")
print("Maschine: Elektromotor + Pumpe")


# ==========================================
# Block 2-6: Zeitabhängige Maschinensimulation
# ==========================================

simulationsdauer = 100

for messung in range(simulationsdauer):

    # --------------------------------------
    # Block 6: Zeit
    # --------------------------------------

    zeit = startzeit + timedelta(seconds=messung)

    # Alterungsgrad steigt kontinuierlich
    alterungsgrad = messung / (simulationsdauer - 1)


    # --------------------------------------
    # Block 2: Betriebszustand und Last
    # --------------------------------------

    betriebszustaende = [
        "NORMALBETRIEB",
        "BELASTET",
        "ALTERUNG",
        "FEHLER"
    ]

    betriebszustand = random.choice(betriebszustaende)

    # Last abhängig vom Betriebszustand
    if betriebszustand == "NORMALBETRIEB":
        last = 0.60

    elif betriebszustand == "BELASTET":
        last = 0.85

    elif betriebszustand == "ALTERUNG":
        last = 0.75

    else:
        last = 1.00


    # --------------------------------------
    # Block 3: Last beeinflusst Sensorwerte
    # --------------------------------------

    # Drehzahl abhängig von der Last
    drehzahl = grund_drehzahl * (0.95 + 0.05 * last)

    # Strom steigt mit zunehmender Last
    strom = grund_strom * (0.5 + 0.5 * last)

    # Temperatur steigt mit zunehmender Last
    temperatur = grund_temperatur + 15 * last

    # Druck der Pumpe hängt von der Last ab
    druck = grund_druck * (0.8 + 0.2 * last)


    # --------------------------------------
    # Block 4: Alterung und Verschleiß
    # --------------------------------------

    # Alterung erhöht Temperatur und Strom
    temperatur += 10 * alterungsgrad
    strom += 2 * alterungsgrad

    # Alterung erhöht Vibration
    vibration = grund_vibration + 2 * alterungsgrad


    # --------------------------------------
    # Block 5: Fehlerverhalten
    # --------------------------------------

    if betriebszustand == "FEHLER":

        # Starke Vibration durch den Fehler
        vibration += random.uniform(2.0, 4.0)

        # Temperatur steigt
        temperatur += random.uniform(5.0, 10.0)

        # Strom steigt
        strom += random.uniform(2.0, 4.0)

        # Drehzahl sinkt
        drehzahl -= random.uniform(100.0, 300.0)


    # --------------------------------------
    # Messdaten speichern
    # --------------------------------------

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
# Simulation abgeschlossen
# ==========================================

print("\n=== SIMULATION ABGESCHLOSSEN ===")
print("Anzahl der Messungen:", len(messdaten))

# ==========================================
# Block 7: Datenanalyse mit Pandas
# ==========================================

import pandas as pd

daten = pd.DataFrame(messdaten)

print("\n=== DATENSATZ ===")
print(daten.head())

print("\n=== DATENINFORMATIONEN ===")
daten.info()

# ==========================================
# Block 8: Statistische Analyse
# ==========================================

print("\n=== STATISTISCHE ANALYSE ===")

print("\nDurchschnittswerte:")
print(
    daten[
        ["Last", "Alterungsgrad", "Drehzahl",
         "Strom", "Temperatur", "Vibration", "Druck"]
    ].mean()
)

print("\nMinimalwerte:")
print(
    daten[
        ["Last", "Alterungsgrad", "Drehzahl",
         "Strom", "Temperatur", "Vibration", "Druck"]
    ].min()
)

print("\nMaximalwerte:")
print(
    daten[
        ["Last", "Alterungsgrad", "Drehzahl",
         "Strom", "Temperatur", "Vibration", "Druck"]
    ].max()
)

print("\nStandardabweichung:")
print(
    daten[
        ["Last", "Alterungsgrad", "Drehzahl",
         "Strom", "Temperatur", "Vibration", "Druck"]
    ].std()
)

# ==========================================
# Block 9: Korrelationsanalyse
# ==========================================

print("\n=== KORRELATIONSANALYSE ===")

korrelationen = daten.corr(numeric_only=True)

print(korrelationen.round(2))

# ==========================================
# Block 10: Visualisierung aller Messwerte
# ==========================================

import matplotlib.pyplot as plt


# ------------------------------------------
# Figure 1: Last
# ------------------------------------------

plt.figure(1, figsize=(10, 5))
plt.plot(daten["Messung"], daten["Last"])
plt.xlabel("Messung")
plt.ylabel("Last [%]")
plt.title("Maschinenlast")
plt.grid()


# ------------------------------------------
# Figure 2: Alterungsgrad
# ------------------------------------------

plt.figure(2, figsize=(10, 5))
plt.plot(daten["Messung"], daten["Alterungsgrad"])
plt.xlabel("Messung")
plt.ylabel("Alterungsgrad [%]")
plt.title("Alterung der Maschine")
plt.grid()


# ------------------------------------------
# Figure 3: Drehzahl
# ------------------------------------------

plt.figure(3, figsize=(10, 5))
plt.plot(daten["Messung"], daten["Drehzahl"])
plt.xlabel("Messung")
plt.ylabel("Drehzahl [U/min]")
plt.title("Drehzahlverlauf")
plt.grid()


# ------------------------------------------
# Figure 4: Strom
# ------------------------------------------

plt.figure(4, figsize=(10, 5))
plt.plot(daten["Messung"], daten["Strom"])
plt.xlabel("Messung")
plt.ylabel("Strom [A]")
plt.title("Stromverlauf")
plt.grid()


# ------------------------------------------
# Figure 5: Temperatur
# ------------------------------------------

plt.figure(5, figsize=(10, 5))
plt.plot(daten["Messung"], daten["Temperatur"])
plt.xlabel("Messung")
plt.ylabel("Temperatur [°C]")
plt.title("Temperaturverlauf")
plt.grid()


# ------------------------------------------
# Figure 6: Vibration
# ------------------------------------------

plt.figure(6, figsize=(10, 5))
plt.plot(daten["Messung"], daten["Vibration"])
plt.xlabel("Messung")
plt.ylabel("Vibration [mm/s]")
plt.title("Vibrationsverlauf")
plt.grid()


# ------------------------------------------
# Figure 7: Druck
# ------------------------------------------

plt.figure(7, figsize=(10, 5))
plt.plot(daten["Messung"], daten["Druck"])
plt.xlabel("Messung")
plt.ylabel("Druck [bar]")
plt.title("Druckverlauf")
plt.grid()


# ------------------------------------------
# Alle Figures gleichzeitig anzeigen
# ------------------------------------------

plt.show()