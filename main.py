"""Command-line weather application powered by OpenWeather."""

import os
from datetime import datetime, timezone
from typing import Any

import requests
from dotenv import load_dotenv

CURRENT_WEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"
FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"
REQUEST_TIMEOUT = 10


def fetch_weather(city: str, api_key: str, url: str) -> dict[str, Any] | None:
    """Fetch an OpenWeather response, reporting request and API errors."""
    try:
        response = requests.get(
            url,
            params={"q": city, "appid": api_key, "units": "metric"},
            timeout=REQUEST_TIMEOUT,
        )
    except requests.exceptions.RequestException as error:
        print(f"Network error while fetching weather: {error}")
        return None

    if response.status_code == 404:
        print(f"City not found: {city}")
        return None
    if response.status_code == 401:
        print("Invalid or inactive OpenWeather API key. Check OPENWEATHER_KEY.")
        return None
    if response.status_code != 200:
        print(f"OpenWeather request failed with HTTP {response.status_code}.")
        return None

    try:
        data = response.json()
    except ValueError:
        print("OpenWeather returned an invalid JSON response.")
        return None

    if not isinstance(data, dict):
        print("OpenWeather returned an unexpected response.")
        return None
    return data


def display_current_weather(data: dict[str, Any]) -> None:
    """Print current conditions, using placeholders for missing fields."""
    main = data.get("main") or {}
    wind = data.get("wind") or {}
    weather = data.get("weather") or []
    if not isinstance(main, dict):
        main = {}
    if not isinstance(wind, dict):
        wind = {}
    if not isinstance(weather, list):
        weather = []
    first_weather = weather[0] if weather and isinstance(weather[0], dict) else {}
    description = first_weather.get("description", "unavailable")

    print("\nCurrent weather")
    print(f"Temperature: {main.get('temp', 'unavailable')} °C")
    print(f"Humidity: {main.get('humidity', 'unavailable')}%")
    print(f"Description: {description}")
    print(f"Wind speed: {wind.get('speed', 'unavailable')} m/s")


def display_forecast(data: dict[str, Any]) -> None:
    """Print one forecast entry per local calendar day."""
    city_data = data.get("city") or {}
    if not isinstance(city_data, dict):
        city_data = {}
    timezone_offset = city_data.get("timezone", 0)
    if not isinstance(timezone_offset, (int, float)):
        timezone_offset = 0

    entries = data.get("list") or []
    if not isinstance(entries, list):
        entries = []
    daily: dict[str, tuple[int, dict[str, Any]]] = {}
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        timestamp = entry.get("dt")
        if not isinstance(timestamp, (int, float)):
            continue
        try:
            local_time = datetime.fromtimestamp(
                timestamp + timezone_offset, tz=timezone.utc
            )
        except (OverflowError, OSError, ValueError):
            continue
        date = local_time.date().isoformat()
        minutes_from_noon = abs(local_time.hour * 60 + local_time.minute - 720)
        if date not in daily or minutes_from_noon < daily[date][0]:
            daily[date] = (minutes_from_noon, entry)

    print("\n5-day forecast")
    print(f"{'Date':<12} {'Temp (°C)':>10}  Description")
    print("-" * 46)
    for date, (_, entry) in sorted(daily.items())[:5]:
        main = entry.get("main") or {}
        if not isinstance(main, dict):
            main = {}
        weather = entry.get("weather") or []
        if not isinstance(weather, list):
            weather = []
        first_weather = weather[0] if weather and isinstance(weather[0], dict) else {}
        print(
            f"{date:<12} {str(main.get('temp', 'N/A')):>10}  "
            f"{first_weather.get('description', 'unavailable')}"
        )


def main() -> None:
    load_dotenv()
    api_key = os.getenv("OPENWEATHER_KEY")
    if not api_key:
        print("Missing OPENWEATHER_KEY. Add it to your .env file and try again.")
        return

    while True:
        try:
            city = input("\nEnter a city name (blank to exit): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break
        if not city:
            print("Goodbye!")
            break

        current = fetch_weather(city, api_key, CURRENT_WEATHER_URL)
        if current is None:
            continue
        display_current_weather(current)

        forecast = fetch_weather(city, api_key, FORECAST_URL)
        if forecast is not None:
            display_forecast(forecast)


if __name__ == "__main__":
    main()
