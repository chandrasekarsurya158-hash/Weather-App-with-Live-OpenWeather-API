import io
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timezone
from unittest.mock import Mock, patch

import requests

import main


class FetchWeatherTests(unittest.TestCase):
    @patch("main.requests.get")
    def test_request_uses_parameters_and_timeout(self, get):
        response = Mock(status_code=200)
        response.json.return_value = {"main": {"temp": 12}}
        get.return_value = response

        result = main.fetch_weather("Oslo", "test-key", main.CURRENT_WEATHER_URL)

        self.assertEqual(result, {"main": {"temp": 12}})
        get.assert_called_once_with(
            main.CURRENT_WEATHER_URL,
            params={"q": "Oslo", "appid": "test-key", "units": "metric"},
            timeout=10,
        )

    @patch("main.requests.get")
    def test_handles_http_errors(self, get):
        for status_code, expected in (
            (404, "City not found"),
            (401, "Invalid or inactive"),
            (503, "HTTP 503"),
        ):
            with self.subTest(status_code=status_code):
                get.return_value = Mock(status_code=status_code)
                output = io.StringIO()
                with redirect_stdout(output):
                    result = main.fetch_weather("Oslo", "test-key", "endpoint")
                self.assertIsNone(result)
                self.assertIn(expected, output.getvalue())

    @patch("main.requests.get", side_effect=requests.exceptions.Timeout("timed out"))
    def test_handles_network_errors(self, _get):
        output = io.StringIO()
        with redirect_stdout(output):
            result = main.fetch_weather("Oslo", "test-key", "endpoint")
        self.assertIsNone(result)
        self.assertIn("Network error", output.getvalue())


class ForecastTests(unittest.TestCase):
    def test_selects_entry_nearest_local_noon_per_day(self):
        day = datetime(2026, 12, 2, tzinfo=timezone.utc)
        entries = [
            {
                "dt": int(day.replace(hour=9).timestamp()),
                "main": {"temp": 7},
                "weather": [{"description": "morning"}],
            },
            {
                "dt": int(day.replace(hour=12).timestamp()),
                "main": {"temp": 10},
                "weather": [{"description": "clear sky"}],
            },
            {
                "dt": int(day.replace(day=3, hour=12).timestamp()),
                "main": {"temp": 11},
                "weather": [{"description": "cloudy"}],
            },
        ]
        output = io.StringIO()
        with redirect_stdout(output):
            main.display_forecast({"city": {"timezone": 0}, "list": entries})

        lines = output.getvalue().splitlines()
        self.assertEqual(sum("2026-12-02" in line for line in lines), 1)
        self.assertTrue(any("10" in line and "clear sky" in line for line in lines))
        self.assertTrue(any("2026-12-03" in line and "cloudy" in line for line in lines))

    def test_handles_missing_weather_fields(self):
        output = io.StringIO()
        with redirect_stdout(output):
            main.display_current_weather(
                {"main": "unexpected", "wind": None, "weather": "unexpected"}
            )
        self.assertIn("Temperature: unavailable", output.getvalue())
        self.assertIn("Description: unavailable", output.getvalue())

    def test_limits_forecast_to_five_dates(self):
        first_day = datetime(2026, 12, 2, 12, tzinfo=timezone.utc)
        entries = [
            {
                "dt": int(first_day.replace(day=2 + offset).timestamp()),
                "main": {"temp": offset},
                "weather": [{"description": "clear"}],
            }
            for offset in range(6)
        ]
        output = io.StringIO()
        with redirect_stdout(output):
            main.display_forecast({"city": [], "list": entries})

        forecast_rows = [
            line for line in output.getvalue().splitlines() if line.startswith("2026-")
        ]
        self.assertEqual(len(forecast_rows), 5)


if __name__ == "__main__":
    unittest.main()
