# OpenWeather CLI

A Python 3.10+ command-line application that shows current weather and a
multi-day forecast from OpenWeather.

## Setup

1. Install Python 3.10 or newer.
2. Install the dependencies:

   ```sh
   pip install requests python-dotenv
   ```

3. Create an account at [OpenWeather](https://openweathermap.org/) and generate
   an API key from your account.
4. Create a file named `.env` in this project folder and add your key:

   ```dotenv
   OPENWEATHER_KEY=your_api_key_here
   ```

   Replace the example value with your key. Newly created keys may take some
   time to become active.
5. Start the application:

   ```sh
   python main.py
   ```

Enter a city name when prompted. The app displays current conditions and one
forecast entry per day; submit a blank city name to exit.

## Protect your API key

The `.env` file is listed in `.gitignore`. Keep your real key there, never
paste it into source code, and do not commit or share the `.env` file. If a key
is exposed, revoke it in your OpenWeather account and create a replacement.

## Run tests

```sh
python -m unittest
```
