"""Look up current conditions using Open-Meteo's public API."""

import json
from urllib.parse import urlencode
from urllib.request import urlopen

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

# Open-Meteo reports conditions as WMO weather codes.
CONDITIONS = {
    0: "Clear",
    1: "Mostly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Freezing fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Heavy drizzle",
    56: "Light freezing drizzle",
    57: "Heavy freezing drizzle",
    61: "Light rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Light snow",
    73: "Moderate snow",
    75: "Heavy snow",
    77: "Snow grains",
    80: "Light rain showers",
    81: "Moderate rain showers",
    82: "Heavy rain showers",
    85: "Light snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with light hail",
    99: "Thunderstorm with heavy hail",
}


def get_weather(city: str, country_code: str | None = None) -> dict:
    """Find a city's coordinates and fetch its current weather."""
    search = {"name": city, "count": 1, "language": "en"}
    if country_code:
        search["countryCode"] = country_code.upper()
    places = _get_json(GEOCODING_URL, search).get("results", [])
    if not places:
        location = f"{city}, {country_code.upper()}" if country_code else city
        raise ValueError(f"Open-Meteo could not find {location!r}")

    try:
        place = places[0]
        response = _get_json(
            WEATHER_URL,
            {
                "latitude": place["latitude"],
                "longitude": place["longitude"],
                "current": "temperature_2m,weather_code,wind_speed_10m",
                "temperature_unit": "celsius",
                "wind_speed_unit": "kmh",
            },
        )
        current = response["current"]
        location = ", ".join(
            dict.fromkeys(place[field] for field in ("name", "admin1", "country") if place.get(field))
        )
        return {
            "location": location,
            "temperature_c": current["temperature_2m"],
            "conditions": CONDITIONS.get(current["weather_code"], "Unknown"),
            "wind_speed_kmh": current["wind_speed_10m"],
        }
    except (KeyError, IndexError, TypeError) as error:
        raise ValueError("Unexpected response from Open-Meteo") from error


def _get_json(url: str, parameters: dict) -> dict:
    """Fetch a JSON object from an Open-Meteo endpoint."""
    try:
        with urlopen(f"{url}?{urlencode(parameters)}", timeout=10) as response:
            data = json.load(response)
    except (OSError, ValueError) as error:
        raise ValueError(f"Open-Meteo request failed ({error})") from error
    if not isinstance(data, dict):
        raise ValueError("Unexpected response from Open-Meteo")
    return data
