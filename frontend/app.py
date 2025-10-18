# frontend/app.py
import streamlit as st
import pandas as pd
import requests
from datetime import datetime
import plotly.express as px

API_URL = "http://127.0.0.1:5000/patients"

# Load data from Flask API
@st.cache_data
def load_data():
    r = requests.get(API_URL)
    if r.status_code == 200:
        return pd.DataFrame(r.json())
    else:
        st.error("Failed to load data.")
        return pd.DataFrame()

df = load_data()

st.title("🏥 Health Data Dashboard")

# Filters in sidebar
st.sidebar.header("Filters")
min_age = st.sidebar.slider("Minimum Age", 0, 100, 0)
selected_genders = st.sidebar.multiselect("Select Genders", ["Male", "Female"], default=["Male", "Female"])

filtered_df = df[(df["age"] >= min_age) & (df["gender"].isin(selected_genders))]

# KPIs
st.metric("Total Patients", len(filtered_df))
st.metric("Average Age", f"{filtered_df['age'].mean():.1f}")
st.metric("Average Cholesterol", f"{filtered_df['cholesterol'].mean():.1f}")

# Charts
st.subheader("Cholesterol Distribution")
fig1 = px.histogram(filtered_df, x="cholesterol", nbins=30, title="Cholesterol Levels")
st.plotly_chart(fig1)

st.subheader("Gender Distribution")
fig2 = px.pie(filtered_df, names="gender", title="Gender Split")
st.plotly_chart(fig2)

# Data table
st.subheader("Patient Records")
st.dataframe(filtered_df)

# Last updated caption
st.caption(f"Last Updated: {datetime.now().strftime('%B %d, %Y, %I:%M %p')}")


# ---- Patient Data Form ----
with st.form("patient_form"):
    st.subheader("Enter Patient Details")
    name = st.text_input("Patient Name")
    age = st.number_input("Age", min_value=1, max_value=120)
    gender = st.selectbox("Gender", ["Male", "Female"])
    bp_systolic = st.number_input("BP Systolic", min_value=50, max_value=250)
    bp_diastolic = st.number_input("BP Diastolic", min_value=30, max_value=150)
    cholesterol = st.number_input("Cholesterol (mg/dL)", min_value=50.0, max_value=400.0, step=0.1)
    glucose = st.number_input("Glucose (mg/dL)", min_value=50.0, max_value=300.0, step=0.1)
    height = st.number_input("Height (cm)", min_value=50.0, max_value=250.0, step=0.1)
    weight = st.number_input("Weight (kg)", min_value=1.0, max_value=200.0, step=0.1)
    symptoms = st.text_area("Symptoms")
    
    submitted = st.form_submit_button("Submit")

if submitted:
    payload = {
        "name": name,
        "age": age,
        "gender": gender,
        "bp_systolic": bp_systolic,
        "bp_diastolic": bp_diastolic,
        "cholesterol": cholesterol,
        "glucose": glucose,
        "height": height,
        "weight": weight,
        "symptoms": symptoms
    }
    res = requests.post(API_URL, json=payload)
    if res.status_code == 201:
        st.success("✅ Patient data saved!")
    else:
        st.error("❌ Failed to save patient data.")
