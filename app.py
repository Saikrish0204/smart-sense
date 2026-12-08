import streamlit as st
import sqlite3
import random
import time
from datetime import datetime
import plotly.graph_objects as go

st.set_page_config(page_title="SmartSense", page_icon="🌡️", layout="wide")
st.title("🌡️ SmartSense - Intelligent Sensor Monitoring System")
st.caption("IoT-style Dashboard | Prototype with Simulated Sensor Data | By Saikrish0204")

conn = sqlite3.connect('smartsense.db', check_same_thread=False)
c = conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS readings
             (time TEXT, temperature REAL, humidity REAL, light REAL)''')
conn.commit()

def add_reading(temp, hum, light):
    now = datetime.now().strftime("%H:%M:%S")
    c.execute("INSERT INTO readings VALUES (?,?,?,?)", (now, temp, hum, light))
    conn.commit()
    return now

def get_data():
    c.execute("SELECT * FROM readings ORDER BY rowid DESC LIMIT 100")
    rows = c.fetchall()
    return list(reversed(rows))

st.sidebar.header("⚙️ Settings")
st.sidebar.info("This version uses SIMULATED data for testing. Hardware integration with ESP32 is a future improvement.")

temp_limit = st.sidebar.slider("Temperature Alert (°C)", 25, 45, 35)
hum_limit = st.sidebar.slider("Humidity Alert (%)", 50, 90, 70)
light_limit = st.sidebar.slider("Light Alert (lux)", 500, 1000, 800)
auto_refresh = st.sidebar.checkbox("Auto-refresh every 3 sec", value=True)

if st.sidebar.button("Generate New Reading"):
    add_reading(round(random.uniform(20, 40), 2),
                round(random.uniform(30, 80), 2),
                round(random.uniform(100, 1000), 2))
    st.rerun()

if st.sidebar.button("Clear Database"):
    c.execute("DELETE FROM readings")
    conn.commit()
    st.rerun()

if auto_refresh:
    add_reading(round(random.uniform(20, 40), 2),
                round(random.uniform(30, 80), 2),
                round(random.uniform(100, 1000), 2))
    time.sleep(3)
    st.rerun()

data = get_data()

if data:
    latest = data[-1]
    st.subheader("📊 Live Readings")
    col1, col2, col3 = st.columns(3)
    col1.metric("Temperature", f"{latest[1]} °C")
    col2.metric("Humidity", f"{latest[2]} %")
    col3.metric("Light Intensity", f"{latest[3]} lux")

    alerts = []
    if latest[1] > temp_limit:
        alerts.append(f"🔴 Temperature {latest[1]}°C crossed {temp_limit}°C")
    if latest[2] > hum_limit:
        alerts.append(f"🔴 Humidity {latest[2]}% crossed {hum_limit}%")
    if latest[3] > light_limit:
        alerts.append(f"🔴 Light {latest[3]} lux crossed {light_limit} lux")

    if alerts:
        for a in alerts:
            st.error(a)
    else:
        st.success("✅ All sensor values are within safe limits")

    times = [r[0] for r in data]
    temps = [r[1] for r in data]
    hums = [r[2] for r in data]
    lights = [r[3] for r in data]

    st.subheader("📈 Historical Data")
    fig1 = go.Figure()
    fig1.add_trace(go.Scatter(x=times, y=temps, mode='lines+markers', name='Temperature'))
    fig1.update_layout(title='Temperature Over Time', xaxis_title='Time', yaxis_title='°C')
    st.plotly_chart(fig1, use_container_width=True)

    fig2 = go.Figure()
    fig2.add_trace(go.Scatter(x=times, y=hums, mode='lines', name='Humidity'))
    fig2.add_trace(go.Scatter(x=times, y=lights, mode='lines', name='Light'))
    fig2.update_layout(title='Humidity & Light Over Time')
    st.plotly_chart(fig2, use_container_width=True)

    st.subheader("📋 Recent Data")
    st.write("Time | Temp | Humidity | Light")
for r in data[-10:]:
    st.write(f"{r[0]} | {r[1]} °C | {r[2]} % | {r[3]} lux")
    

    csv_text = "time,temperature,humidity,light\n"
    for r in data:
        csv_text += f"{r[0]},{r[1]},{r[2]},{r[3]}\n"
    st.download_button("Download CSV", csv_text, "smartsense_data.csv", "text/csv")
else:
    st.info("No data yet. Click 'Generate New Reading' in sidebar.")