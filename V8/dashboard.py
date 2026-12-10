# ==========================================
# SMART FACTORY - INDUSTRIAL IoT
# V8: PROFESSIONAL MONITORING DASHBOARD
# ==========================================

import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st
import plotly.graph_objects as go


# ==========================================
# BLOCK 1: KONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Smart Factory Monitoring",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="auto"
)


# ==========================================
# BLOCK 2: DESIGN
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #07111f;
    color: #ffffff;
}

section[data-testid="stSidebar"] {
    background-color: #0b1728;
    border-right: 1px solid #243650;
}

.block-container {
    padding-top: 4rem;
    padding-left: 2rem;
    padding-right: 2rem;
    padding-bottom: 3rem;
}

h1, h2, h3 {
    color: #ffffff;
}

.dashboard-card {
    background-color: #101e31;
    border: 1px solid #243650;
    border-radius: 12px;
    padding: 18px;
    min-height: 145px;
}

.dashboard-card.alarm {
    background-color: #3a1420;
    border-color: #ff4d4d;
}

.alarm .kpi-status {
    color: #ff8080;
}

.kpi-title {
    color: #8fa5bb;
    font-size: 14px;
    margin-bottom: 8px;
}

.kpi-value {
    color: #ffffff;
    font-size: 30px;
    font-weight: 700;
}

.kpi-unit {
    color: #71849b;
    font-size: 13px;
}

.kpi-status {
    color: #45e875;
    font-size: 14px;
    font-weight: 600;
    margin-top: 8px;
}

.section-title {
    color: #ffffff;
    font-size: 21px;
    font-weight: 600;
    margin-top: 25px;
    margin-bottom: 15px;
}

/* Schmales Fenster: Menü neben statt über dem Inhalt */
@media (min-width: 600px) and (max-width: 768px) {
    section[data-testid="stSidebar"][aria-expanded="true"] {
        min-width: 200px !important;
        width: 200px !important;
    }

    .stApp:has(section[data-testid="stSidebar"][aria-expanded="true"])
    [data-testid="stMain"] {
        padding-left: 200px;
    }
}

.machine-header {
    background-color: #101e31;
    border: 1px solid #243650;
    border-radius: 12px;
    padding: 18px 22px;
    margin-bottom: 20px;
}

.machine-name {
    font-size: 24px;
    font-weight: 700;
    color: #ffffff;
}

.machine-description {
    color: #8fa5bb;
    font-size: 14px;
}

.online-status {
    color: #45e875;
    font-weight: 700;
    font-size: 16px;
}

.warning-status {
    color: #ffc107;
    font-weight: 700;
    font-size: 16px;
}

.error-status {
    color: #ff4d4d;
    font-weight: 700;
    font-size: 16px;
}

.info-card {
    background-color: #101e31;
    border: 1px solid #243650;
    border-radius: 12px;
    padding: 18px;
}

.footer {
    color: #71849b;
    text-align: center;
    margin-top: 35px;
    padding-top: 15px;
}

div[data-testid="stMetric"] {
    background-color: #101e31;
    border: 1px solid #243650;
    border-radius: 12px;
    padding: 12px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# BLOCK 3: DATENBANK
# ==========================================

chemin_base = (
    Path(__file__).resolve().parent.parent
    / "V6"
    / "smart_factory.db"
)

try:

    verbindung = sqlite3.connect(chemin_base)

    daten = pd.read_sql_query(
        "SELECT * FROM MQTT_Messungen",
        verbindung
    )

    verbindung.close()

except Exception as fehler:

    st.error(f"Datenbank konnte nicht geladen werden: {fehler}")
    st.stop()


# ==========================================
# BLOCK 4: DATEN VORBEREITEN
# ==========================================

if not daten.empty:

    # Ältere Datenbanken kennen diese Spalten noch nicht
    if "Maschine" not in daten:
        daten["Maschine"] = "P-001"

    if "Lauf" not in daten:
        daten["Lauf"] = ""

    daten["Maschine"] = daten["Maschine"].fillna("P-001")
    daten["Lauf"] = daten["Lauf"].fillna("")

    maschine = st.sidebar.selectbox(
        "Maschine",
        sorted(daten["Maschine"].unique())
    )

    daten = daten[daten["Maschine"] == maschine]

    # Nur der neueste Lauf, sonst mischen sich alte und neue Messungen
    daten = daten[daten["Lauf"] == daten["Lauf"].max()]


if daten.empty:

    st.warning("Keine Messdaten in der Datenbank vorhanden.")
    st.stop()


daten["Zeit"] = pd.to_datetime(daten["Zeit"])

daten = daten.sort_values("Messung").reset_index(drop=True)

letzte_messung = daten.iloc[-1]

temperatur = letzte_messung["Temperatur"]
vibration = letzte_messung["Vibration"]
strom = letzte_messung["Strom"]
drehzahl = letzte_messung["Drehzahl"]
druck = letzte_messung["Druck"]

betriebszustand = letzte_messung["Betriebszustand"]

alterungsgrad = letzte_messung["Alterungsgrad"]


# ==========================================
# BLOCK 5: ANOMALIE-SCORE
# ==========================================

# Grenzwerte an einer einzigen Stelle: (Richtung, Wert)
GRENZWERTE = {
    "Temperatur": (">", 90),
    "Vibration": (">", 5),
    "Strom": (">", 13),
    "Drehzahl": ("<", 1350),
    "Druck": ("<", 4.3)
}


def ausserhalb(sensor, werte):
    richtung, grenze = GRENZWERTE[sensor]
    return werte > grenze if richtung == ">" else werte < grenze


daten["Anomalie_Score"] = sum(
    ausserhalb(sensor, daten[sensor]).astype(int)
    for sensor in GRENZWERTE
)


def karte(sensor):
    """CSS-Klasse und Text einer Sensorkarte."""
    if ausserhalb(sensor, letzte_messung[sensor]):
        return "dashboard-card alarm", "▲ außerhalb Grenzwert"
    return "dashboard-card", "● im Grenzbereich"


# ==========================================
# BLOCK 5b: AMPEL (STATUS AUS DEN MESSWERTEN)
# ==========================================
# Der Status kommt aus den Sensoren, nicht aus dem Label der Simulation.
# Entscheidung: ab 3 von 5 auffälligen Sensoren gilt die Maschine als kritisch.

GRENZE_WARNUNG = 1
GRENZE_KRITISCH = 3

aktueller_score = int(daten["Anomalie_Score"].iloc[-1])

if aktueller_score >= GRENZE_KRITISCH:
    status = "KRITISCH"
elif aktueller_score >= GRENZE_WARNUNG:
    status = "WARNUNG"
else:
    status = "NORMAL"


# ==========================================
# BLOCK 6: SIDEBAR / NAVIGATION
# ==========================================

with st.sidebar:

    st.markdown("# 🏭 SmartFactory")
    st.markdown("### Industrial IoT & AI")

    st.markdown("---")

    seite = st.radio(
        "Navigation",
        [
            "📊 Dashboard",
            "📡 Live Monitoring",
            "📈 Data Analysis",
            "🚨 Anomalies",
            "🗄️ Data Management",
            "📄 Reports"
        ],
        label_visibility="collapsed"
    )

    st.markdown("---")

    st.markdown("### Maschine")

    st.write(f"**{maschine}**")
    st.caption("Elektromotor + Kreiselpumpe")

    st.markdown("---")

    st.markdown("### System")

    st.caption("Industrial IoT")
    st.caption("MQTT → SQL → Python")

    st.markdown("---")

    st.caption("Smart Factory V8")


# ==========================================
# BLOCK 7: HEADER
# ==========================================

st.title("🏭 Smart Factory")

st.markdown(
    "Industrial IoT · Machine Monitoring · Data Analysis · Predictive Maintenance"
)


# ==========================================
# BLOCK 8: DASHBOARD
# ==========================================

if seite == "📊 Dashboard":

    st.markdown(
        f"""
        <div class="machine-header">

        <div class="machine-name">
        Pumpe {maschine}
        </div>

        <div class="machine-description">
        Elektromotor + Kreiselpumpe · Industrial IoT Monitoring
        </div>

        </div>
        """,
        unsafe_allow_html=True
    )


    # ======================================
    # SYSTEMSTATUS
    # ======================================

    if status == "NORMAL":

        status_text = "🟢 SYSTEM NORMAL"
        status_class = "online-status"

    elif status == "WARNUNG":

        status_text = f"🟡 WARNUNG: {aktueller_score} von 5 Sensoren auffällig"
        status_class = "warning-status"

    else:

        status_text = f"🔴 KRITISCH: {aktueller_score} von 5 Sensoren auffällig"
        status_class = "error-status"


    st.markdown(
        f"""
        <div class="{status_class}">
        {status_text}
        </div>
        """,
        unsafe_allow_html=True
    )


    # ======================================
    # SENSOR-KARTEN
    # ======================================

    st.markdown(
        '<div class="section-title">Aktuelle Sensordaten</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3, col4, col5 = st.columns(5)


    with col1:

        st.markdown(
            f"""
            <div class="{karte('Temperatur')[0]}">
            <div class="kpi-title">🌡️ TEMPERATUR</div>
            <div class="kpi-value">{temperatur:.1f}</div>
            <div class="kpi-unit">°C</div>
            <div class="kpi-status">{karte('Temperatur')[1]}</div>
            </div>
            """,
            unsafe_allow_html=True
        )


    with col2:

        st.markdown(
            f"""
            <div class="{karte('Vibration')[0]}">
            <div class="kpi-title">〰️ VIBRATION</div>
            <div class="kpi-value">{vibration:.2f}</div>
            <div class="kpi-unit">mm/s</div>
            <div class="kpi-status">{karte('Vibration')[1]}</div>
            </div>
            """,
            unsafe_allow_html=True
        )


    with col3:

        st.markdown(
            f"""
            <div class="{karte('Strom')[0]}">
            <div class="kpi-title">⚡ STROM</div>
            <div class="kpi-value">{strom:.2f}</div>
            <div class="kpi-unit">A</div>
            <div class="kpi-status">{karte('Strom')[1]}</div>
            </div>
            """,
            unsafe_allow_html=True
        )


    with col4:

        st.markdown(
            f"""
            <div class="{karte('Drehzahl')[0]}">
            <div class="kpi-title">🔄 DREHZAHL</div>
            <div class="kpi-value">{drehzahl:.0f}</div>
            <div class="kpi-unit">U/min</div>
            <div class="kpi-status">{karte('Drehzahl')[1]}</div>
            </div>
            """,
            unsafe_allow_html=True
        )


    with col5:

        st.markdown(
            f"""
            <div class="{karte('Druck')[0]}">
            <div class="kpi-title">💧 DRUCK</div>
            <div class="kpi-value">{druck:.2f}</div>
            <div class="kpi-unit">bar</div>
            <div class="kpi-status">{karte('Druck')[1]}</div>
            </div>
            """,
            unsafe_allow_html=True
        )


    # ======================================
    # SYSTEM KPI
    # ======================================

    st.markdown(
        '<div class="section-title">Systemübersicht</div>',
        unsafe_allow_html=True
    )

    kpi1, kpi2, kpi3, kpi4 = st.columns(4)

    with kpi1:

        st.metric(
            "Messungen",
            f"{len(daten):,}"
        )

    with kpi2:

        st.metric(
            "Alterungsgrad",
            f"{alterungsgrad * 100:.1f} %"
        )

    with kpi3:

        anzahl_anomalien = (
            daten["Anomalie_Score"] > 0
        ).sum()

        st.metric(
            "Anomalien",
            f"{anzahl_anomalien:,}"
        )

    with kpi4:

        st.metric(
            "Maschinenstatus",
            status
        )


    # ======================================
    # SENSORVERLÄUFE
    # ======================================

    st.markdown(
        '<div class="section-title">📈 Sensorverläufe</div>',
        unsafe_allow_html=True
    )

    diagramm = go.Figure()

    diagramm.add_trace(
        go.Scatter(
            x=daten["Zeit"],
            y=daten["Temperatur"],
            mode="lines",
            name="Temperatur"
        )
    )

    diagramm.add_trace(
        go.Scatter(
            x=daten["Zeit"],
            y=daten["Vibration"],
            mode="lines",
            name="Vibration",
            yaxis="y2"
        )
    )

    diagramm.update_layout(
        height=420,
        template="plotly_dark",
        paper_bgcolor="#07111f",
        plot_bgcolor="#101e31",
        yaxis=dict(
            title="Temperatur (°C)"
        ),
        yaxis2=dict(
            title="Vibration (mm/s)",
            overlaying="y",
            side="right"
        ),
        legend=dict(
            orientation="h"
        ),
        margin=dict(
            l=20,
            r=20,
            t=40,
            b=20
        )
    )

    st.plotly_chart(
        diagramm,
        use_container_width=True
    )


# ==========================================
# BLOCK 9: LIVE MONITORING
# ==========================================

elif seite == "📡 Live Monitoring":

    st.header("📡 Live Monitoring")

    if st.toggle("Automatisch aktualisieren (alle 2 s)", value=True):

        @st.fragment(run_every="2s")
        def takt():
            # Erster Aufruf: nur vormerken. Danach die Seite neu laden.
            if st.session_state.pop("takt_bereit", False):
                st.rerun()
            st.session_state["takt_bereit"] = True

        st.session_state.pop("takt_bereit", None)
        takt()

    st.caption(f"Letzte Messung: {letzte_messung['Zeit']:%d.%m.%Y %H:%M:%S}")

    st.caption(
        f"Aktueller Zustand der Maschine {maschine}"
    )


    if status == "NORMAL":

        st.success("🟢 NORMAL")

    elif status == "WARNUNG":

        st.warning(f"🟡 WARNUNG: {aktueller_score} von 5 Sensoren auffällig")

    else:

        st.error(f"🔴 KRITISCH: {aktueller_score} von 5 Sensoren auffällig")


    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Temperatur",
            f"{temperatur:.2f} °C"
        )

    with col2:

        st.metric(
            "Vibration",
            f"{vibration:.2f} mm/s"
        )

    with col3:

        st.metric(
            "Strom",
            f"{strom:.2f} A"
        )


    col4, col5, col6 = st.columns(3)

    with col4:

        st.metric(
            "Drehzahl",
            f"{drehzahl:.0f} U/min"
        )

    with col5:

        st.metric(
            "Druck",
            f"{druck:.2f} bar"
        )

    with col6:

        st.metric(
            "Messung",
            int(letzte_messung["Messung"])
        )


    st.subheader("Aktueller Sensorverlauf")

    live_daten = daten.tail(100)

    fig = go.Figure()

    for sensor in [
        "Temperatur",
        "Strom",
        "Vibration"
    ]:

        fig.add_trace(
            go.Scatter(
                x=live_daten["Zeit"],
                y=live_daten[sensor],
                mode="lines",
                name=sensor
            )
        )

    fig.update_layout(
        height=450,
        template="plotly_dark",
        paper_bgcolor="#07111f",
        plot_bgcolor="#101e31"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ==========================================
# BLOCK 10: DATA ANALYSIS
# ==========================================

elif seite == "📈 Data Analysis":

    st.header("📈 Data Analysis")

    st.caption(
        "Statistische Analyse der gespeicherten Maschinendaten"
    )


    variablen = [
        "Last",
        "Alterungsgrad",
        "Drehzahl",
        "Strom",
        "Temperatur",
        "Vibration",
        "Druck"
    ]

    statistik = daten[variablen].describe().T

    statistik = statistik[
        [
            "mean",
            "std",
            "min",
            "max"
        ]
    ]

    statistik.columns = [
        "Mittelwert",
        "Std. Abweichung",
        "Minimum",
        "Maximum"
    ]

    st.dataframe(
        statistik.round(2),
        use_container_width=True
    )


    st.subheader("Temperaturentwicklung")

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=daten["Zeit"],
            y=daten["Temperatur"],
            mode="lines",
            name="Temperatur"
        )
    )

    daten["Temperatur_Mittelwert"] = (
        daten["Temperatur"]
        .rolling(10)
        .mean()
    )

    fig.add_trace(
        go.Scatter(
            x=daten["Zeit"],
            y=daten["Temperatur_Mittelwert"],
            mode="lines",
            name="Rolling Mean"
        )
    )

    fig.update_layout(
        height=450,
        template="plotly_dark",
        paper_bgcolor="#07111f",
        plot_bgcolor="#101e31"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ==========================================
# BLOCK 11: ANOMALIES
# ==========================================

elif seite == "🚨 Anomalies":

    st.header("🚨 Anomaly Detection")

    st.caption(
        "Regelbasierte Erkennung auffälliger Maschinenzustände"
    )


    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Anomalische Messungen",
            int((daten["Anomalie_Score"] > 0).sum())
        )

    with col2:

        st.metric(
            "Kritische Messungen",
            int((daten["Anomalie_Score"] >= 3).sum())
        )

    with col3:

        st.metric(
            "Max. Anomalie-Score",
            int(daten["Anomalie_Score"].max())
        )


    st.subheader("Anomalie-Score Verlauf")

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=daten["Zeit"],
            y=daten["Anomalie_Score"],
            mode="lines",
            name="Anomalie-Score"
        )
    )

    fig.update_layout(
        height=400,
        template="plotly_dark",
        paper_bgcolor="#07111f",
        plot_bgcolor="#101e31",
        yaxis=dict(
            title="Score"
        )
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


    st.subheader("Letzte erkannte Anomalien")

    anomalien = daten[
        daten["Anomalie_Score"] > 0
    ].tail(20)

    if not anomalien.empty:

        st.dataframe(
            anomalien[
                [
                    "Zeit",
                    "Messung",
                    "Betriebszustand",
                    "Temperatur",
                    "Vibration",
                    "Strom",
                    "Drehzahl",
                    "Druck",
                    "Anomalie_Score"
                ]
            ],
            use_container_width=True
        )

    else:

        st.success(
            "Keine Anomalien erkannt."
        )


# ==========================================
# BLOCK 12: DATA MANAGEMENT
# ==========================================

elif seite == "🗄️ Data Management":

    st.header("🗄️ Data Management")

    st.caption(
        "Übersicht über die gespeicherten Maschinendaten"
    )


    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Datensätze",
            f"{len(daten):,}"
        )

    with col2:

        st.metric(
            "Erste Messung",
            int(daten["Messung"].min())
        )

    with col3:

        st.metric(
            "Letzte Messung",
            int(daten["Messung"].max())
        )


    st.subheader("Betriebszustände")

    zustandsverteilung = (
        daten["Betriebszustand"]
        .value_counts()
        .reset_index()
    )

    zustandsverteilung.columns = [
        "Betriebszustand",
        "Anzahl"
    ]

    st.dataframe(
        zustandsverteilung,
        use_container_width=True
    )


    st.subheader("Letzte Messdaten")

    st.dataframe(
        daten.tail(50),
        use_container_width=True
    )


# ==========================================
# BLOCK 13: REPORTS
# ==========================================

elif seite == "📄 Reports":

    st.header("📄 Reports")

    st.caption(
        "Zusammenfassung des aktuellen Maschinenzustands"
    )


    st.subheader("Maschinenbericht")

    st.markdown(
        f"""
        ### Pumpe {maschine}

        **Status (aus Messwerten):** {status}, Score {aktueller_score} von 5

        **Betriebszustand (laut Simulation):** {betriebszustand}

        **Letzte Messung:** {int(letzte_messung["Messung"])}

        **Temperatur:** {temperatur:.2f} °C

        **Vibration:** {vibration:.2f} mm/s

        **Strom:** {strom:.2f} A

        **Drehzahl:** {drehzahl:.2f} U/min

        **Druck:** {druck:.2f} bar

        **Alterungsgrad:** {alterungsgrad * 100:.1f} %
        """
    )


    st.subheader("Wartungsempfehlung")

    if status == "KRITISCH":

        st.error(
            "🔴 Kritischer Maschinenzustand. "
            "Technische Überprüfung erforderlich."
        )

    elif status == "WARNUNG":

        st.warning(
            "🟡 Ein Sensor ist auffällig. "
            "Maschinenzustand weiter überwachen."
        )

    else:

        st.success(
            "🟢 Maschine läuft aktuell stabil."
        )


    st.subheader("IoT-Datenfluss")

    st.markdown(
        """
        🏭 **Maschine**

        ↓

        🌡️ **Virtuelle Sensoren**

        ↓

        📡 **MQTT**

        ↓

        🗄️ **SQLite**

        ↓

        🐍 **Python / Pandas**

        ↓

        🚨 **Anomaly Detection**

        ↓

        📊 **Dashboard**
        """
    )


# ==========================================
# BLOCK 14: FOOTER
# ==========================================

st.markdown("---")

st.markdown(
    """
    <div class="footer">
    Smart Factory · Industrial IoT · Data Analytics · Predictive Maintenance
    </div>
    """,
    unsafe_allow_html=True
)
