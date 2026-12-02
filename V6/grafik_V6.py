# ==========================================
# SMART FACTORY - V6: Grafik für den Beitrag
# Dieselbe Frage an CSV und SQL-Datenbank
# ==========================================

import sqlite3
import statistics
import time
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ordner = Path(__file__).resolve().parent
csv_pfad = ordner.parent / "V4" / "maschinen_daten_1M.csv"
db_pfad = ordner / "smart_factory.db"


def messen(funktion, wiederholungen=7):
    """Median der Laufzeit in Millisekunden und das Ergebnis."""
    zeiten = []
    for _ in range(wiederholungen):
        start = time.perf_counter()
        ergebnis = funktion()
        zeiten.append((time.perf_counter() - start) * 1000)
    return statistics.median(zeiten), ergebnis


def mit_csv():
    daten = pd.read_csv(csv_pfad)
    return int((daten["Temperatur"] > 90).sum())


def mit_sql():
    # Verbindung jedes Mal neu öffnen, nur lesend
    verbindung = sqlite3.connect(db_pfad.as_uri() + "?mode=ro", uri=True)
    anzahl = verbindung.execute(
        "SELECT COUNT(*) FROM Messungen WHERE Temperatur > 90"
    ).fetchone()[0]
    verbindung.close()
    return anzahl


zeit_csv, anzahl_csv = messen(mit_csv)
zeit_sql, anzahl_sql = messen(mit_sql)
assert anzahl_csv == anzahl_sql
print(f"CSV: {zeit_csv:.0f} ms | SQL: {zeit_sql:.0f} ms | Treffer: {anzahl_sql}")

plt.rcParams["font.family"] = ["Segoe UI", "DejaVu Sans"]
fig, ax = plt.subplots(figsize=(12, 6.75), dpi=130, facecolor="#fcfcfb")
ax.set_facecolor("#fcfcfb")

namen = ["CSV komplett einlesen,\ndann filtern (Pandas)", "SQL-Abfrage\n(SQLite)"]
werte = [zeit_csv, zeit_sql]
ax.barh(namen, werte, height=0.45, color="#2a78d6")
for i, wert in enumerate(werte):
    ax.text(wert + zeit_csv * 0.01, i, f"{wert:.0f} ms", va="center",
            fontsize=15, color="#0b0b0b")
ax.invert_yaxis()
ax.set_xlim(0, zeit_csv * 1.15)
ax.set_xlabel("Zeit bis zur Antwort in ms (Median aus 7 Läufen, mein Laptop)",
              color="#52514e", fontsize=11, labelpad=10)
ax.tick_params(axis="y", labelsize=13, length=0)
ax.tick_params(axis="x", colors="#52514e")
ax.grid(axis="x", color="#e6e5e0", lw=0.8)
ax.set_axisbelow(True)
for seite in ("top", "right", "bottom"):
    ax.spines[seite].set_visible(False)
ax.spines["left"].set_color("#c9c8c2")

fig.text(0.03, 0.93, "Gleiche Frage, gleiches Ergebnis, weniger Wartezeit",
         fontsize=18, color="#0b0b0b")
fig.text(0.03, 0.87, "Wie viele von 1.000.000 Messungen liegen über 90 °C?  Antwort: "
         + f"{anzahl_sql:,}".replace(",", "."), fontsize=13, color="#52514e")
fig.tight_layout(rect=(0.01, 0.02, 0.99, 0.84))
fig.savefig(ordner / "V6_CSV_vs_SQL.png")
