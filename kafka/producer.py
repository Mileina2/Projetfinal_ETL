import json
import pandas as pd
from kafka import KafkaProducer

producer = KafkaProducer(
    bootstrap_servers="localhost:9092",
    api_version=(2, 8, 0),
    value_serializer=lambda value: json.dumps(value).encode("utf-8")
)

df = pd.read_csv("weather_data.csv")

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

producer.flush()
producer.close()

print("Tous les messages météo ont été envoyés dans Kafka.")