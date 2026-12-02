# ==========================================
# SMART FACTORY - V5: Grafik für den Beitrag
# Z-Score-Grenze gegen gleitenden Mittelwert
# ==========================================

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ordner = Path(__file__).resolve().parent
daten = pd.read_csv(ordner.parent / "V4" / "maschinen_daten_1M.csv")

temperatur = daten["Temperatur"]
grenze = temperatur.mean() + 3 * temperatur.std()
gleitend = temperatur.rolling(1000).mean()

# Erste Messung, die an irgendeinem Sensor die 3-Sigma-Grenze überschreitet
sensoren = ["Temperatur", "Vibration", "Strom", "Drehzahl", "Druck"]
z = (daten[sensoren] - daten[sensoren].mean()) / daten[sensoren].std()
erster_alarm = daten.loc[(z.abs() > 3).any(axis=1), "Messung"].min()

x = daten["Messung"] / 1000
plt.rcParams["font.family"] = ["Segoe UI", "DejaVu Sans"]
fig, ax = plt.subplots(figsize=(12, 6.75), dpi=130, facecolor="#fcfcfb")
ax.set_facecolor("#fcfcfb")

ax.scatter(x[::200], temperatur[::200], s=5, color="#c9c8c2",
           label="Einzelmessungen (jede 200.)")
ax.plot(x[::200], gleitend[::200], color="#2a78d6", lw=2.5,
        label="Gleitender Mittelwert (1000 Messungen)")
ax.axhline(grenze, color="#eb6834", lw=2, ls="--",
           label=f"Z-Score-Grenze Temperatur: {grenze:.1f} °C".replace(".", ","))
ax.axvline(erster_alarm / 1000, color="#52514e", lw=1.2, ls=":")
ax.text(erster_alarm / 1000 - 8, 99, "Erster Z-Score-Alarm (alle Sensoren):\nMessung "
        + f"{erster_alarm:,}".replace(",", "."), ha="right", va="top", color="#0b0b0b")

start, mitte = gleitend.iloc[999], gleitend.iloc[erster_alarm - 2]
ax.annotate(f"{start:.1f} °C".replace(".", ","), (1, start), (12, 70),
            color="#0b0b0b", arrowprops=dict(arrowstyle="-", color="#52514e"))
ax.annotate(f"{mitte:.1f} °C".replace(".", ","), (erster_alarm / 1000, mitte), (410, 70),
            color="#0b0b0b", arrowprops=dict(arrowstyle="-", color="#52514e"))

ax.set_title("Der Verschleiß ist im Trend sichtbar, bevor der Z-Score anschlägt",
             loc="left", fontsize=16, color="#0b0b0b", pad=14)
ax.set_xlabel("Messung (in Tausend)", color="#52514e")
ax.set_ylabel("Temperatur [°C]", color="#52514e")
ax.set_ylim(68, 102)
ax.set_xlim(0, 1000)
ax.grid(axis="y", color="#e6e5e0", lw=0.8)
ax.set_axisbelow(True)
for seite in ("top", "right", "left"):
    ax.spines[seite].set_visible(False)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.11), ncol=3, frameon=False)

fig.tight_layout()
fig.savefig(ordner / "V5_ZScore_vs_Trend.png")
print("Erster Alarm:", erster_alarm, "| Mittelwert:", round(start, 2), "→", round(mitte, 2))
