import customtkinter as ctk
import requests
import threading
from datetime import datetime
from PIL import Image
from io import BytesIO

# ─── Config ──────────────────────────────────────────────────────────────────
API_KEY = "API_Key"
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# ─── Colour Palette ──────────────────────────────────────────────────────────
BG      = "#0f2447"
CARD    = "#162e5a"
CARD2   = "#1a3666"
ACCENT  = "#2d7dd2"
ACCENT2 = "#4ab3f4"
TEXT    = "#ffffff"
SUBTEXT = "#a0bbd6"
ERROR   = "#ff6b6b"
SUCCESS = "#52c7a8"

# ─── Weather-based theme palettes ────────────────────────────────────────────
WEATHER_THEMES = {
    'clear': {
        'bg_top':  '#1a6bb5',
        'card':    '#1a4f8a',
        'card2':   '#1e5c9e',
        'accent':  '#f5c842',
        'accent2': '#ffd966',
        'subtext': '#b8dcf0',
    },
    'clouds': {
        'bg_top':  '#3a4a5c',
        'card':    '#2e3d4d',
        'card2':   '#384d60',
        'accent':  '#7eb8d4',
        'accent2': '#a0cfe0',
        'subtext': '#9bb5c5',
    },
    'rain': {
        'bg_top':  '#1a2535',
        'card':    '#151e2d',
        'card2':   '#1c2a3d',
        'accent':  '#4a9fd4',
        'accent2': '#6ab8e8',
        'subtext': '#7ba8c0',
    },
    'drizzle': {
        'bg_top':  '#223040',
        'card':    '#1a2535',
        'card2':   '#22334a',
        'accent':  '#5aaad0',
        'accent2': '#78c0e0',
        'subtext': '#88b8cc',
    },
    'thunderstorm': {
        'bg_top':  '#0d1520',
        'card':    '#0a1018',
        'card2':   '#111a26',
        'accent':  '#c8a800',
        'accent2': '#ffd700',
        'subtext': '#7890a8',
    },
    'snow': {
        'bg_top':  '#2c3e5a',
        'card':    '#223050',
        'card2':   '#2c3e66',
        'accent':  '#a8d8f0',
        'accent2': '#c8eafc',
        'subtext': '#a0c8e0',
    },
    'mist': {
        'bg_top':  '#3a4a55',
        'card':    '#2a3a42',
        'card2':   '#354855',
        'accent':  '#88b8c8',
        'accent2': '#a8d0dc',
        'subtext': '#90b0bc',
    },
    'default': {
        'bg_top':  '#0f2447',
        'card':    '#162e5a',
        'card2':   '#1a3666',
        'accent':  '#2d7dd2',
        'accent2': '#4ab3f4',
        'subtext': '#a0bbd6',
    },
}

ICON_MAP = {
    "Clear": "assets/icons/clear.png",
    "Clouds": "assets/icons/clouds.png",
    "Rain": "assets/icons/rain.png",
    "Drizzle": "assets/icons/rain.png",
    "Thunderstorm": "assets/icons/thunderstorm.png",
    "Snow": "assets/icons/snow.png",
    "Mist": "assets/icons/mist.png",
}

WEATHER_ICONS = {
    'clear': '☀️', 'sun': '☀️', 'few clouds': '🌤️',
    'scattered': '⛅', 'broken': '☁️', 'overcast': '☁️',
    'rain': '🌧️', 'drizzle': '🌦️', 'thunder': '⛈️',
    'storm': '⛈️', 'snow': '❄️', 'mist': '🌫️',
    'fog': '🌫️', 'haze': '🌫️', 'smoke': '🌫️',
}

def get_icon(desc: str) -> str:
    if not desc:
        return '🌡️'
    d = desc.lower()
    for k, v in WEATHER_ICONS.items():
        if k in d:
            return v
    return '🌡️'

def get_theme(condition: str) -> dict:
    if not condition:
        return WEATHER_THEMES['default']
    c = condition.lower()
    if 'thunder' in c or 'storm' in c:
        return WEATHER_THEMES['thunderstorm']
    if 'snow' in c or 'sleet' in c or 'blizzard' in c:
        return WEATHER_THEMES['snow']
    if 'rain' in c:
        return WEATHER_THEMES['rain']
    if 'drizzle' in c:
        return WEATHER_THEMES['drizzle']
    if 'mist' in c or 'fog' in c or 'haze' in c or 'smoke' in c:
        return WEATHER_THEMES['mist']
    if 'cloud' in c or 'overcast' in c:
        return WEATHER_THEMES['clouds']
    if 'clear' in c or 'sun' in c:
        return WEATHER_THEMES['clear']
    return WEATHER_THEMES['default']

# ─── API ─────────────────────────────────────────────────────────────────────
def fetch_weather(city: str) -> dict:
    try:
        url = (f"http://api.openweathermap.org/data/2.5/weather"
            f"?q={city}&appid={API_KEY}&units=metric")
        r = requests.get(url, timeout=8)
        data = r.json()
        if data.get('cod') != 200:
            return {'error': data.get('message', 'City not found')}

        forecast = []
        try:
            f_url = (f"http://api.openweathermap.org/data/2.5/forecast"
                    f"?q={city}&appid={API_KEY}&units=metric&cnt=40")
            fr = requests.get(f_url, timeout=8)
            fdata = fr.json()
            if fdata.get('cod') == '200':
                seen = {}
                for item in fdata['list']:
                    dt = datetime.fromtimestamp(item['dt'])
                    day_name = dt.strftime('%a')
                    if day_name not in seen:
                        seen[day_name] = {
                            'day':  day_name,
                            'icon': get_icon(item['weather'][0]['description']),  # keep (optional)
                            'icon_code': item['weather'][0]['icon'],  # ✅ ADD THIS
                            'cond': item['weather'][0]['main'],
                            'temp': f"{round(item['main']['temp'])}°C",
                        }
                    if len(seen) == 5:
                        break
                forecast = list(seen.values())
        except Exception:
            pass

        if not forecast:
            forecast = [
                {'day': 'Mon', 'icon': '🌤️', 'cond': 'Sunny',  'temp': '--°C'},
                {'day': 'Tue', 'icon': '☁️',  'cond': 'Cloudy', 'temp': '--°C'},
                {'day': 'Wed', 'icon': '🌧️', 'cond': 'Rain',   'temp': '--°C'},
                {'day': 'Thu', 'icon': '⛈️', 'cond': 'Storm',  'temp': '--°C'},
                {'day': 'Fri', 'icon': '☀️',  'cond': 'Sunny',  'temp': '--°C'},
            ]

        return {
            'city': data['name'],
            'temp': round(data['main']['temp']),
            'feels_like': round(data['main']['feels_like']),
            'description': data['weather'][0]['description'],
            'condition': data['weather'][0]['main'],
            'icon_code': data['weather'][0]['icon'],   # ✅ ADD THIS
            'humidity': data['main']['humidity'],
            'wind': data['wind']['speed'],
            'pressure': data['main']['pressure'],
            'forecast': forecast,
        }

    except requests.exceptions.ConnectionError:
        return {'error': 'No internet connection.'}
    except requests.exceptions.Timeout:
        return {'error': 'Request timed out. Try again.'}
    except Exception as e:
        return {'error': str(e)}


# ─── Helpers ─────────────────────────────────────────────────────────────────
def now_str() -> str:
    n = datetime.now()
    return n.strftime('%d %b %Y  |  %H:%M')

def make_label(parent, text='', font_size=13, bold=False, color=TEXT, **kw):
    weight = 'bold' if bold else 'normal'
    return ctk.CTkLabel(parent, text=text,
                        font=ctk.CTkFont(size=font_size, weight=weight),
                        text_color=color, **kw)

def make_card(parent, color=CARD, **kw):
    return ctk.CTkFrame(parent, fg_color=color, corner_radius=16, **kw)

def load_local_icon(condition, size=(90, 90)):
    try:
        c = condition.lower()

        if "cloud" in c:
            key = "Clouds"
        elif "rain" in c:
            key = "Rain"
        elif "drizzle" in c:
            key = "Drizzle"
        elif "thunder" in c:
            key = "Thunderstorm"
        elif "snow" in c:
            key = "Snow"
        elif "mist" in c or "fog" in c:
            key = "Mist"
        else:
            key = "Clear"

        path = ICON_MAP[key]
        img = Image.open(path).convert("RGBA")

        return ctk.CTkImage(
            light_image=img,
            dark_image=img,
            size=size
        )
    except:
        return None

# ─── App ─────────────────────────────────────────────────────────────────────
class WeatherApp(ctk.CTk):

    def __init__(self):
        super().__init__()
        self.title("Smart Weather App")
        self.geometry("480x700")
        self.minsize(400, 580)
        self.resizable(True, True)

        self._current_city = ''
        self._dt_job       = None
        self._theme        = WEATHER_THEMES['default']

        self._apply_theme(self._theme)
        self._build_header()
        self._build_splash()
        self._build_result()
        self._show_splash()
        self._tick_dt()

        self.bind('<Return>', lambda e: self._on_enter())

    def _apply_theme(self, theme: dict):
        self._theme = theme
        self.configure(fg_color=theme['bg_top'])

    # ── header ────────────────────────────────────────────────────────────────
    def _build_header(self):
        frm = ctk.CTkFrame(self, fg_color="transparent")
        frm.pack(fill='x', padx=20, pady=(14, 0))
        make_label(frm, '🌤️  Smart Weather App',
                font_size=17, bold=True).pack(side='left')

    # ── splash ────────────────────────────────────────────────────────────────
    def _build_splash(self):
        self._splash = ctk.CTkFrame(self, fg_color="transparent")

        content = ctk.CTkFrame(self._splash, fg_color="transparent")
        content.pack(fill='both', expand=True)
                

        # Spacer
        ctk.CTkFrame(content, fg_color="transparent", height=40).pack()

        # Load logo
        logo_img = ctk.CTkImage(
            light_image=Image.open("logo.png"),
            dark_image=Image.open("logo.png"),
            size=(80, 80)   # adjust size here
        )

        # Show logo
        ctk.CTkLabel(content, image=logo_img, text="").pack(pady=(0, 10))

        # Title
        make_label(content, 'Weather Forecast',
                font_size=28, bold=True).pack()
        make_label(content, 'Real-time weather for any city',
                font_size=13, color=SUBTEXT).pack(pady=(2, 28))

        self._splash_entry = ctk.CTkEntry(
            content, placeholder_text='🔍  Enter city name...',
            width=300, height=44, font=ctk.CTkFont(size=14),
            corner_radius=22,
            fg_color=CARD2, border_color=ACCENT,
            text_color=TEXT, placeholder_text_color=SUBTEXT,
        )
        self._splash_entry.pack(pady=(0, 12))

        ctk.CTkButton(
            content, text='Check Weather',
            width=300, height=46,
            font=ctk.CTkFont(size=15, weight='bold'),
            fg_color=ACCENT, hover_color=ACCENT2,
            corner_radius=23,
            command=lambda: self._check_weather('splash'),
        ).pack()

        self._splash_status = make_label(content, '',
                                        font_size=13, color=ERROR)
        self._splash_status.pack(pady=(10, 0))

    # ── result ────────────────────────────────────────────────────────────────
    def _build_result(self):
        self._result_outer = ctk.CTkFrame(self, fg_color="transparent")

        self._result = ctk.CTkScrollableFrame(
            self._result_outer, fg_color="transparent",
            scrollbar_button_color=CARD2,
            scrollbar_button_hover_color=ACCENT,
        )
        self._result.place(x=0, y=0, relwidth=1, relheight=1)

        # DateTime bar
        self._dt_card = ctk.CTkFrame(self._result, fg_color=CARD2,
                                    corner_radius=22)
        self._dt_card.pack(fill='x', padx=4, pady=(6, 10))
        self._dt_label = make_label(self._dt_card, '🕐  ' + now_str(),
                                    font_size=12, color=SUBTEXT)
        self._dt_label.pack(pady=8)

        # Search row
        srow = ctk.CTkFrame(self._result, fg_color="transparent")
        srow.pack(fill='x', padx=4, pady=(0, 10))
        self._result_entry = ctk.CTkEntry(
            srow, placeholder_text='🔍  Enter city name...',
            height=40, font=ctk.CTkFont(size=13),
            corner_radius=20,
            fg_color=CARD2, border_color=ACCENT,
            text_color=TEXT, placeholder_text_color=SUBTEXT,
        )
        self._result_entry.pack(side='left', fill='x', expand=True,
                                padx=(0, 8))
        ctk.CTkButton(
            srow, text='Check', width=80, height=40,
            font=ctk.CTkFont(size=13, weight='bold'),
            fg_color=ACCENT, hover_color=ACCENT2,
            corner_radius=20,
            command=lambda: self._check_weather('result'),
        ).pack(side='left')

        # Main temp card
        self._main_card_frame = make_card(self._result)
        self._main_card_frame.pack(fill='x', padx=4, pady=(0, 10))

        self._city_label = make_label(self._main_card_frame, '—',
                                    font_size=30, bold=True)
        self._city_label.pack(anchor='w', padx=18, pady=(16, 8))

        row = ctk.CTkFrame(self._main_card_frame, fg_color="transparent")
        row.pack(fill='x', padx=18, pady=(0, 16))

        self._icon_label = ctk.CTkLabel(row, text='🌡️',
                                        font=ctk.CTkFont(size=64))
        self._icon_label.pack(side='left', padx=(0, 10))

        mid = ctk.CTkFrame(row, fg_color="transparent")
        mid.pack(side='left', fill='both', expand=True)

        temp_row = ctk.CTkFrame(mid, fg_color="transparent")
        temp_row.pack(anchor='w')
        self._temp_label = make_label(temp_row, '—', font_size=52, bold=True)
        self._temp_label.pack(side='left')
        make_label(temp_row, '°C', font_size=22).pack(
            side='left', anchor='n', pady=8)

        self._desc_label = make_label(mid, '—', font_size=14, color=SUBTEXT)
        self._desc_label.pack(anchor='w', pady=(2, 0))

        feels = ctk.CTkFrame(row, fg_color=CARD2, corner_radius=12)
        feels.pack(side='right', padx=(10, 0))
        make_label(feels, 'Feels Like', font_size=11, 
                color=SUBTEXT).pack(padx=14, pady=(10, 2))
        self._feels_label = make_label(feels, '—°C', font_size=20, bold=True)
        self._feels_label.pack(padx=14, pady=(0, 10))

        # Stats
        stats_card = make_card(self._result)
        stats_card.pack(fill='x', padx=4, pady=(0, 10))
        srow2 = ctk.CTkFrame(stats_card, fg_color="transparent")
        srow2.pack(fill='x', padx=8, pady=10)
        for col in range(3):
            srow2.columnconfigure(col, weight=1)

        def stat_cell(parent, icon, label, col):
            cell = ctk.CTkFrame(parent, fg_color=CARD2, corner_radius=12)
            cell.grid(row=0, column=col, padx=5, pady=4, sticky='nsew')
            make_label(cell, icon, font_size=22).pack(pady=(10, 2))
            lbl = make_label(cell, '—', font_size=15, bold=True)
            lbl.pack()
            make_label(cell, label, font_size=11,
                    color=SUBTEXT).pack(pady=(2, 10))
            return lbl

        self._hum_label  = stat_cell(srow2, '💧', 'Humidity', 0)
        self._wind_label = stat_cell(srow2, '💨', 'Wind',     1)
        self._pres_label = stat_cell(srow2, '🌡️', 'Pressure', 2)

        # Refresh
        ctk.CTkButton(
            self._result, text='↺   Refresh Weather',
            height=40, font=ctk.CTkFont(size=13, weight='bold'),
            fg_color=CARD2, hover_color=ACCENT,
            corner_radius=20, text_color=TEXT,
            command=self._refresh,
        ).pack(fill='x', padx=4, pady=(0, 10))

        # Forecast
        fc_card = make_card(self._result)
        fc_card.pack(fill='x', padx=4, pady=(0, 10))
        make_label(fc_card, '5-DAY FORECAST',
                font_size=11, color=SUBTEXT).pack(
                    anchor='w', padx=16, pady=(12, 8))
        self._forecast_frame = ctk.CTkFrame(fc_card, fg_color="transparent")
        self._forecast_frame.pack(fill='x', padx=10, pady=(0, 12))

        self._result_status = make_label(self._result, '',
                                        font_size=13, color=ERROR)
        self._result_status.pack(pady=(0, 6))

        self._bottom_label = make_label(self._result, '↺  ' + now_str(),
                                        font_size=11, color=SUBTEXT)
        self._bottom_label.pack(pady=(0, 10))

    # ── screen switch ─────────────────────────────────────────────────────────
    def _show_splash(self):
        self._result_outer.pack_forget()
        self._splash.pack(fill='both', expand=True)

    def _show_result(self):
        self._splash.pack_forget()
        self._result_outer.pack(fill='both', expand=True,
                                padx=16, pady=(6, 0))

    # ── datetime tick ─────────────────────────────────────────────────────────
    def _tick_dt(self):
        t = '🕐  ' + now_str()
        self._dt_label.configure(text=t)
        self._bottom_label.configure(text='↺  ' + now_str())
        self._dt_job = self.after(30000, self._tick_dt)

    # ── weather logic ─────────────────────────────────────────────────────────
    def _on_enter(self):
        if self._splash.winfo_ismapped():
            self._check_weather('splash')
        else:
            self._check_weather('result')

    def _check_weather(self, screen: str):
        entry = (self._splash_entry if screen == 'splash'
                else self._result_entry)
        city = entry.get().strip()
        if not city:
            self._set_status(screen, '⚠️ Please enter a city name.')
            return
        self._set_status(screen, '⏳ Fetching weather...', color=ACCENT2)
        threading.Thread(target=self._bg_fetch,
                        args=(city, screen), daemon=True).start()

    def _refresh(self):
        if not self._current_city:
            return
        self._set_status('result', '⏳ Refreshing...', color=ACCENT2)
        threading.Thread(target=self._bg_fetch,
                        args=(self._current_city, 'result'),
                        daemon=True).start()

    def _bg_fetch(self, city: str, screen: str):
        result = fetch_weather(city)
        self.after(0, lambda: self._on_result(result, screen))

    def _on_result(self, result: dict, screen: str):
        if result.get('error'):
            self._set_status(screen, '❌ ' + result['error'])
            return
        self._set_status(screen, '')
        self._current_city = result['city']

        theme = get_theme(result.get('condition', ''))
        self._apply_theme(theme)

        self._populate(result)
        self._show_result()

    def _populate(self, d: dict):
        self._city_label.configure(text=d['city'])
        self._temp_label.configure(text=str(d['temp']))
        self._feels_label.configure(text=f"{d['feels_like']}°C")
        self._desc_label.configure(text=d['description'].capitalize())
        icon_img = load_local_icon(d['condition'])
        if icon_img:
            self._icon_label.configure(image=icon_img, text="")
            self._icon_label.image = icon_img   # VERY IMPORTANT
        self._hum_label.configure(text=f"{d['humidity']}%")
        self._wind_label.configure(text=f"{d['wind']} m/s")
        self._pres_label.configure(text=f"{d['pressure']} hPa")
        self._result_entry.delete(0, 'end')
        self._result_entry.insert(0, d['city'])
        self._build_forecast(d['forecast'])

    def _build_forecast(self, days: list):
        for w in self._forecast_frame.winfo_children():
            w.destroy()
        for col, day in enumerate(days):
            self._forecast_frame.columnconfigure(col, weight=1)
            cell = ctk.CTkFrame(self._forecast_frame,
                                fg_color=CARD2, corner_radius=12,
                                cursor='hand2')
            cell.grid(row=0, column=col, padx=4, sticky='nsew')
            make_label(cell, day['day'], font_size=12,
                        bold=True, color=SUBTEXT).pack(pady=(10, 2))
            icon_img = load_local_icon(day['cond'], size=(50, 50))
            if icon_img:
                icon_img = ctk.CTkImage(
                    light_image=icon_img._light_image,
                    dark_image=icon_img._dark_image,
                    size=(50, 50)
                )
            if icon_img:
                lbl = ctk.CTkLabel(cell, image=icon_img, text="")
                lbl.image = icon_img
                lbl.pack()
            make_label(cell, day['cond'], font_size=10,
                        color=SUBTEXT).pack(pady=(2, 2))
            make_label(cell, day['temp'], font_size=13,
                        bold=True).pack(pady=(0, 10))

            def _enter(e, c=cell):
                c.configure(fg_color=self._theme.get('accent', ACCENT))
            def _leave(e, c=cell):
                c.configure(fg_color=CARD2)
            cell.bind('<Enter>', _enter)
            cell.bind('<Leave>', _leave)
            for child in cell.winfo_children():
                child.bind('<Enter>', _enter)
                child.bind('<Leave>', _leave)

    def _set_status(self, screen: str, msg: str, color: str = ERROR):
        lbl = (self._splash_status if screen == 'splash'
                else self._result_status)
        lbl.configure(text=msg, text_color=color)

    def destroy(self):
        if self._dt_job:
            self.after_cancel(self._dt_job)
        super().destroy()


# ─── Entry Point ─────────────────────────────────────────────────────────────
if __name__ == '__main__':
    app = WeatherApp()
    app.mainloop()