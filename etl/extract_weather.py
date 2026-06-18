import requests
import pandas as pd


cities = {
    "Paris": {"latitude": 48.85, "longitude": 2.35},
    "London": {"latitude": 51.50, "longitude": -0.12},
    "Madrid": {"latitude": 40.41, "longitude": -3.70},
    "Berlin": {"latitude": 52.52, "longitude": 13.40},
    "Rome": {"latitude": 41.90, "longitude": 12.49},
    "Brussels": {"latitude": 50.85, "longitude": 4.35},
    "Amsterdam": {"latitude": 52.37, "longitude": 4.89},
    "Vienna": {"latitude": 48.21, "longitude": 16.37},
    "Prague": {"latitude": 50.08, "longitude": 14.43},
    "Warsaw": {"latitude": 52.23, "longitude": 21.01},
    "Lisbon": {"latitude": 38.72, "longitude": -9.14},
    "Dublin": {"latitude": 53.35, "longitude": -6.26},
    "Copenhagen": {"latitude": 55.68, "longitude": 12.57},
    "Stockholm": {"latitude": 59.33, "longitude": 18.06},
    "Athens": {"latitude": 37.98, "longitude": 23.72}
}

weather_records = []

for city_name, coords in cities.items():
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={coords['latitude']}"
        f"&longitude={coords['longitude']}"
        "&current=temperature_2m,relative_humidity_2m,wind_speed_10m"
    )

    response = requests.get(url)
    data = response.json()
    current = data["current"]

    weather_record = {
        "city": city_name,
        "time": current["time"],
        "temperature": current["temperature_2m"],
        "humidity": current["relative_humidity_2m"],
        "wind_speed": current["wind_speed_10m"]
    }

    weather_records.append(weather_record)


df = pd.DataFrame(weather_records)

print(df)

df.to_csv("weather_data.csv", index=False)