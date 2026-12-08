import os
import urllib.parse
import requests

AIRPORT_ICAO = "KMSP"          # Your airport's 4-letter ICAO code
BULB_LABEL = "Weather Lamp"    # Exact name of your bulb in the LIFX app
BRIGHTNESS = 0.8               # 0.0 to 1.0 (80% brightness)

COLOR_MAP = {
    "VFR":  "green",
    "MVFR": "blue",
    "IFR":  "red",
    "LIFR": "purple",          # LIFX renders magenta/purple cleanly
}

def get_flight_category(icao):
    url = f"https://aviationweather.gov/api/data/metar?ids={icao}&format=json"
    headers = {"User-Agent": "LIFXWeatherLamp/1.0"}
    resp = requests.get(url, headers=headers, timeout=15)
    resp.raise_for_status()
    data = resp.json()
    return data[0].get("fltCat") if data else None

def set_lifx_color(color_name):
    token = os.environ["LIFX_TOKEN"]
    selector = urllib.parse.quote(f"label:{BULB_LABEL}")
    url = f"https://api.lifx.com/v1/lights/{selector}/state"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    payload = {
        "power": "on",         # Delete this line if you don't want the script turning the bulb on when you've switched it off in the app
        "color": color_name,
        "brightness": BRIGHTNESS,
        "duration": 2.0,       # Smooth 2-second fade
    }
    resp = requests.put(url, headers=headers, json=payload, timeout=15)
    resp.raise_for_status()
    print(f"Updated '{BULB_LABEL}' to {color_name}")

def main():
    category = get_flight_category(AIRPORT_ICAO)
    print(f"{AIRPORT_ICAO} flight category: {category}")
    color = COLOR_MAP.get(category)
    if color:
        set_lifx_color(color)
    else:
        print("No matching flight category returned; skipping.")

if __name__ == "__main__":
    main()
