# Smart Weather App

A desktop weather app built with Python that shows the current weather and a 5-day forecast for any city using the OpenWeatherMap API.

<p align="center"><img src="logo.png" width="120" alt="Smart Weather App logo"></p>

## Two versions

| File | UI toolkit | Highlights |
|------|-----------|------------|
| `weather_dynamic_bg.py` | Tkinter + Pillow | Background photo changes with the weather (day/night), glass-style rounded panels, custom icon set |
| `weather_ctk.py` | CustomTkinter | Dark rounded UI, colour theme that changes with the weather, threaded API calls |

## Features

- Current temperature, feels-like, humidity, wind speed and pressure
- 5-day forecast
- Live date and time
- Search any city and refresh without retyping

## Setup

1. Clone the repository
   ```
   git clone https://github.com/<your-username>/SmartWeatherApp.git
   cd SmartWeatherApp
   ```

2. Install the dependencies
   ```
   pip install -r requirements.txt
   ```

3. Get a free API key from https://openweathermap.org/api (new keys can take a little while to activate).

4. Open `weather_dynamic_bg.py` and `weather_ctk.py` and replace the placeholder with your key:
   ```python
   API_KEY = "API_Key"   # put your OpenWeatherMap key here
   ```
   Do not commit your real key to a public repository.

5. Run either version
   ```
   python weather_dynamic_bg.py
   python weather_ctk.py
   ```

## Project structure

```
SmartWeatherApp/
├── assets/
│   ├── backgrounds/    # clear_day.jpg, rain_night.jpg, search.jpg ...
│   └── icons/          # clear.png, clouds.png, humidity.png ...
├── logo.png
├── weather_dynamic_bg.py
├── weather_ctk.py
├── requirements.txt
├── .gitignore
└── README.md
```

`weather_dynamic_bg.py` needs the `assets` folder to run. `weather_ctk.py` does not use the images.

## Tech stack

Python, Tkinter, CustomTkinter, Pillow, Requests, OpenWeatherMap API