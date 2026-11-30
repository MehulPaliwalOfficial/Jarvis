import json
import urllib.request


def Fetch_Atmospheric_Report(city_name="Jaipur", mode="jarvis"):
    """Fetch weather data with optional output modes (jarvis/raw/simple)"""

    print(f"[ JARVIS ]: Scanning atmospheric grid: {city_name}...")

    url = f"https://wttr.in/{city_name}?format=j1"

    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        req = urllib.request.Request(url, headers=headers)

        with urllib.request.urlopen(req, timeout=5) as response:
            raw_data = json.loads(response.read().decode())

        current = raw_data["current_condition"][0]

        data = {
            "city": city_name,
            "temp": current["temp_C"],
            "humidity": current["humidity"],
            "wind": current["windspeedKmph"],
            "condition": current["weatherDesc"][0]["value"]
        }

        # 🔹 RAW MODE (for AI / main.py)
        if mode == "raw":
            return data

        # 🔹 SIMPLE MODE
        elif mode == "simple":
            return f"{city_name}: {data['temp']}°C, {data['condition']}"

        # 🔹 JARVIS MODE (default)
        else:
            return (
                f"Atmospheric scan complete for {city_name}, Sir. "
                f"Temperature is {data['temp']}°C with {data['condition'].lower()}. "
                f"Humidity at {data['humidity']} percent, "
                f"and wind speed at {data['wind']} kilometers per hour."
            )

    except Exception as e:
        print(f"⚠️ [ERROR]: {e}")
        return "Weather systems are currently unreachable, Sir."


# =========================
# TEST MODE
# =========================
if __name__ == "__main__":
    print("=== Jarvis Weather System Active ===\n")

    print(Fetch_Atmospheric_Report("Delhi"))
    print(Fetch_Atmospheric_Report("Mumbai", mode="simple"))
    print(Fetch_Atmospheric_Report("London", mode="raw"))