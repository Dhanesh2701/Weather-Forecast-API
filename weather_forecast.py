import os
import customtkinter as ctk
import requests
import threading
from datetime import datetime
from tkinter import messagebox

# ---------------- CONFIGURATION ----------------

API_KEY = os.getenv("OPENWEATHER_API_KEY")

BASE_URL = "https://api.openweathermap.org/data/2.5/"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


# ---------------- MAIN APPLICATION ----------------

class WeatherApp(ctk.CTk):

    def __init__(self):

        super().__init__()

        self.title("Weather Forecast Application")
        self.geometry("1000x750")
        self.minsize(850, 650)

        self.configure(fg_color="#101827")

        self.create_widgets()

    # ---------------- GUI DESIGN ----------------

    def create_widgets(self):

        # Header

        header = ctk.CTkLabel(
            self,
            text="☁ WEATHER FORECAST",
            font=("Arial", 30, "bold"),
            text_color="#60A5FA"
        )

        header.pack(pady=(25, 5))

        subtitle = ctk.CTkLabel(
            self,
            text="Real-time weather updates around the world",
            font=("Arial", 14),
            text_color="#9CA3AF"
        )

        subtitle.pack(pady=5)

        # Search Section

        search_frame = ctk.CTkFrame(
            self,
            fg_color="#1E293B",
            corner_radius=15
        )

        search_frame.pack(pady=20, padx=40, fill="x")

        self.city_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="Enter city name...",
            width=400,
            height=45,
            font=("Arial", 15),
            corner_radius=10
        )

        self.city_entry.pack(
            side="left",
            padx=20,
            pady=20,
            expand=True,
            fill="x"
        )

        self.search_button = ctk.CTkButton(
            search_frame,
            text="Search Weather",
            width=150,
            height=45,
            font=("Arial", 14, "bold"),
            command=self.search_weather
        )

        self.search_button.pack(
            side="right",
            padx=20
        )

        self.city_entry.bind(
            "<Return>",
            lambda event: self.search_weather()
        )

        # Status

        self.status_label = ctk.CTkLabel(
            self,
            text="Search for a city to view weather information",
            font=("Arial", 12),
            text_color="#9CA3AF"
        )

        self.status_label.pack(pady=5)

        # Main Weather Card

        self.weather_card = ctk.CTkFrame(
            self,
            fg_color="#1E293B",
            corner_radius=20
        )

        self.weather_card.pack(
            padx=40,
            pady=15,
            fill="x"
        )

        self.location_label = ctk.CTkLabel(
            self.weather_card,
            text="📍 City, Country",
            font=("Arial", 22, "bold")
        )

        self.location_label.pack(pady=(20, 5))

        self.date_label = ctk.CTkLabel(
            self.weather_card,
            text="",
            font=("Arial", 13),
            text_color="#9CA3AF"
        )

        self.date_label.pack()

        self.icon_label = ctk.CTkLabel(
            self.weather_card,
            text="🌤️",
            font=("Arial", 65)
        )

        self.icon_label.pack(pady=5)

        self.temp_label = ctk.CTkLabel(
            self.weather_card,
            text="--°C",
            font=("Arial", 55, "bold"),
            text_color="#60A5FA"
        )

        self.temp_label.pack()

        self.description_label = ctk.CTkLabel(
            self.weather_card,
            text="Weather condition",
            font=("Arial", 18)
        )

        self.description_label.pack(pady=(0, 20))

        # Weather Details

        details_frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        details_frame.pack(
            padx=40,
            pady=10,
            fill="x"
        )

        self.detail_labels = {}

        details = [
            ("Feels Like", "🌡️"),
            ("Humidity", "💧"),
            ("Pressure", "🌪️"),
            ("Wind Speed", "💨"),
            ("Sunrise", "🌅"),
            ("Sunset", "🌇")
        ]

        for i, (name, icon) in enumerate(details):

            card = ctk.CTkFrame(
                details_frame,
                fg_color="#1E293B",
                corner_radius=15
            )

            card.grid(
                row=i // 3,
                column=i % 3,
                padx=8,
                pady=8,
                sticky="nsew"
            )

            title = ctk.CTkLabel(
                card,
                text=f"{icon} {name}",
                font=("Arial", 13),
                text_color="#9CA3AF"
            )

            title.pack(pady=(15, 5))

            value = ctk.CTkLabel(
                card,
                text="--",
                font=("Arial", 19, "bold")
            )

            value.pack(pady=(5, 15))

            self.detail_labels[name] = value

        for i in range(3):
            details_frame.grid_columnconfigure(
                i,
                weight=1
            )

        # Forecast Section

        forecast_title = ctk.CTkLabel(
            self,
            text="5-DAY WEATHER FORECAST",
            font=("Arial", 20, "bold"),
            text_color="#60A5FA"
        )

        forecast_title.pack(pady=(20, 10))

        self.forecast_frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        self.forecast_frame.pack(
            padx=35,
            pady=5,
            fill="x"
        )

        for i in range(5):

            self.forecast_frame.grid_columnconfigure(
                i,
                weight=1
            )

        self.forecast_cards = []

        for i in range(5):

            card = ctk.CTkFrame(
                self.forecast_frame,
                fg_color="#1E293B",
                corner_radius=12
            )

            card.grid(
                row=0,
                column=i,
                padx=5,
                pady=5,
                sticky="nsew"
            )

            self.forecast_cards.append(card)

        # Footer

        footer = ctk.CTkLabel(
            self,
            text="Powered by OpenWeatherMap API",
            font=("Arial", 11),
            text_color="#64748B"
        )

        footer.pack(pady=15)

    # ---------------- WEATHER ICON ----------------

    def get_weather_icon(self, condition):

        icons = {
            "Clear": "☀️",
            "Clouds": "☁️",
            "Rain": "🌧️",
            "Drizzle": "🌦️",
            "Thunderstorm": "⛈️",
            "Snow": "❄️",
            "Mist": "🌫️",
            "Fog": "🌫️",
            "Haze": "🌫️",
            "Smoke": "🌫️"
        }

        return icons.get(condition, "🌤️")

    # ---------------- SEARCH WEATHER ----------------

    def search_weather(self):

        city = self.city_entry.get().strip()

        if not city:
            messagebox.showwarning(
                "Input Required",
                "Please enter a city name."
            )
            return

        if not API_KEY:
            messagebox.showerror(
                "API Key Missing",
                "Please enter your OpenWeatherMap API key."
            )
            return

        self.search_button.configure(
            state="disabled",
            text="Loading..."
        )

        self.status_label.configure(
            text="Fetching weather information..."
        )

        threading.Thread(
            target=self.fetch_weather,
            args=(city,),
            daemon=True
        ).start()

    # ---------------- FETCH WEATHER DATA ----------------

    def fetch_weather(self, city):

        try:

            params = {
                "q": city,
                "appid": API_KEY,
                "units": "metric"
            }

            current_response = requests.get(
                BASE_URL + "weather",
                params=params,
                timeout=15
            )

            current_response.raise_for_status()

            current_data = current_response.json()

            forecast_response = requests.get(
                BASE_URL + "forecast",
                params=params,
                timeout=15
            )

            forecast_response.raise_for_status()

            forecast_data = forecast_response.json()

            self.after(
                0,
                lambda: self.update_weather(
                    current_data,
                    forecast_data
                )
            )

        except requests.exceptions.HTTPError:

            self.after(
                0,
                lambda: self.show_error(
                    "City not found or API request failed."
                )
            )

        except requests.exceptions.RequestException:

            self.after(
                0,
                lambda: self.show_error(
                    "Network error. Check your internet connection."
                )
            )

        except Exception as e:

            self.after(
                0,
                lambda: self.show_error(str(e))
            )


    def update_weather(self, data, forecast):

        self.search_button.configure(
            state="normal",
            text="Search Weather"
        )

        city = data["name"]
        country = data["sys"]["country"]

        temperature = round(data["main"]["temp"])

        condition = data["weather"][0]["main"]

        description = data["weather"][0]["description"]

        icon = self.get_weather_icon(condition)

        self.location_label.configure(
            text=f"📍 {city}, {country}"
        )

        self.date_label.configure(
            text=datetime.now().strftime(
                "%A, %d %B %Y"
            )
        )

        self.icon_label.configure(text=icon)

        self.temp_label.configure(
            text=f"{temperature}°C"
        )

        self.description_label.configure(
            text=description.title()
        )

        # Additional details

        timezone_offset = data.get("timezone", 0)

        sunrise = datetime.fromtimestamp(
            data["sys"]["sunrise"] + timezone_offset
        ).strftime("%I:%M %p")

        sunset = datetime.fromtimestamp(
            data["sys"]["sunset"] + timezone_offset
        ).strftime("%I:%M %p")

        values = {
            "Feels Like": f"{round(data['main']['feels_like'])}°C",
            "Humidity": f"{data['main']['humidity']}%",
            "Pressure": f"{data['main']['pressure']} hPa",
            "Wind Speed": f"{data['wind']['speed']} m/s",
            "Sunrise": sunrise,
            "Sunset": sunset
        }

        for name, value in values.items():

            self.detail_labels[name].configure(
                text=value
            )

        self.update_forecast(forecast)

        self.status_label.configure(
            text="Weather information updated successfully.",
            text_color="#4ADE80"
        )

    # ---------------- FIVE DAY FORECAST ----------------

    def update_forecast(self, data):

        daily_data = {}

        for item in data["list"]:

            date = datetime.fromtimestamp(
                item["dt"] + data["city"]["timezone"]
            ).strftime("%Y-%m-%d")

            if date not in daily_data:
                daily_data[date] = []

            daily_data[date].append(item)

        dates = list(daily_data.keys())[:5]

        for card in self.forecast_cards:

            for widget in card.winfo_children():
                widget.destroy()

        for i, date in enumerate(dates):

            items = daily_data[date]

            temperatures = [
                item["main"]["temp"]
                for item in items
            ]

            average_temp = round(
                sum(temperatures) / len(temperatures)
            )

            # Use the forecast closest to noon

            representative = min(
                items,
                key=lambda x: abs(
                    int(
                        datetime.fromtimestamp(
                            x["dt"] + data["city"]["timezone"]
                        ).strftime("%H")
                    ) - 12
                )
            )

            condition = representative["weather"][0]["main"]

            icon = self.get_weather_icon(condition)

            day = datetime.strptime(
                date,
                "%Y-%m-%d"
            ).strftime("%a")

            card = self.forecast_cards[i]

            ctk.CTkLabel(
                card,
                text=day,
                font=("Arial", 14, "bold")
            ).pack(pady=(15, 5))

            ctk.CTkLabel(
                card,
                text=icon,
                font=("Arial", 28)
            ).pack(pady=5)

            ctk.CTkLabel(
                card,
                text=f"{average_temp}°C",
                font=("Arial", 19, "bold"),
                text_color="#60A5FA"
            ).pack(pady=5)

            ctk.CTkLabel(
                card,
                text=condition,
                font=("Arial", 11),
                text_color="#9CA3AF"
            ).pack(pady=(5, 15))

    # ---------------- ERROR HANDLING ----------------

    def show_error(self, error):

        self.search_button.configure(
            state="normal",
            text="Search Weather"
        )

        self.status_label.configure(
            text="Unable to retrieve weather information.",
            text_color="#F87171"
        )

        messagebox.showerror(
            "Weather Error",
            error
        )


# ---------------- RUN APPLICATION ----------------

if __name__ == "__main__":

    app = WeatherApp()

    app.mainloop()