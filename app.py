import streamlit as st
import joblib
import numpy as np
import requests
import pandas as pd
from datetime import datetime

# 1. Load the Brain
model = joblib.load('energy_model.pkl')

# Replace with your actual API key
API_KEY = "99dca8b33356ea19b089e0e5ae9d94ec"

# 2. Sidebar - Advanced Location & Time Inputs
st.sidebar.title("📍 Regional Command Center")
loc_type = st.sidebar.radio("Location Mode", ["By City Name", "By GPS Coordinates"])

if loc_type == "By City Name":
    location = st.sidebar.text_input("Region/City", "Vijayawada")
    weather_url = f"http://api.openweathermap.org/data/2.5/forecast?q={location}&appid={API_KEY}&units=metric"
else:
    lat = st.sidebar.number_input("Latitude", value=16.50, format="%.4f")
    lon = st.sidebar.number_input("Longitude", value=80.64, format="%.4f")
    weather_url = f"http://api.openweathermap.org/data/2.5/forecast?lat={lat}&lon={lon}&appid={API_KEY}&units=metric"

target_date = st.sidebar.date_input("Schedule Date")
target_time = st.sidebar.time_input("Schedule Time")

# 3. Main Dashboard UI
st.title("🛡️ Energy Resilience & Disaster AI")
st.markdown(f"**Target Source:** Selected Energy Type")
source = st.selectbox("Choose Resource", ["Solar Panels", "Wind Turbines", "Thermal Plant"])

if st.button("Run Real-Time Analysis"):
    response = requests.get(weather_url).json()
    
    if response.get("cod") == "200":
        # Data mapping
        found_data = response['list'][0]
        temp = found_data['main']['temp']
        wind = found_data['wind']['speed']
        clouds = found_data['clouds']['all']
        weather_desc = found_data['weather'][0]['main']
        
        # Display Location on Map
        map_lat = response['city']['coord']['lat']
        map_lon = response['city']['coord']['lon']
        st.map(pd.DataFrame({'lat': [map_lat], 'lon': [map_lon]}))

        # --- DISASTER & SAFETY BRAIN ---
        is_shutdown = wind > 25 or weather_desc in ["Thunderstorm", "Tornado", "Squall"]
        cooling_bonus = 1.05 if (temp > 25 and wind > 5) else 1.0
        
        if is_shutdown:
            st.error(f"🚨 DISASTER ALERT: {weather_desc} with winds of {wind}m/s.")
            st.warning("SYSTEM SHUTDOWN: High risk of tsunami/cyclone damage. All equipment locked.")
            prediction = 0
        else:
            # Predict using the saved ML brain
            base_pred = model.predict(np.array([[100-clouds, wind, temp]]))[0]
            prediction = base_pred * cooling_bonus
            st.success(f"✅ Safe Operation: Predicted {source} Output is {prediction:.2f} kWh")
            if cooling_bonus > 1:
                st.info("❄️ Thermal Bonus: Wind is currently cooling the panels (+5% efficiency).")

        # Visual Details for the Region
        st.write("---")
        col1, col2, col3 = st.columns(3)
        col1.metric("Sun Intensity", f"{100-clouds}%")
        col2.metric("Wind Speed", f"{wind} m/s")
        col3.metric("Air Temp", f"{temp}°C")
        
    else:
        st.error("Invalid API Key or Location. Please check settings.")