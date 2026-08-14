import tkinter as tk
from tkinter import messagebox
import requests
import os
from dotenv import load_dotenv
from PIL import Image, ImageTk
from io import BytesIO
from datetime import datetime
load_dotenv()

API_KEY = os.getenv("OPENWEATHER_API_KEY")
weather_icon_image = None


current_temperature_c = None
current_feels_like_c = None
is_fahrenheit = False

def toggle_unit():
    global is_fahrenheit

    if current_temperature_c is None:
        return

    is_fahrenheit = not is_fahrenheit

    if is_fahrenheit:
        temp = (current_temperature_c * 9 / 5) + 32
        feels = (current_feels_like_c * 9 / 5) + 32

        temperature_label.config(
            text=f"{temp:.1f} °F"
        )

        feels_like_label.config(
            text=f"🌡️ Feels like: {feels:.1f} °F"
        )

        unit_button.config(text="Switch to °C")

    else:
        temperature_label.config(
            text=f"{current_temperature_c:.1f} °C"
        )

        feels_like_label.config(
            text=f"🌡️ Feels like: {current_feels_like_c:.1f} °C"
        )

        unit_button.config(text="Switch to °F")

def get_hourly_forecast(city):
    try:
        forecast_url = "https://api.openweathermap.org/data/2.5/forecast"

        forecast_params = {
            "q": city,
            "appid": API_KEY,
            "units": "metric"
        }

        response = requests.get(
            forecast_url,
            params=forecast_params,
            timeout=10
        )

        if response.status_code != 200:
            return

        forecast_data = response.json()

        # Clear old forecast
        for widget in hourly_frame.winfo_children():
            widget.destroy()

        # Title
        hourly_title = tk.Label(
            hourly_frame,
            text="Next 6 Hours",
            font=("Arial", 15, "bold")
        )
        hourly_title.pack(pady=5)

        # Get next 2 forecast entries (3 hours each)
        for item in forecast_data["list"][:2]:

            time = datetime.strptime(
                item["dt_txt"],
                "%Y-%m-%d %H:%M:%S"
            ).strftime("%I %p")

            temp = item["main"]["temp"]

            condition = item["weather"][0]["description"].title()

            forecast_label = tk.Label(
                hourly_frame,
                text=f"{time}   {temp:.1f} °C   {condition}",
                font=("Arial", 11)
            )

            forecast_label.pack(pady=2)

    except requests.exceptions.RequestException:
        pass


def get_daily_forecast(city):
    try:
        forecast_url = "https://api.openweathermap.org/data/2.5/forecast"

        params = {
            "q": city,
            "appid": API_KEY,
            "units": "metric"
        }

        response = requests.get(
            forecast_url,
            params=params,
            timeout=10
        )

        if response.status_code != 200:
            return

        data = response.json()

        # Clear previous forecast
        for widget in daily_frame.winfo_children():
            widget.destroy()

        title = tk.Label(
            daily_frame,
            text="5-Day Forecast",
            font=("Arial", 15, "bold")
        )
        title.pack(pady=5)

        daily_data = {}

        for item in data["list"]:
            date = item["dt_txt"].split(" ")[0]

            if date not in daily_data:
                daily_data[date] = item

        for date, item in list(daily_data.items())[:5]:

            day = datetime.strptime(
                date,
                "%Y-%m-%d"
            ).strftime("%a")

            temp = item["main"]["temp"]

            condition = item["weather"][0]["description"].title()

            label = tk.Label(
                daily_frame,
                text=f"{day}: {temp:.1f} °C - {condition}",
                font=("Arial", 11)
            )

            label.pack(pady=2)

    except requests.exceptions.RequestException:
        pass

# ==========================
# Get Weather
# ==========================
def get_weather():
    city = city_entry.get().strip()

    if not city:
        messagebox.showerror(
            "Input Error",
            "Please enter a city name."
        )
        return

    if not API_KEY:
        messagebox.showerror(
            "API Error",
            "OpenWeather API key is missing."
        )
        return

    try:
        url = "https://api.openweathermap.org/data/2.5/weather"

        params = {
            "q": city,
            "appid": API_KEY,
            "units": "metric"
        }

        response = requests.get(
            url,
            params=params,
            timeout=10
        )

        data = response.json()

        if response.status_code == 404:
            messagebox.showerror(
                "City Not Found",
                "Please enter a valid city name."
            )
            return

        if response.status_code == 401:
            messagebox.showerror(
                "API Error",
                "Invalid or inactive API key."
            )
            return

        if response.status_code != 200:
            messagebox.showerror(
                "Weather Error",
                "Unable to fetch weather data."
            )
            return

        # Extract weather information
        global current_temperature_c, current_feels_like_c, is_fahrenheit

        temperature = data["main"]["temp"]
        feels_like = data["main"]["feels_like"]

        current_temperature_c = temperature
        current_feels_like_c = feels_like

        is_fahrenheit = False
        humidity = data["main"]["humidity"]

        condition = data["weather"][0]["description"].title()

        wind_speed = data["wind"]["speed"]
        # Get weather icon
        icon_code = data["weather"][0]["icon"]

        icon_url = f"https://openweathermap.org/img/wn/{icon_code}@2x.png"

        icon_response = requests.get(icon_url, timeout=10)

        icon_image = Image.open(BytesIO(icon_response.content))
        icon_image = icon_image.resize((80, 80))

        global weather_icon_image
        weather_icon_image = ImageTk.PhotoImage(icon_image)

        weather_icon_label.config(image=weather_icon_image)

        

        # Display results
        temperature_label.config(
            text=f"{temperature:.1f} °C"
        )

        condition_label.config(
            text=condition
        )

        humidity_label.config(
            text=f"💧 Humidity: {humidity}%"
        )

        wind_label.config(
            text=f"💨 Wind: {wind_speed} m/s"
        )

        feels_like_label.config(
            text=f"🌡️ Feels like: {feels_like:.1f} °C"
        )

        get_hourly_forecast(city)
        get_daily_forecast(city)

    except requests.exceptions.Timeout:
        messagebox.showerror(
            "Connection Error",
            "The weather request timed out."
        )

    except requests.exceptions.RequestException:
        messagebox.showerror(
            "Connection Error",
            "Unable to connect to the weather service."
        )

    except Exception:
        messagebox.showerror(
            "Error",
            "Something went wrong while fetching weather data."
        )

    # We'll connect the API here next


# ==========================
# Main Window
# ==========================
root = tk.Tk()
root.title("Weather App")
root.geometry("750x800")
root.resizable(False, False)


# ==========================
# Title
# ==========================
title_label = tk.Label(
    root,
    text="🌤️ Weather App",
    font=("Arial", 26, "bold")
)
title_label.pack(pady=10)


# ==========================
# City Input
# ==========================
city_label = tk.Label(
    root,
    text="Enter City Name",
    font=("Arial", 14)
)
city_label.pack(pady=5)

city_entry = tk.Entry(
    root,
    font=("Arial", 16),
    width=30,
    justify="center"
)
city_entry.pack(pady=10)


# ==========================
# Get Weather Button
# ==========================
get_weather_button = tk.Button(
    root,
    text="Get Weather",
    command=get_weather,
    font=("Arial", 13, "bold"),
    width=18
)
get_weather_button.pack(pady=15)


# ==========================
# Results Frame
# ==========================
results_frame = tk.Frame(root)
results_frame.pack(pady=5)

weather_icon_label = tk.Label(
    results_frame
)

weather_icon_label.pack(pady=5)


temperature_label = tk.Label(
    results_frame,
    text="-- °C",
    font=("Arial", 32, "bold")
)
temperature_label.pack(pady=5)


condition_label = tk.Label(
    results_frame,
    text="Weather condition",
    font=("Arial", 16)
)
condition_label.pack(pady=5)


humidity_label = tk.Label(
    results_frame,
    text="💧 Humidity: --%",
    font=("Arial", 13)
)
humidity_label.pack(pady=2)


wind_label = tk.Label(
    results_frame,
    text="💨 Wind: -- m/s",
    font=("Arial", 13)
)
wind_label.pack(pady=2)


feels_like_label = tk.Label(
    results_frame,
    text="🌡️ Feels like: -- °C",
    font=("Arial", 13)
)
feels_like_label.pack(pady=2)


unit_button = tk.Button(
    root,
    text="Switch to °F",
    command=toggle_unit,
    font=("Arial", 11, "bold")
)

unit_button.pack(pady=2)

# ==========================
# Forecast Section
# ==========================

forecast_frame = tk.Frame(root)
forecast_frame.pack(pady=0)

# 6-Hour Forecast
hourly_frame = tk.Frame(
    forecast_frame,
    relief="groove",
    borderwidth=1,
    padx=20,
    pady=10
)

hourly_frame.grid(
    row=0,
    column=0,
    padx=10,
    sticky="n"
)

# 5-Day Forecast
daily_frame = tk.Frame(
    forecast_frame,
    relief="groove",
    borderwidth=1,
    padx=20,
    pady=10
)

daily_frame.grid(
    row=0,
    column=1,
    padx=10,
    sticky="n"
)


# ==========================
# Run App
# ==========================
root.mainloop()