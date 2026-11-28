import logging

import pandas as pd
import requests

logger = logging.getLogger(__name__)

API_URL = "https://api.open-meteo.com/v1/forecast"


def extract_weather(latitude=30.0444, longitude=31.2357, timeout=30):
    """Fetch hourly weather data from Open-Meteo and return a DataFrame."""
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": "temperature_2m,relative_humidity_2m,wind_speed_10m",
        "timezone": "auto",
    }

    logger.info("Requesting weather data from %s", API_URL)
    response = requests.get(API_URL, params=params, timeout=timeout)
    response.raise_for_status()

    hourly = response.json()["hourly"]
    df = pd.DataFrame(
        {
            "timestamp": hourly["time"],
            "temperature": hourly["temperature_2m"],
            "humidity": hourly["relative_humidity_2m"],
            "wind_speed": hourly["wind_speed_10m"],
        }
    )
    logger.info("Extracted %d rows", len(df))
    return df