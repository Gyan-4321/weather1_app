import streamlit as st
import requests
import re
from dotenv import load_dotenv
import os

# ==============================
# LOAD ENV
# ==============================

load_dotenv()
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")

# ==============================
# PAGE CONFIG
# ==============================

st.set_page_config(
    page_title="Weather Assistant",
    page_icon="🌤️",
    layout="wide"
)

# Background Styling
st.markdown("""
<style>
.stApp {
    background: linear-gradient(to right, #74ebd5, #ACB6E5);
}
.weather-card {
    background: linear-gradient(135deg, #4facfe, #00f2fe);
    padding: 40px;
    border-radius: 20px;
    color: white;
    box-shadow: 0 15px 35px rgba(0,0,0,0.3);
    text-align: center;
}
.weather-title {
    font-size: 32px;
    font-weight: bold;
}
.weather-temp {
    font-size: 70px;
    font-weight: bold;
    margin: 10px 0;
}
.weather-desc {
    font-size: 22px;
    margin-bottom: 20px;
}
.weather-extra {
    font-size: 18px;
    margin: 5px 0;
}
</style>
""", unsafe_allow_html=True)

st.title("🌤️ India Weather Assistant")
st.write("Enter a weather question like: **Weather in Delhi**")

# ==============================
# WEATHER FUNCTION
# ==============================

def get_weather(city):
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city},IN&appid={OPENWEATHER_API_KEY}&units=metric"
    response = requests.get(url)

    if response.status_code != 200:
        return None

    data = response.json()

    return {
        "city": city.title(),
        "temp": data["main"]["temp"],
        "description": data["weather"][0]["description"].title(),
        "humidity": data["main"]["humidity"],
        "feels_like": data["main"]["feels_like"],
        "wind": data["wind"]["speed"]
    }

# ==============================
# CITY EXTRACTION
# ==============================

def extract_city(text):
    text = text.lower()
    match = re.search(r"in ([a-zA-Z ]+)", text)

    if not match:
        return None

    city = match.group(1)
    city = re.sub(r"\b(city|town|district|state)\b", "", city)

    return city.strip()

# ==============================
# INPUT
# ==============================

query = st.text_input("🔎 Ask about weather")

if query:

    city = extract_city(query)

    if not city:
        st.warning("⚠️ Please mention a city. Example: Weather in Mumbai")
    else:
        weather = get_weather(city)

        if not weather:
            st.error("❌ City not found. Please try again.")
        else:
            st.markdown(f"""
            <div class="weather-card">
                <div class="weather-title">🌍 Weather in {weather['city']}</div>
                <div class="weather-temp">{weather['temp']}°C</div>
                <div class="weather-desc">☁️ {weather['description']}</div>
                <hr style="border: 1px solid rgba(255,255,255,0.4);">
                <div class="weather-extra">🤒 Feels Like: {weather['feels_like']}°C</div>
                <div class="weather-extra">💧 Humidity: {weather['humidity']}%</div>
                <div class="weather-extra">🌬️ Wind Speed: {weather['wind']} m/s</div>
            </div>
            """, unsafe_allow_html=True)
