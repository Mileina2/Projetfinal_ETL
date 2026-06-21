"""Extract current weather data for a set of cities using Open-Meteo API.

The script queries the Open-Meteo `current` endpoint for a pre-defined list of
cities and writes a CSV `weather_data.csv` used by the rest of the pipeline.
"""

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


def fetch_current_weather(cities_map: dict) -> pd.DataFrame:
    """Fetch current weather for each city and return a pandas DataFrame.

    Args:
        cities_map: mapping of city name to latitude/longitude.
    Returns:
        DataFrame with columns: city, time, temperature, humidity, wind_speed
    """
    weather_records = []

    for city_name, coords in cities_map.items():
        url = (
            "https://api.open-meteo.com/v1/forecast"
            f"?latitude={coords['latitude']}"
            f"&longitude={coords['longitude']}"
            "&current=temperature_2m,relative_humidity_2m,wind_speed_10m"
        )

        response = requests.get(url)
        data = response.json()
        current = data.get("current", {})

        # Build a normalized record for downstream processing
        weather_record = {
            "city": city_name,
            "time": current.get("time"),
            "temperature": current.get("temperature_2m"),
            "humidity": current.get("relative_humidity_2m"),
            "wind_speed": current.get("wind_speed_10m")
        }

        weather_records.append(weather_record)

    return pd.DataFrame(weather_records)


if __name__ == "__main__":
    df = fetch_current_weather(cities)
    print(df)
    df.to_csv("weather_data.csv", index=False)
