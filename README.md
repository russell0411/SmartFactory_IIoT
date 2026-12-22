# Smart Factory & Industrial IoT

Ein persönliches Lernprojekt: Python lernen und gleichzeitig etwas Industrielles damit bauen.

Eine virtuelle Maschine erzeugt Sensordaten. Diese werden übertragen, gespeichert, analysiert und visualisiert. Am Ende soll ein vereinfachtes Konzept für **Predictive Maintenance** stehen.

Entstanden im Rahmen des Moduls *Data Literacy* (Hochschule Darmstadt, Maschinenbau). Mir geht es nicht um möglichst viel Code, sondern darum zu verstehen, wie Maschinenbau, Daten und IoT zusammenspielen.

## Projektstruktur

Das Projekt besteht aus 10 Versionen in 3 Phasen. Jede Version wird in einem LinkedIn-Post vorgestellt und hier veröffentlicht.

| Phase | Versionen | Inhalt |
|---|---|---|
| Simulation & Daten | V1 – V5 | Maschinensimulation, Sensordaten, Zeitreihen, große Datensätze, Anomalieerkennung |
| Infrastruktur | V6 – V7 | SQL-Datenbank, Industrial IoT mit MQTT |
| Intelligenz | V8 – V10 | Dashboard, Machine Learning, Predictive Maintenance |

Aktueller Stand: **V1 bis V9** sind veröffentlicht. Als Nächstes folgt V10 (Predictive Maintenance).

## V9: Machine Learning

**Ziel von V9: Die Maschine lernt selbst.** Bis V8 waren die Grenzwerte von Hand festgelegt. In V9 lernt ein Random Forest (200 Entscheidungsbäume) aus fünf Sensoren (Drehzahl, Strom, Temperatur, Vibration, Druck), ob die Pumpe normal läuft, belastet ist oder einen Fehler hat. Grundlage sind 1.000.000 simulierte Messungen aus V4: 80 % zum Trainieren, 20 % zum Testen.

Ergebnis auf 200.000 Messungen, die das Modell nicht kennt: **99,75 %** richtig, alle 10.092 Fehler erkannt.

| Wirklichkeit ↓ / Vorhersage → | normal | belastet | Fehler |
|---|---|---|---|
| normal | 144.525 | 364 | 0 |
| belastet | 128 | 44.891 | 0 |
| Fehler | 0 | 0 | 10.092 |

- Der erste Baum trennt die Fehler mit einer Grenze, die niemand vorgegeben hat: Drehzahl ≤ 1.433 U/min.
- Am wichtigsten sind Drehzahl (36 %) und Druck (27 %), am wenigsten zählt die Temperatur (8 %).

**Einordnung:** Die Daten sind simuliert, sauber und vollständig beschriftet, die Aufgabe ist deshalb leicht. In einer echten Anlage wäre sie deutlich schwerer. Außerdem erkennt das Modell einen Fehler erst, wenn er da ist. Ihn vorherzusagen ist das Ziel von V10.

Ausführen (Pakete `pandas`, `matplotlib`, `scikit-learn`, `joblib`):

```bash
python V4/machine_simulation_V4.py        # erzeugt den Datensatz mit 1 Mio. Messungen
python V9_Machine_Learning/ml_training.py # Training und Auswertung
```

## V7 + V8: Live-Daten und Dashboard

**Ziel von V7: Daten live.** Bis V6 landeten die Messwerte in Dateien, ein Fehler fiel erst hinterher auf. Jetzt sendet jede simulierte Pumpe ihre Werte jede Sekunde über MQTT (wie Sensoren in einer echten Fabrik). Ein zweites Programm abonniert sie und speichert sie in der SQL-Datenbank. Mehrere Maschinen können gleichzeitig senden.

**Ziel von V8: alles auf einen Blick.** Ein Streamlit-Dashboard zeigt den Zustand jeder Maschine: Ampel, Sensorverläufe, Datenanalyse, erkannte Anomalien (5 Sensoren mit Grenzwerten, z. B. Temperatur > 90 °C), gespeicherte Daten und einen Bericht mit Wartungsempfehlung. Bei einem Fehler springt die Ampel nach wenigen Sekunden auf Rot.

Ausführen (Voraussetzung: ein MQTT-Broker wie Mosquitto auf `localhost:1883`, Pakete `paho-mqtt`, `pandas`, `plotly`, `streamlit`):

```bash
python V7/mqtt_to_sql.py                                   # Empfänger: MQTT -> SQL
python V7/mqtt_machine_realtime.py --maschine P-001 --seed 1  # simulierte Pumpe
streamlit run V8/dashboard.py                              # Dashboard im Browser
```

## V2: Sensordaten und Zeitreihen

Die Simulation erzeugt 100 Messungen von drei Sensoren (Temperatur, Vibration, Strom). Bis Messung 70 läuft die Maschine normal. Danach beginnt der Verschleiß, und die Werte driften langsam nach oben.

Was das Skript macht:

1. Maschinenzustand ausgeben
2. Zeitreihe der Sensordaten erzeugen (mit Zeitstempel und Verschleiß ab Messung 70)
3. Datensatz mit Pandas aufbauen
4. Statistische Auswertung (Mittelwert, Minimum, Maximum, Standardabweichung)
5. Verläufe mit Matplotlib darstellen
6. Anomalien über feste Grenzwerte erkennen (70 °C, 3 mm/s, 12 A)
7. Anomaliequote und Maschinenstatus berechnen
8. Daten als CSV speichern und wieder einlesen

**Zentrale Erkenntnis:** Feste Grenzwerte schlagen erst spät an. Mit `random.seed(42)` beginnt der Verschleiß bei Messung 70, die erste Anomalie wird aber erst bei Messung 85 erkannt. Das Ergebnis gilt für diesen einen Zufallswert und ist kein Durchschnitt über viele Läufe.

## Ausführen

Voraussetzungen: Python 3 sowie die Pakete `pandas` und `matplotlib`.

```bash
pip install pandas matplotlib
python machine_simulation.py
```

Durch den festen Zufallswert (`random.seed(42)`) sind die Ergebnisse bei jedem Lauf identisch und damit reproduzierbar.

## Ausblick

Als Nächstes folgt V10, Predictive Maintenance: nicht nur erkennen, ob eine Pumpe kaputt ist, sondern abschätzen, wann sie ausfallen wird.

## Feedback

Kommentare, Fragen und Kritik sind ausdrücklich erwünscht, am liebsten unter den LinkedIn-Posts oder als Issue in diesem Repository.
