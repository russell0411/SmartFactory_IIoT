# ==========================================
# SMART FACTORY - MACHINE LEARNING
# V9 - KLASSIFIKATION DES MASCHINENZUSTANDS
# Datensatz: V4 - 1.000.000 Messungen
# ==========================================

from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import joblib

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay
)


# ==========================================
# BLOCK 1 - DATEIPFADE
# ==========================================

print("=" * 65)
print("SMART FACTORY - MACHINE LEARNING")
print("V9 - KLASSIFIKATION DES MASCHINENZUSTANDS")
print("=" * 65)

projekt_pfad = Path(__file__).resolve().parent.parent

csv_pfad = projekt_pfad / "V4" / "maschinen_daten_1M.csv"

modell_pfad = (
    Path(__file__).resolve().parent
    / "machine_learning_model.pkl"
)

print("\nCSV-Datei:")
print(csv_pfad)


# ==========================================
# BLOCK 2 - 1.000.000 DATEN LADEN
# ==========================================

print("\n=== DATEN LADEN ===")

daten = pd.read_csv(csv_pfad)

print("Datensatz erfolgreich geladen.")
print("Anzahl Datensätze:", len(daten))
print("Anzahl Spalten:", len(daten.columns))

print("\nSpalten:")
print(daten.columns.tolist())


# ==========================================
# BLOCK 3 - DATEN KONTROLLIEREN
# ==========================================

print("\n=== DATENKONTROLLE ===")

print("\nFehlende Werte:")
print(daten.isnull().sum())

print("\nBetriebszustände:")
print(daten["Betriebszustand"].value_counts())

print("\nDatentypen:")
print(daten.dtypes)


# ==========================================
# BLOCK 4 - FEATURES UND TARGET
# ==========================================

# Nur echte Sensoren. "Last" und "Alterungsgrad" sind Vorgaben der
# Simulation und verraten den Betriebszustand fast direkt.
features = [
    "Drehzahl",
    "Strom",
    "Temperatur",
    "Vibration",
    "Druck"
]

features_mit_vorgaben = ["Last", "Alterungsgrad"] + features

target = "Betriebszustand"

X = daten[features]
y = daten[target]

print("\n=== MACHINE-LEARNING-DATENSATZ ===")

print("\nFeatures:")
for feature in features:
    print("-", feature)

print("\nTarget:")
print("-", target)

print("\nGesamte Daten:")
print(len(X))


# ==========================================
# BLOCK 5 - TRAIN / TEST SPLIT
# ==========================================

print("\n=== TRAIN / TEST SPLIT ===")

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("Gesamter Datensatz:", len(X))
print("Training:", len(X_train))
print("Test:", len(X_test))

print("\nTraining - Klassenverteilung:")
print(y_train.value_counts())

print("\nTest - Klassenverteilung:")
print(y_test.value_counts())


# ==========================================
# BLOCK 6 - RANDOM FOREST
# ==========================================

print("\n=== MACHINE-LEARNING-MODELL ===")

modell = RandomForestClassifier(
    n_estimators=200,
    random_state=42,
    n_jobs=-1,
    class_weight="balanced",
    min_samples_leaf=20
)

print("Modell:")
print("Random Forest")
print("Anzahl Bäume:", 200)


# ==========================================
# BLOCK 7 - TRAINING
# ==========================================

print("\n=== MODELLTRAINING ===")
print("Training gestartet...")

modell.fit(
    X_train,
    y_train
)

print("Training abgeschlossen.")


# ==========================================
# BLOCK 8 - VORHERSAGEN
# ==========================================

print("\n=== VORHERSAGEN ===")

y_pred = modell.predict(X_test)

print("Vorhersagen abgeschlossen.")


# ==========================================
# BLOCK 9 - MODELLBEWERTUNG
# ==========================================

print("\n=== MODELLBEWERTUNG ===")

genauigkeit = accuracy_score(
    y_test,
    y_pred
)

print(
    f"\nAccuracy: {genauigkeit * 100:.2f} %"
)

print("\nClassification Report:")

print(
    classification_report(
        y_test,
        y_pred
    )
)


# ==========================================
# BLOCK 9b - VERGLEICH: WIE LEICHT IST DIE AUFGABE?
# ==========================================

print("\n=== VERGLEICH ===")

# Einfache Regel ohne Machine Learning: nur die Last ansehen
regel = daten.loc[X_test.index, "Last"].map(
    lambda last: (
        "NORMALBETRIEB" if last < 72.5
        else "BELASTET" if last < 90
        else "FEHLER"
    )
)

# Dasselbe Verfahren, aber mit Last und Alterungsgrad
modell_vorgaben = RandomForestClassifier(
    n_estimators=200,
    random_state=42,
    n_jobs=-1,
    class_weight="balanced"
)
modell_vorgaben.fit(
    daten.loc[X_train.index, features_mit_vorgaben],
    y_train
)
pred_vorgaben = modell_vorgaben.predict(
    daten.loc[X_test.index, features_mit_vorgaben]
)

print(f"Nur eine Regel auf der Last:  {accuracy_score(y_test, regel) * 100:.2f} %")
print(f"Mit Last und Alterungsgrad:   {accuracy_score(y_test, pred_vorgaben) * 100:.2f} %")
print(f"Nur die 5 Sensoren:           {genauigkeit * 100:.2f} %")


# ==========================================
# BLOCK 10 - CONFUSION MATRIX
# ==========================================

print("\n=== CONFUSION MATRIX ===")

matrix = confusion_matrix(
    y_test,
    y_pred
)

print(matrix)

anzeige = ConfusionMatrixDisplay(
    confusion_matrix=matrix,
    display_labels=modell.classes_
)

anzeige.plot()

plt.title(
    "Smart Factory - Machine Learning\n"
    "Konfusionsmatrix"
)

plt.tight_layout()


# ==========================================
# BLOCK 11 - FEATURE IMPORTANCE
# ==========================================

print("\n=== FEATURE IMPORTANCE ===")

importances = modell.feature_importances_

feature_importance = pd.DataFrame({
    "Feature": features,
    "Wichtigkeit": importances
})

feature_importance = feature_importance.sort_values(
    "Wichtigkeit",
    ascending=False
)

print(
    feature_importance.to_string(
        index=False
    )
)


# ==========================================
# BLOCK 12 - FEATURE-IMPORTANCE-DIAGRAMM
# ==========================================

plt.figure(figsize=(9, 5))

plt.barh(
    feature_importance["Feature"],
    feature_importance["Wichtigkeit"]
)

plt.xlabel("Relative Wichtigkeit")
plt.ylabel("Sensor / Variable")

plt.title(
    "Feature Importance - Maschinenzustand"
)

plt.gca().invert_yaxis()

plt.tight_layout()


# ==========================================
# BLOCK 13 - MODELL SPEICHERN
# ==========================================

print("\n=== MODELL SPEICHERN ===")

joblib.dump(
    modell,
    modell_pfad
)

print("Modell gespeichert:")
print(modell_pfad)


# ==========================================
# BLOCK 14 - BEISPIELVORHERSAGE
# ==========================================

print("\n=== BEISPIELVORHERSAGE ===")

beispiel = pd.DataFrame([
    {
        "Last": 85.0,
        "Alterungsgrad": 50.0,
        "Drehzahl": 1450.0,
        "Strom": 12.0,
        "Temperatur": 82.0,
        "Vibration": 3.5,
        "Druck": 4.6
    }
])

vorhersage = modell.predict(
    beispiel[features]
)

wahrscheinlichkeiten = modell.predict_proba(
    beispiel[features]
)

print(
    "\nVorhergesagter Maschinenzustand:",
    vorhersage[0]
)

print("\nWahrscheinlichkeiten:")

for klasse, wahrscheinlichkeit in zip(
    modell.classes_,
    wahrscheinlichkeiten[0]
):
    print(
        f"{klasse:15} : "
        f"{wahrscheinlichkeit * 100:.2f} %"
    )


# ==========================================
# BLOCK 15 - ABSCHLUSS
# ==========================================

print("\n" + "=" * 65)
print("V9 MACHINE LEARNING ABGESCHLOSSEN")
print("=" * 65)

plt.show()
