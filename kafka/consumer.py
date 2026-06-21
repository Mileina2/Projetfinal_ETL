"""Kafka consumer that upserts incoming weather messages into staging table.

This consumer listens to `weather_topic` and writes records into the
`staging_weather` table using an idempotent upsert (ON CONFLICT DO UPDATE).
"""

import json
from kafka import KafkaConsumer
from sqlalchemy import create_engine, text

# Database connection configuration (adjust for containerized environment)
DB_USER = "weather_user"
DB_PASSWORD = "weather_password"
DB_HOST = "localhost"
DB_PORT = "5434"
DB_NAME = "weather_db"

engine = create_engine(
    f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)


consumer = KafkaConsumer(
    "weather_topic",
    bootstrap_servers="localhost:9092",
    api_version=(2, 8, 0),
    auto_offset_reset="earliest",
    enable_auto_commit=True,
    group_id="weather_consumer_group",
    value_deserializer=lambda value: json.loads(value.decode("utf-8"))
)

print("Consumer Kafka démarré")

# Upsert query ensures idempotence on (city, observation_time)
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


def run_consumer():
    """Run the Kafka consumer loop and upsert messages into Postgres."""
    for message in consumer:
        weather_data = message.value

        params = {
            "city": weather_data.get("city"),
            "observation_time": weather_data.get("time"),
            "temperature": weather_data.get("temperature"),
            "humidity": weather_data.get("humidity"),
            "wind_speed": weather_data.get("wind_speed"),
        }

        try:
            with engine.begin() as conn:
                conn.execute(insert_sql, params)
            print(f"Upsert effectué pour {params['city']} @ {params['observation_time']}")
        except Exception as e:
            # Log and continue; in production use structured logging and retries
            print("Erreur lors de l'insertion :", e)


if __name__ == "__main__":
    run_consumer()