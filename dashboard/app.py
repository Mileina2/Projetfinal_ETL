"""Streamlit dashboard to visualize weather analytics stored in Postgres.

This app queries the `weather_analytics` table and shows multiple visualizations
that are useful during demo and validation.
"""

import pandas as pd
import streamlit as st
import plotly.express as px
from sqlalchemy import create_engine


# Database configuration (adjust for Docker containers if necessary)
DB_USER = "weather_user"
DB_PASSWORD = "weather_password"
DB_HOST = "localhost"
DB_PORT = "5434"
DB_NAME = "weather_db"

engine = create_engine(
    f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)


st.set_page_config(
    page_title="Weather Monitoring Dashboard",
    layout="wide"
)


st.title("Weather Monitoring Dashboard")
st.write("Real-time weather analytics from Open-Meteo API")


query = """
SELECT 
    city,
    avg_temperature,
    avg_humidity,
    avg_wind_speed,
    calculation_date
FROM weather_analytics
ORDER BY city;
"""


# Load analytics into pandas DataFrame
df = pd.read_sql(query, engine)

if df.empty:
    st.warning("Aucune donnée analytique disponible — lancez le pipeline ou attendez la première exécution.")
    df_filtered = df
else:
    last_update = df["calculation_date"].max()
    st.info(f"Dernière mise à jour : {last_update}")

    # allow selecting cities to focus the visualizations
    selected_cities = st.multiselect(
        "Choisir les villes à afficher",
        options=df["city"].unique(),
        default=list(df["city"].unique())
    )

    df_filtered = df[df["city"].isin(selected_cities)]


st.subheader("Weather Analytics Table")
st.dataframe(df_filtered)


col1, col2, col3 = st.columns(3)

# Key metrics
col1.metric("Average Temperature", f"{df_filtered['avg_temperature'].mean():.1f} °C")
col2.metric("Average Humidity", f"{df_filtered['avg_humidity'].mean():.1f} %")
col3.metric("Average Wind Speed", f"{df_filtered['avg_wind_speed'].mean():.1f} km/h")


# Multiple visualizations for the demo
fig_temp = px.bar(
    df_filtered,
    x="city",
    y="avg_temperature",
    title="Average Temperature by City"
)

st.plotly_chart(fig_temp, use_container_width=True)

fig_humidity = px.bar(
    df_filtered,
    x="city",
    y="avg_humidity",
    title="Average Humidity by City"
)

st.plotly_chart(fig_humidity, use_container_width=True)

fig_wind = px.bar(
    df_filtered,
    x="city",
    y="avg_wind_speed",
    title="Average Wind Speed by City"
)

st.plotly_chart(fig_wind, use_container_width=True)

fig_pie = px.pie(
    df_filtered,
    values="avg_temperature",
    names="city",
    title="Temperature Distribution"
)

st.plotly_chart(fig_pie, use_container_width=True)

fig_scatter = px.scatter(
    df_filtered,
    x="avg_humidity",
    y="avg_temperature",
    color="city",
    size="avg_wind_speed",
    title="Temperature vs Humidity"
)

st.plotly_chart(fig_scatter, use_container_width=True)

df_melted = df_filtered.melt(
    id_vars="city",
    value_vars=["avg_temperature", "avg_humidity", "avg_wind_speed"],
    var_name="indicator",
    value_name="value"
)

fig_compare = px.bar(
    df_melted,
    x="city",
    y="value",
    color="indicator",
    barmode="group",
    title="Comparison of Weather Indicators by City"
)

st.plotly_chart(fig_compare, use_container_width=True)