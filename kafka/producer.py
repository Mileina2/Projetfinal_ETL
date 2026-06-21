"""Kafka producer: read `weather_data.csv` and publish messages to Kafka.

This module is a simple CSV-to-Kafka producer used for demos and local testing.
It serializes rows as JSON and sends them to the `weather_topic` topic.
"""

import json
import pandas as pd
from kafka import KafkaProducer


# Create Kafka producer (serialize to JSON)
producer = KafkaProducer(
    bootstrap_servers="localhost:9092",
    api_version=(2, 8, 0),
    value_serializer=lambda value: json.dumps(value).encode("utf-8")
)


def produce_from_csv(csv_path: str = "weather_data.csv") -> None:
    """Read the CSV file and send each row as a JSON message to Kafka.

    Args:
        csv_path: path to the CSV file containing weather records.
    """
    df = pd.read_csv(csv_path)

    # iterate rows and send to Kafka
    for _, row in df.iterrows():
        message = {
            "city": row["city"],
            "time": row["time"],
            "temperature": row["temperature"],
            "humidity": row["humidity"],
            "wind_speed": row["wind_speed"]
        }

        producer.send("weather_topic", value=message)
        print("Message envoyé :", message)


if __name__ == "__main__":
    produce_from_csv()
    producer.flush()
    producer.close()
    print("Tous les messages météo ont été envoyés dans Kafka.")