import streamlit as st
import requests
import os
import re
import pandas as pd
from openai import AzureOpenAI
from dotenv import load_dotenv

# Load values from .env file
load_dotenv()

# ==============================
# CONFIG
# ==============================

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")
AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
AZURE_OPENAI_DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT")

client = AzureOpenAI(
    api_key=AZURE_OPENAI_API_KEY,
    api_version="2024-02-01",
    azure_endpoint=AZURE_OPENAI_ENDPOINT
)

st.set_page_config(page_title="AI Weather Assistant", layout="wide")
st.title("🌤️ Your Weather Assistant")

# ==============================
# WEATHER FUNCTION
# ==============================

def get_weather(city):
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={OPENWEATHER_API_KEY}&units=metric"
    response = requests.get(url)
    if response.status_code != 200:
        return None
    return response.json()

# ==============================
# AI RESPONSE FUNCTION
# ==============================

def generate_ai_response(user_query, weather_data):
    prompt = f"""
    User asked: {user_query}

    Weather data:
    Temperature: {weather_data['main']['temp']}°C
    Description: {weather_data['weather'][0]['description']}
    Humidity: {weather_data['main']['humidity']}%
    Wind Speed: {weather_data['wind']['speed']} m/s

    Provide a friendly weather explanation.
    """

    response = client.chat.completions.create(
        model=AZURE_OPENAI_DEPLOYMENT,
        messages=[
            {"role": "system", "content": "You are a helpful weather assistant."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.7
    )

    return response.choices[0].message.content

# ==============================
# CITY EXTRACTION
# ==============================

def extract_city(text):
    match = re.search(r"in ([a-zA-Z ]+)", text.lower())
    return match.group(1).strip() if match else None

# ==============================
# UI INPUT
# ==============================

query = st.text_input("Ask about weather (Example: weather in Delhi)")

display_mode = st.radio(
    "Select Display Mode:",
    ["AI Explanation", "Key-Value Format", "Both"],
    horizontal=True
)

if query:

    city = extract_city(query)

    if not city:
        st.warning("Please mention a city. Example: Weather in Delhi")
    else:
        weather = get_weather(city)

        if not weather:
            st.error("City not found.")
        else:

            # Key-Value Data
            weather_output = {
                "City": weather["name"],
                "Temperature (°C)": weather["main"]["temp"],
                "Condition": weather["weather"][0]["description"].title(),
                "Humidity (%)": weather["main"]["humidity"],
                "Wind Speed (m/s)": weather["wind"]["speed"]
            }

            # ==============================
            # DISPLAY BASED ON MODE
            # ==============================

            if display_mode == "AI Explanation":
                ai_reply = generate_ai_response(query, weather)
                st.success(ai_reply)

            elif display_mode == "Key-Value Format":
                st.subheader("📋 Weather Details")
                for key, value in weather_output.items():
                    st.write(f"**{key} :** {value}")

            elif display_mode == "Both":
                st.subheader("📋 Weather Details")
                for key, value in weather_output.items():
                    st.write(f"**{key} :** {value}")

                st.markdown("---")
                st.subheader("🧠 AI Explanation")
                ai_reply = generate_ai_response(query, weather)
                st.success(ai_reply)
