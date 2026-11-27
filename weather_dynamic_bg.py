import tkinter as tk
from tkinter import *
from PIL import Image, ImageTk, ImageDraw, ImageFont
import requests
from datetime import datetime

API_KEY = "API_Key"
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))

root = tk.Tk()
root.title("Smart Weather App")
root.geometry("900x650")
root.resizable(False, False)


# ── ICONS ─────────────────────────────────────────────────────────────────────
def load_pil(path, size):
    return Image.open(path).resize(size, Image.LANCZOS).convert("RGBA")


pil = {
    "logo": load_pil("assets/icons/search.png", (110, 110)),
    "clear": load_pil("assets/icons/clear.png", (90, 90)),
    "clouds": load_pil("assets/icons/clouds.png", (90, 90)),
    "rain": load_pil("assets/icons/rain.png", (90, 90)),
    "storm": load_pil("assets/icons/storm.png", (90, 90)),
    "snow": load_pil("assets/icons/snow.png", (90, 90)),
    "mist": load_pil("assets/icons/mist.png", (90, 90)),
    "fc_clear": load_pil("assets/icons/clear.png", (48, 48)),
    "fc_clouds": load_pil("assets/icons/clouds.png", (48, 48)),
    "fc_rain": load_pil("assets/icons/rain.png", (48, 48)),
    "fc_storm": load_pil("assets/icons/storm.png", (48, 48)),
    "fc_snow": load_pil("assets/icons/snow.png", (48, 48)),
    "fc_mist": load_pil("assets/icons/mist.png", (48, 48)),
    "humidity": load_pil("assets/icons/humidity.png", (28, 28)),
    "wind": load_pil("assets/icons/wind.png", (28, 28)),
    "pressure": load_pil("assets/icons/pressure.png", (28, 28)),
}


def get_key(weather):
    w = weather.lower()
    if "clear" in w:
        return "clear"
    if "cloud" in w:
        return "clouds"
    if "rain" in w:
        return "rain"
    if "thunder" in w:
        return "storm"
    if "snow" in w:
        return "snow"
    return "mist"


def get_bg_path(weather, icon_code):
    s = "_night.jpg" if icon_code.endswith("n") else "_day.jpg"
    w = weather.lower()
    if "clear" in w:
        return f"assets/backgrounds/clear{s}"
    if "cloud" in w:
        return f"assets/backgrounds/clouds{s}"
    if "rain" in w:
        return f"assets/backgrounds/rain{s}"
    if "thunder" in w:
        return f"assets/backgrounds/storm{s}"
    if "snow" in w:
        return f"assets/backgrounds/snow{s}"
    return f"assets/backgrounds/mist{s}"


# ── PIL HELPERS ───────────────────────────────────────────────────────────────
def get_font(size, bold=False):
    try:
        return ImageFont.truetype(
            "C:/Windows/Fonts/ArialBd.ttf" if bold else "C:/Windows/Fonts/Arial.ttf",
            size,
        )
    except:
        return ImageFont.load_default()


def paste(base, img, x, y):
    base.paste(img, (x, y), img)


def txt(draw, x, y, text, size, bold=False, color=(255, 255, 255), anchor="la"):
    draw.text((x, y), text, font=get_font(size, bold), fill=color, anchor=anchor)


# Paints a semi-transparent rounded rectangle onto a PIL image
def glass_rect(base, x1, y1, x2, y2, r=22, rgb=(255, 255, 255), alpha=35, border=85):
    w, h = x2 - x1, y2 - y1
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle(
        [0, 0, w - 1, h - 1],
        radius=r,
        fill=(*rgb, alpha),
        outline=(*rgb, border),
        width=2,
    )
    base.paste(layer, (x1, y1), layer)


# ── CANVAS ────────────────────────────────────────────────────────────────────
canvas = tk.Canvas(root, width=900, height=650, highlightthickness=0, bd=0)
canvas.pack(fill="both", expand=True)
canvas_img_id = canvas.create_image(0, 0, anchor="nw")
_photo = None

# ── INVISIBLE TEXT INPUT ──────────────────────────────────────────────────────
# We don't show any Entry widget — instead we track keystrokes ourselves.
# This means the search bar is 100% part of the PIL image, fully transparent.
_city_text = ""  # what the user has typed
_cursor_on = True  # blinking cursor state
_page = "search"  # "search" or "weather"


def _redraw_current():
    """Redraws whichever page is active (called on every keystroke & cursor blink)."""
    if _page == "search":
        build_search()
    else:
        if _last_data:
            build_weather(_last_data, _last_forecast)


def _on_key(event):
    global _city_text
    if event.keysym == "Return":
        get_weather()
    elif event.keysym == "BackSpace":
        _city_text = _city_text[:-1]
        _redraw_current()
    elif event.char and event.char.isprintable():
        _city_text += event.char
        _redraw_current()


root.bind("<Key>", _on_key)
root.focus_set()  # so root receives key events


# Blinking cursor every 530ms
def _blink():
    global _cursor_on
    _cursor_on = not _cursor_on
    _redraw_current()
    root.after(530, _blink)


root.after(530, _blink)


# ── SEARCH PAGE ───────────────────────────────────────────────────────────────
def build_search(error=""):
    bg = (
        Image.open("assets/backgrounds/search.jpg")
        .resize((900, 650), Image.LANCZOS)
        .convert("RGBA")
    )
    wash = Image.new("RGBA", (900, 650), (5, 15, 50, 60))
    bg.paste(wash, (0, 0), wash)
    draw = ImageDraw.Draw(bg)

    paste(bg, pil["logo"], 395, 60)

    # "Weather Forecast" rounded card
    glass_rect(bg, 240, 200, 660, 268, r=26)
    txt(draw, 450, 234, "Weather Forecast", 24, bold=True, anchor="mm")
    txt(
        draw,
        450,
        278,
        "Real-time weather for any city",
        13,
        color=(190, 215, 255),
        anchor="mm",
    )

    # Search bar — fully glass rounded rectangle
    glass_rect(bg, 190, 306, 710, 362, r=28)
    # Draw typed text + blinking cursor inside the bar
    display = _city_text + ("|" if _cursor_on else " ")
    if not _city_text:
        txt(
            draw,
            215,
            334,
            "Enter city name...",
            15,
            color=(180, 210, 255, 160),
            anchor="lm",
        )
    else:
        txt(draw, 215, 334, display, 15, color=(255, 255, 255), anchor="lm")

    # "Check Weather" — rounded rectangle button
    glass_rect(bg, 300, 380, 600, 436, r=28, rgb=(30, 100, 230), alpha=200, border=230)
    txt(draw, 450, 408, "Check Weather", 15, bold=True, anchor="mm")

    if error:
        txt(draw, 450, 452, error, 12, color=(255, 90, 90), anchor="mm")

    global _photo
    _photo = ImageTk.PhotoImage(bg)
    canvas.itemconfig(canvas_img_id, image=_photo)
    # Invisible click zones for button
    canvas.tag_unbind("search_btn", "<Button-1>")
    canvas.delete("search_btn")
    canvas.create_rectangle(300, 380, 600, 436, fill="", outline="", tags="search_btn")
    canvas.tag_bind("search_btn", "<Button-1>", lambda e: get_weather())


# ── WEATHER PAGE ──────────────────────────────────────────────────────────────
def build_weather(data, forecast):
    weather_main = data["weather"][0]["main"]
    icon_code = data["weather"][0]["icon"]
    description = data["weather"][0]["description"].title()
    key = get_key(weather_main)
    city_name = data["name"]
    temp = f"{data['main']['temp']:.0f}°C"
    feels = f"{data['main']['feels_like']:.0f}°C"
    humidity = f"{data['main']['humidity']}%"
    wind = f"{data['wind']['speed']} m/s"
    pressure = f"{data['main']['pressure']} hPa"
    now = datetime.now().strftime("%d %b %Y  |  %I:%M %p")

    bg = (
        Image.open(get_bg_path(weather_main, icon_code))
        .resize((900, 650), Image.LANCZOS)
        .convert("RGBA")
    )
    wash = Image.new("RGBA", (900, 650), (5, 15, 50, 45))
    bg.paste(wash, (0, 0), wash)
    draw = ImageDraw.Draw(bg)

    # Title bar
    glass_rect(bg, 0, 0, 900, 46, r=0, alpha=110, border=0)
    txt(draw, 450, 23, "Smart Weather App", 17, bold=True, anchor="mm")

    # Search bar — fully glass, no solid Entry widget
    glass_rect(bg, 14, 54, 780, 96, r=24)
    display = _city_text + ("|" if _cursor_on else " ")
    txt(draw, 34, 75, display, 14, color=(255, 255, 255), anchor="lm")

    # "Go" button — rounded rectangle
    glass_rect(bg, 788, 54, 886, 96, r=24, rgb=(30, 100, 230), alpha=200, border=230)
    txt(draw, 837, 75, "Go", 14, bold=True, anchor="mm")

    # Clock pill
    glass_rect(bg, 14, 104, 680, 128, r=16)
    txt(draw, 24, 116, f"🕐  {now}", 11, color=(210, 230, 255))

    # City name
    txt(draw, 24, 138, city_name, 38, bold=True)

    # Main weather card
    glass_rect(bg, 14, 182, 886, 298, r=22)
    paste(bg, pil[key], 22, 192)
    txt(draw, 130, 192, temp, 44, bold=True)
    txt(draw, 132, 248, description, 14, color=(210, 228, 255))

    # Feels like inner card
    glass_rect(bg, 700, 193, 876, 290, r=18, alpha=45, border=90)
    txt(draw, 788, 213, "Feels Like", 12, color=(185, 215, 255), anchor="mm")
    txt(draw, 788, 248, feels, 22, bold=True, anchor="mm")

    # Details card
    glass_rect(bg, 14, 308, 886, 378, r=22)
    paste(bg, pil["humidity"], 30, 323)
    txt(draw, 68, 323, "Humidity", 10, color=(185, 215, 255))
    txt(draw, 68, 340, humidity, 15, bold=True)
    div = Image.new("RGBA", (1, 50), (255, 255, 255, 70))
    bg.paste(div, (298, 318), div)
    paste(bg, pil["wind"], 310, 323)
    txt(draw, 348, 323, "Wind", 10, color=(185, 215, 255))
    txt(draw, 348, 340, wind, 15, bold=True)
    bg.paste(div, (580, 318), div)
    paste(bg, pil["pressure"], 592, 323)
    txt(draw, 630, 323, "Pressure", 10, color=(185, 215, 255))
    txt(draw, 630, 340, pressure, 15, bold=True)

    # Refresh button — rounded rectangle, transparent
    glass_rect(bg, 280, 388, 620, 430, r=24, rgb=(30, 100, 230), alpha=200, border=230)
    txt(draw, 450, 409, "⟳  Refresh Weather", 13, bold=True, anchor="mm")

    # Forecast panel
    glass_rect(bg, 14, 438, 886, 632, r=22)
    txt(draw, 28, 450, "5-Day Forecast", 13, bold=True)
    xs = [24, 196, 368, 540, 712]
    for i, x in enumerate(xs):
        day = forecast["list"][i * 8]
        name = datetime.fromtimestamp(day["dt"]).strftime("%a")
        temp_f = f"{day['main']['temp']:.0f}°C"
        cond = day["weather"][0]["main"]
        fkey = get_key(cond)
        glass_rect(bg, x, 466, x + 148, 622, r=18, alpha=40, border=80)
        txt(draw, x + 74, 480, name, 12, bold=True, anchor="mm")
        paste(bg, pil[f"fc_{fkey}"], x + 50, 490)
        txt(draw, x + 74, 546, cond, 9, color=(185, 215, 255), anchor="mm")
        txt(draw, x + 74, 562, temp_f, 13, bold=True, anchor="mm")

    # Footer
    glass_rect(bg, 0, 634, 900, 650, r=0, alpha=90, border=0)
    txt(
        draw,
        450,
        642,
        f"⟳  Last updated: {now}",
        10,
        color=(185, 215, 255),
        anchor="mm",
    )

    global _photo
    _photo = ImageTk.PhotoImage(bg)
    canvas.itemconfig(canvas_img_id, image=_photo)

    # Invisible click zones for Go and Refresh buttons
    canvas.delete("weather_btns")
    canvas.create_rectangle(788, 54, 886, 96, fill="", outline="", tags="weather_btns")
    canvas.tag_bind("weather_btns", "<Button-1>", lambda e: get_weather())
    canvas.create_rectangle(
        280, 388, 620, 430, fill="", outline="", tags="weather_btns"
    )
    canvas.tag_bind("weather_btns", "<Button-1>", lambda e: get_weather(refresh=True))


# ── NAVIGATION & FETCH ────────────────────────────────────────────────────────
_last_data = _last_forecast = None
last_city = ""


def show_search(error=""):
    global _page, _last_data
    _page = "search"
    _last_data = None
    build_search(error)


def get_weather(refresh=False):
    global last_city, _last_data, _last_forecast, _city_text, _page
    city = last_city if refresh else _city_text.strip()
    if not city:
        return
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
    fore_url = f"http://api.openweathermap.org/data/2.5/forecast?q={city}&appid={API_KEY}&units=metric"
    try:
        data = requests.get(url, timeout=8).json()
        forecast = requests.get(fore_url, timeout=8).json()
    except Exception:
        show_search("Network error. Check connection.")
        return
    if data.get("cod") != 200:
        show_search("City not found. Try again.")
        return
    last_city = city
    _last_data, _last_forecast = data, forecast
    _page = "weather"
    build_weather(data, forecast)


# Clock redraw every minute
def tick():
    if _last_data and _page == "weather":
        build_weather(_last_data, _last_forecast)
    root.after(60000, tick)


tick()
show_search()
root.mainloop()