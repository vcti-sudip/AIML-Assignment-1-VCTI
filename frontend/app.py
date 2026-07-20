import os

import pandas as pd
import requests
import streamlit as st


DEFAULT_BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")


def configured_backend_url() -> str:
    """Use a Community Cloud secret when available, otherwise an environment variable."""
    try:
        return str(st.secrets["BACKEND_URL"])
    except (FileNotFoundError, KeyError):
        return DEFAULT_BACKEND_URL

st.set_page_config(page_title="California House Price Predictor", page_icon="🏠", layout="centered")
st.title("California House Price Predictor")
st.caption("Enter property-area details to get a prediction from the Random Forest API.")

with st.sidebar:
    st.header("Connection")
    backend_url = st.text_input("FastAPI URL", value=configured_backend_url()).rstrip("/")
    st.caption("The model stays on the backend; the browser never receives the `.pkl` file.")

with st.form("prediction_form"):
    income_col, age_col = st.columns(2)
    with income_col:
        median_income = st.number_input(
            "Median income", min_value=0.01, value=3.87, step=0.01,
            help="California Housing dataset units: tens of thousands of US dollars.",
        )
    with age_col:
        housing_median_age = st.number_input("Median housing age", min_value=1.0, max_value=60.0, value=29.0)

    rooms_col, longitude_col, latitude_col = st.columns(3)
    with rooms_col:
        total_rooms = st.number_input("Total rooms", min_value=1.0, value=2636.0, step=1.0)
    with longitude_col:
        longitude = st.number_input("Longitude", min_value=-125.0, max_value=-114.0, value=-119.57, step=0.01, format="%.4f")
    with latitude_col:
        latitude = st.number_input("Latitude", min_value=32.0, max_value=43.0, value=35.63, step=0.01, format="%.4f")

    submitted = st.form_submit_button("Predict house price", type="primary")

location = pd.DataFrame({"latitude": [latitude], "longitude": [longitude]})
st.subheader("Selected location")
st.map(location, latitude="latitude", longitude="longitude", zoom=6)
st.caption(f"Latitude: {latitude:.4f}  |  Longitude: {longitude:.4f}")

if submitted:
    payload = {
        "median_income": median_income,
        "housing_median_age": housing_median_age,
        "total_rooms": total_rooms,
        "longitude": longitude,
        "latitude": latitude,
    }
    try:
        response = requests.post(f"{backend_url}/predict", json=payload, timeout=20)
        response.raise_for_status()
        result = response.json()
    except requests.RequestException as exc:
        st.error(f"Could not reach the prediction API: {exc}")
    else:
        st.success("Prediction complete")
        st.metric("Estimated house price", f"${result['predicted_house_price']:,.0f}")
