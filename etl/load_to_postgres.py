import pandas as pd
from sqlalchemy import create_engine, text

DB_USER = "weather_user"
DB_PASSWORD = "weather_password"
DB_HOST = "localhost"
DB_PORT = "5434"
DB_NAME = "weather_db"

engine = create_engine(
    f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

df = pd.read_csv("weather_data.csv")
df = df.rename(columns={"time": "observation_time"})

insert_sql = text(
    """
    INSERT INTO staging_weather (city, observation_time, temperature, humidity, wind_speed, loaded_at)
    VALUES (:city, :observation_time, :temperature, :humidity, :wind_speed, now())
    ON CONFLICT (city, observation_time) DO UPDATE
    SET temperature = EXCLUDED.temperature,
        humidity = EXCLUDED.humidity,
        wind_speed = EXCLUDED.wind_speed,
        loaded_at = now();
    """
)

rows = df.to_dict(orient="records")

with engine.begin() as conn:
    for r in rows:
        params = {
            "city": r.get("city"),
            "observation_time": r.get("observation_time"),
            "temperature": r.get("temperature"),
            "humidity": r.get("humidity"),
            "wind_speed": r.get("wind_speed"),
        }
        conn.execute(insert_sql, params)

print("Données upsertées dans staging_weather")