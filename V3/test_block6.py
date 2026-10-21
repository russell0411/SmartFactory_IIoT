# ==========================================
# Block 6: Zeitabhängige Alterung
# ==========================================

simulationsdauer = 100

for messung in range(simulationsdauer):

    alterungsgrad = messung / (simulationsdauer - 1)

    print(
        "Messung:", messung + 1,
        "| Alterungsgrad:", round(alterungsgrad * 100, 1), "%"
    )