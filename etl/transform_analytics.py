"""Transform staging data into analytics table.

This script reads from `staging_weather`, computes per-city aggregates and
upserts them into `weather_analytics`. It is idempotent via ON CONFLICT upsert.
"""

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


def transform_and_upsert():
    """Compute aggregates from staging and upsert into analytics table."""
    query = "SELECT city, temperature, humidity, wind_speed FROM staging_weather"

    df = pd.read_sql(query, engine)

    if df.empty:
        print("Aucune donnée dans staging_weather — transformation sautée")
        return

    agg = df.groupby("city").agg(
        avg_temperature=("temperature", "mean"),
        avg_humidity=("humidity", "mean"),
        avg_wind_speed=("wind_speed", "mean")
    ).reset_index()

    upsert_sql = text(
        """
        INSERT INTO weather_analytics (city, avg_temperature, avg_humidity, avg_wind_speed, calculation_date)
        VALUES (:city, :avg_temperature, :avg_humidity, :avg_wind_speed, now()::date)
        ON CONFLICT (city, calculation_date) DO UPDATE
        SET avg_temperature = EXCLUDED.avg_temperature,
            avg_humidity = EXCLUDED.avg_humidity,
            avg_wind_speed = EXCLUDED.avg_wind_speed;
        """
    )

    with engine.begin() as conn:
        for _, row in agg.iterrows():
            params = {
                "city": row["city"],
                "avg_temperature": float(row["avg_temperature"]),
                "avg_humidity": float(row["avg_humidity"]),
                "avg_wind_speed": float(row["avg_wind_speed"]),
            }
            conn.execute(upsert_sql, params)

    print("Table `weather_analytics` mise à jour.")


if __name__ == "__main__":
    transform_and_upsert()
