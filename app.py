from flask import Flask, render_template, request
import requests
import time

app = Flask(__name__)

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
AQI_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"

CITY_CACHE = {}
CACHE_DURATION = 300

CITY_DATA = {
    "mumbai": {"latitude": 19.0760, "longitude": 72.8777, "population": 12442373},
    "pune": {"latitude": 18.5204, "longitude": 73.8567, "population": 3124458},
    "nagpur": {"latitude": 21.1458, "longitude": 79.0882, "population": 2405665},
    "nashik": {"latitude": 19.9975, "longitude": 73.7898, "population": 1486053},
    "jaipur": {"latitude": 26.9124, "longitude": 75.7873, "population": 3046163},
    "ahmedabad": {"latitude": 23.0225, "longitude": 72.5714, "population": 5570585},
    "hyderabad": {"latitude": 17.3850, "longitude": 78.4867, "population": 6731790},
    "chennai": {"latitude": 13.0827, "longitude": 80.2707, "population": 4646732},
    "kolkata": {"latitude": 22.5726, "longitude": 88.3639, "population": 4496694},
    "delhi": {"latitude": 28.6139, "longitude": 77.2090, "population": 11034555},
    "bengaluru": {"latitude": 12.9716, "longitude": 77.5946, "population": 8443675},
    "bangalore": {"latitude": 12.9716, "longitude": 77.5946, "population": 8443675},
    "surat": {"latitude": 21.1702, "longitude": 72.8311, "population": 4462002},
    "indore": {"latitude": 22.7196, "longitude": 75.8577, "population": 1960631},
    "lucknow": {"latitude": 26.8467, "longitude": 80.9462, "population": 2815601},
    "bhopal": {"latitude": 23.2599, "longitude": 77.4126, "population": 1798218},
    "patna": {"latitude": 25.5941, "longitude": 85.1376, "population": 1684222},
    "kochi": {"latitude": 9.9312, "longitude": 76.2673, "population": 677381},
    "goa": {"latitude": 15.4909, "longitude": 73.8278, "population": 1458545},
}

# Approximate city information for comparison purpose
CITY_INFO = {
 "mumbai": dict(state="Maharashtra", lang="Marathi, Hindi", edu=9, colleges="IIT Bombay, Mumbai University, NMIMS", pg=12000, student=22000, job=10, companies="TCS, Reliance, Banks, Film Industry", salary="Rs 5-10 LPA", rent=28000, metro="Yes", tour=9, places="Gateway of India, Marine Drive, Juhu Beach, Elephanta Caves, Bandra-Worli Sea Link", food="Vada Pav, Pav Bhaji, Bhel Puri", best="Nov-Feb", trip=10000, live=7, cost=45000, safety=8, crowd="Very High"),
 "pune": dict(state="Maharashtra", lang="Marathi, Hindi", edu=10, colleges="SPPU, COEP, Symbiosis, Fergusson College", pg=7000, student=14000, job=9, companies="Infosys, TCS, Wipro, Bajaj, Persistent", salary="Rs 4-9 LPA", rent=16000, metro="Yes", tour=8, places="Shaniwar Wada, Sinhagad Fort, Aga Khan Palace, Dagdusheth Temple, Lonavala nearby", food="Misal Pav, Mastani, Bhakarwadi", best="Oct-Feb", trip=7000, live=9, cost=30000, safety=8, crowd="High"),
 "nagpur": dict(state="Maharashtra", lang="Marathi, Hindi", edu=8, colleges="RTMNU, VNIT, AIIMS Nagpur, Raisoni", pg=5000, student=10000, job=7, companies="TCS, HCL, Mahindra, Haldiram", salary="Rs 3-6 LPA", rent=10000, metro="Yes", tour=7, places="Deekshabhoomi, Futala Lake, Raman Science Centre, Zero Mile, Tadoba nearby", food="Saoji Chicken, Tarri Poha, Orange Barfi", best="Oct-Feb", trip=5000, live=8, cost=22000, safety=8, crowd="Medium"),
 "nashik": dict(state="Maharashtra", lang="Marathi, Hindi", edu=7, colleges="KK Wagh, Sandip University, MVP Colleges", pg=4500, student=9000, job=6, companies="Mahindra, Bosch, HAL, Wineries", salary="Rs 3-5 LPA", rent=9000, metro="No", tour=8, places="Trimbakeshwar, Panchavati, Sula Vineyards, Ramkund, Anjaneri", food="Misal, Sabudana Vada, Grapes", best="Oct-Mar", trip=5000, live=8, cost=20000, safety=8, crowd="Medium"),
 "jaipur": dict(state="Rajasthan", lang="Hindi, Rajasthani", edu=8, colleges="MNIT, Rajasthan University, Manipal Jaipur", pg=5500, student=11000, job=7, companies="Infosys, Genpact, Tourism, Jewellery", salary="Rs 3-6 LPA", rent=11000, metro="Yes", tour=10, places="Hawa Mahal, Amber Fort, City Palace, Jantar Mantar, Nahargarh", food="Dal Baati, Pyaaz Kachori, Ghewar", best="Oct-Mar", trip=7000, live=8, cost=24000, safety=7, crowd="High"),
 "ahmedabad": dict(state="Gujarat", lang="Gujarati, Hindi", edu=9, colleges="IIM Ahmedabad, Gujarat University, Nirma", pg=6000, student=12000, job=8, companies="TCS, Adani, Zydus, Textile Industry", salary="Rs 4-8 LPA", rent=13000, metro="Yes", tour=7, places="Sabarmati Ashram, Kankaria Lake, Adalaj Stepwell, Science City", food="Dhokla, Fafda Jalebi, Gujarati Thali", best="Nov-Feb", trip=6000, live=8, cost=26000, safety=9, crowd="High"),
 "hyderabad": dict(state="Telangana", lang="Telugu, Hindi, Urdu", edu=9, colleges="IIT Hyderabad, Osmania University, IIIT Hyderabad", pg=7000, student=14000, job=10, companies="Microsoft, Google, Amazon, TCS, Infosys", salary="Rs 5-12 LPA", rent=15000, metro="Yes", tour=8, places="Charminar, Golconda Fort, Hussain Sagar, Ramoji Film City, Birla Mandir", food="Hyderabadi Biryani, Haleem, Irani Chai", best="Oct-Feb", trip=7000, live=9, cost=30000, safety=8, crowd="High"),
 "chennai": dict(state="Tamil Nadu", lang="Tamil, English", edu=9, colleges="IIT Madras, Anna University, Loyola College", pg=6500, student=13000, job=9, companies="TCS, Infosys, Hyundai, Ford, Cognizant", salary="Rs 4-9 LPA", rent=14000, metro="Yes", tour=7, places="Marina Beach, Kapaleeshwarar Temple, Fort St George, Mahabalipuram nearby", food="Idli Dosa, Filter Coffee, Chettinad Chicken", best="Nov-Feb", trip=7000, live=7, cost=28000, safety=8, crowd="High"),
 "kolkata": dict(state="West Bengal", lang="Bengali, Hindi", edu=9, colleges="Jadavpur University, Presidency, IIM Calcutta", pg=5000, student=10000, job=7, companies="TCS, Wipro, ITC, Coal India", salary="Rs 3-7 LPA", rent=11000, metro="Yes", tour=8, places="Victoria Memorial, Howrah Bridge, Dakshineswar, Park Street, Kumartuli", food="Rosogolla, Mishti Doi, Kathi Roll, Fish Curry", best="Oct-Feb", trip=6000, live=8, cost=23000, safety=7, crowd="High"),
 "delhi": dict(state="Delhi", lang="Hindi, English", edu=10, colleges="DU, IIT Delhi, JNU, AIIMS", pg=9000, student=18000, job=10, companies="Google, Microsoft, Startups, Govt Offices", salary="Rs 5-12 LPA", rent=20000, metro="Yes", tour=10, places="India Gate, Red Fort, Qutub Minar, Lotus Temple, Humayun Tomb", food="Chole Bhature, Paratha, Butter Chicken, Chaat", best="Oct-Mar", trip=9000, live=6, cost=38000, safety=6, crowd="Very High"),
 "bengaluru": dict(state="Karnataka", lang="Kannada, English, Hindi", edu=9, colleges="IISc, Christ University, RV College, PES", pg=8000, student=16000, job=10, companies="Google, Microsoft, Amazon, Flipkart, Infosys", salary="Rs 6-14 LPA", rent=18000, metro="Yes", tour=7, places="Lalbagh, Cubbon Park, Bangalore Palace, ISKCON, Nandi Hills nearby", food="Masala Dosa, Bisi Bele Bath, Filter Coffee", best="All Year", trip=8000, live=8, cost=35000, safety=7, crowd="Very High"),
 "surat": dict(state="Gujarat", lang="Gujarati, Hindi", edu=7, colleges="SVNIT, Veer Narmad University", pg=5000, student=10000, job=8, companies="Diamond Industry, Textile, Reliance, ONGC", salary="Rs 3-7 LPA", rent=10000, metro="Under Construction", tour=6, places="Dumas Beach, Surat Castle, Science Centre, Ambika Niketan", food="Surti Locho, Undhiyu, Ghari", best="Nov-Feb", trip=5000, live=8, cost=22000, safety=9, crowd="High"),
 "indore": dict(state="Madhya Pradesh", lang="Hindi", edu=8, colleges="IIM Indore, IIT Indore, DAVV", pg=5000, student=10000, job=7, companies="TCS, Infosys, Impetus, Yash Technologies", salary="Rs 3-7 LPA", rent=10000, metro="Under Construction", tour=7, places="Rajwada, Sarafa Bazaar, Lal Bagh Palace, Patalpani Waterfall", food="Poha Jalebi, Bhutte Ka Kees, Sarafa Street Food", best="Oct-Mar", trip=5000, live=9, cost=21000, safety=8, crowd="Medium"),
 "lucknow": dict(state="Uttar Pradesh", lang="Hindi, Urdu", edu=8, colleges="Lucknow University, IIM Lucknow, KGMU", pg=5000, student=10000, job=6, companies="TCS, HCL, Govt Offices", salary="Rs 3-6 LPA", rent=10000, metro="Yes", tour=8, places="Bara Imambara, Rumi Darwaza, Residency, Hazratganj", food="Tunday Kebab, Biryani, Basket Chaat", best="Oct-Mar", trip=5500, live=8, cost=21000, safety=7, crowd="High"),
 "bhopal": dict(state="Madhya Pradesh", lang="Hindi", edu=7, colleges="MANIT, Barkatullah University, AIIMS Bhopal", pg=4500, student=9000, job=6, companies="TCS, BHEL, Govt Offices", salary="Rs 3-5 LPA", rent=9000, metro="Under Construction", tour=7, places="Upper Lake, Van Vihar, Taj-ul-Masajid, Sanchi nearby", food="Poha, Bhopali Gosht, Jalebi", best="Oct-Mar", trip=5000, live=8, cost=20000, safety=8, crowd="Medium"),
 "patna": dict(state="Bihar", lang="Hindi, Magahi", edu=7, colleges="Patna University, IIT Patna, AIIMS Patna", pg=4000, student=8500, job=5, companies="TCS, Govt Offices, Banks", salary="Rs 2.5-5 LPA", rent=8000, metro="Under Construction", tour=6, places="Golghar, Patna Sahib Gurudwara, Bihar Museum, Gandhi Maidan", food="Litti Chokha, Sattu Paratha, Khaja", best="Oct-Mar", trip=4500, live=6, cost=18000, safety=6, crowd="High"),
 "kochi": dict(state="Kerala", lang="Malayalam, English", edu=8, colleges="CUSAT, Sacred Heart College, Rajagiri", pg=5500, student=11000, job=7, companies="TCS, Wipro, Infopark, Port and Shipping", salary="Rs 3-7 LPA", rent=11000, metro="Yes", tour=9, places="Fort Kochi, Chinese Fishing Nets, Mattancherry Palace, Marine Drive, Alleppey nearby", food="Kerala Sadya, Appam, Fish Curry", best="Oct-Mar", trip=8000, live=9, cost=24000, safety=9, crowd="Medium"),
 "goa": dict(state="Goa", lang="Konkani, Hindi, English", edu=6, colleges="Goa University, BITS Pilani Goa, NIT Goa", pg=7000, student=15000, job=6, companies="Tourism, Hotels, IT Startups, Pharma", salary="Rs 3-6 LPA", rent=15000, metro="No", tour=10, places="Baga Beach, Basilica of Bom Jesus, Dudhsagar Falls, Fort Aguada, Palolem Beach", food="Fish Thali, Prawn Curry, Bebinca", best="Nov-Feb", trip=12000, live=8, cost=32000, safety=8, crowd="High in Season"),
}
CITY_INFO["bangalore"] = CITY_INFO["bengaluru"]

WEATHER_CODES = {
    0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Fog", 48: "Rime fog", 51: "Light drizzle", 53: "Drizzle",
    55: "Dense drizzle", 61: "Light rain", 63: "Moderate rain", 65: "Heavy rain",
    71: "Light snow", 73: "Moderate snow", 75: "Heavy snow", 80: "Rain showers",
    81: "Moderate rain showers", 82: "Heavy rain showers",
    95: "Thunderstorm", 96: "Thunderstorm with hail", 99: "Thunderstorm with heavy hail"
}

def get_json(url, params):
    headers = {"User-Agent": "City-Comparison-Explorer/1.0"}
    response = requests.get(url, params=params, timeout=30, headers=headers)
    response.raise_for_status()
    result = response.json()
    if result.get("error"):
        raise ValueError(result.get("reason", "API error"))
    return result

def find_place(city):
    key = city.casefold()
    if key in CITY_DATA:
        item = CITY_DATA[key]
        name = "Bengaluru" if key == "bangalore" else city.title()
        return {"name": name, "country": "India", "country_code": "IN",
                "latitude": item["latitude"], "longitude": item["longitude"],
                "timezone": "Asia/Kolkata"}
    result = get_json(GEOCODING_URL, {"name": city, "count": 10, "language": "en", "format": "json"})
    places = result.get("results") or []
    if not places:
        return None
    place = next((p for p in places if p.get("name", "").casefold() == key), places[0])
    return {"name": place["name"], "country": place.get("country", "Unknown"),
            "country_code": place.get("country_code", ""),
            "latitude": place["latitude"], "longitude": place["longitude"],
            "timezone": place.get("timezone", "Unavailable")}

def get_weather(latitude, longitude, city_name=""):
    try:
        weather = get_json(WEATHER_URL, {
            "latitude": latitude, "longitude": longitude,
            "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,apparent_temperature,precipitation,weather_code,surface_pressure,cloud_cover,is_day",
            "daily": "sunrise,sunset,temperature_2m_max,temperature_2m_min,precipitation_probability_max",
            "wind_speed_unit": "kmh", "timezone": "auto", "forecast_days": 1
        })
        current = weather.get("current", {})
        daily = weather.get("daily", {})
        if current.get("temperature_2m") is not None:
            sunrise = (daily.get("sunrise") or [None])[0]
            sunset = (daily.get("sunset") or [None])[0]
            return {
                "temperature": current.get("temperature_2m"),
                "feels_like": current.get("apparent_temperature"),
                "humidity": current.get("relative_humidity_2m"),
                "wind": current.get("wind_speed_10m"),
                "precipitation": current.get("precipitation"),
                "pressure": current.get("surface_pressure"),
                "clouds": current.get("cloud_cover"),
                "is_day": current.get("is_day"),
                "sunrise": sunrise[11:16] if sunrise else None,
                "sunset": sunset[11:16] if sunset else None,
                "temp_max": (daily.get("temperature_2m_max") or [None])[0],
                "temp_min": (daily.get("temperature_2m_min") or [None])[0],
                "rain_chance": (daily.get("precipitation_probability_max") or [None])[0],
                "weather_description": WEATHER_CODES.get(current.get("weather_code"), "Unknown"),
                "timezone": weather.get("timezone", "Unavailable")
            }
    except Exception as e:
        print(f"Open-Meteo failed, trying backup: {e}")
    try:
        backup = get_json(f"https://wttr.in/{city_name}?format=j1", {})
        cond = backup["current_condition"][0]
        return {"temperature": float(cond.get("temp_C")), "feels_like": float(cond.get("FeelsLikeC")),
                "humidity": float(cond.get("humidity")), "wind": float(cond.get("windspeedKmph")),
                "precipitation": float(cond.get("precipMM", 0)),
                "weather_description": cond.get("weatherDesc", [{}])[0].get("value", "Unknown"),
                "timezone": "Asia/Kolkata"}
    except Exception as e:
        raise ValueError(f"Both weather APIs failed: {e}")

def get_aqi(latitude, longitude):
    try:
        result = get_json(AQI_URL, {"latitude": latitude, "longitude": longitude,
                                    "current": "us_aqi,pm2_5,pm10", "timezone": "auto"})
        current = result.get("current", {})
        return {"aqi": current.get("us_aqi"), "pm25": current.get("pm2_5"), "pm10": current.get("pm10")}
    except Exception:
        return {"aqi": None, "pm25": None, "pm10": None}

def aqi_label(aqi):
    if aqi is None: return "Unavailable"
    if aqi <= 50: return "Good"
    if aqi <= 100: return "Moderate"
    if aqi <= 150: return "Unhealthy for Sensitive"
    if aqi <= 200: return "Unhealthy"
    if aqi <= 300: return "Very Unhealthy"
    return "Hazardous"

def get_city_data(city):
    city = (city or "").strip()
    if not city:
        return None, "Please enter a city name."
    key = city.casefold()
    now = time.time()
    cached = CITY_CACHE.get(key)
    if cached and now - cached["time"] < CACHE_DURATION:
        return cached["data"], None
    try:
        place = find_place(city)
        if not place:
            return None, f"City not found: {city}"
        lookup = place["name"].casefold()
        population = CITY_DATA.get(lookup, {}).get("population")
        info = CITY_INFO.get(lookup)
        data = {"name": place["name"], "city": place["name"], "country": place["country"],
                "country_code": place["country_code"], "latitude": place["latitude"],
                "longitude": place["longitude"], "timezone": place["timezone"],
                "temperature": None, "feels_like": None, "humidity": None, "wind": None,
                "precipitation": None, "pressure": None, "clouds": None, "sunrise": None,
                "sunset": None, "temp_max": None, "temp_min": None, "rain_chance": None,
                "aqi": None, "pm25": None, "pm10": None, "aqi_label": "Unavailable",
                "weather_description": "Weather temporarily unavailable", "weather_error": None,
                "population": population, "population_year": 2011 if population is not None else None,
                "info": info}
        try:
            data.update(get_weather(place["latitude"], place["longitude"], place["name"]))
        except (requests.RequestException, ValueError, TypeError) as error:
            data["weather_error"] = str(error)
        data.update(get_aqi(place["latitude"], place["longitude"]))
        data["aqi_label"] = aqi_label(data.get("aqi"))
        CITY_CACHE[key] = {"time": now if data["temperature"] is not None else now - 270, "data": data}
        return data, None
    except requests.HTTPError as error:
        status = error.response.status_code if error.response is not None else 0
        if status == 429:
            return None, "Service is busy. Please try again shortly."
        return None, "Could not retrieve city information."
    except requests.RequestException:
        return None, "Could not connect to the city service."
    except (ValueError, KeyError, TypeError):
        return None, "City information could not be processed."

def number(value):
    try:
        return None if value is None else float(value)
    except (TypeError, ValueError):
        return None

def make_comparison(city1, city2):
    rows = []
    parameters = [("Temperature", "temperature", "°C"), ("Feels Like", "feels_like", "°C"),
                  ("Humidity", "humidity", "%"), ("Wind Speed", "wind", "km/h"),
                  ("Precipitation", "precipitation", "mm"), ("Cloud Cover", "clouds", "%"),
                  ("Pressure", "pressure", "hPa"), ("Air Quality Index (AQI)", "aqi", ""),
                  ("Population (Census 2011)", "population", "people")]
    for label, key, unit in parameters:
        a, b = number(city1.get(key)), number(city2.get(key))
        if a is None or b is None:
            continue
        whole = key in ("population", "aqi", "clouds", "humidity")
        rows.append({"parameter": label, "unit": unit,
                     "city1_value": int(a) if whole else round(a, 1),
                     "city2_value": int(b) if whole else round(b, 1),
                     "difference": int(abs(a-b)) if whole else round(abs(a-b), 1)})
    return rows

def make_insights(city1, city2):
    insights = []
    parameters = [("🌡️", "Temperature", "temperature", "°C"), ("💧", "Humidity", "humidity", "%"),
                  ("💨", "Wind Speed", "wind", "km/h"), ("🌧️", "Precipitation", "precipitation", "mm"),
                  ("😷", "AQI", "aqi", ""), ("👥", "Population", "population", "people")]
    for icon, label, key, unit in parameters:
        a, b = number(city1.get(key)), number(city2.get(key))
        if a is None or b is None:
            continue
        difference = abs(a-b)
        if difference < 0.05:
            message = f"{label} is almost the same in both cities."
        elif key == "aqi":
            cleaner = city2["name"] if a > b else city1["name"]
            message = f"{cleaner} has cleaner air. AQI difference is {difference:,.0f}."
        elif a > b:
            message = f"{city1['name']} has higher {label.lower()} than {city2['name']} by {difference:,.1f} {unit}."
        else:
            message = f"{city2['name']} has higher {label.lower()} than {city1['name']} by {difference:,.1f} {unit}."
        insights.append({"icon": icon, "title": label, "text": message})
    return insights

PURPOSES = {
 "education": ("🎓", "Education", "edu"),
 "job": ("💼", "Job", "job"),
 "tourism": ("✈️", "Tourism", "tour"),
 "living": ("🏠", "Living", "live"),
}

def money(value):
    return "Rs {:,}".format(value) if isinstance(value, (int, float)) else value

def purpose_rows(city1, city2, purpose):
    i1, i2 = city1.get("info"), city2.get("info")
    if not i1 or not i2:
        return []
    if purpose == "education":
        fields = [("🎓 Education Score", "edu", "/10"), ("🏫 Top Colleges", "colleges", ""),
                  ("🛏️ PG / Hostel Rent", "pg", "/month"), ("💰 Student Monthly Cost", "student", "/month"),
                  ("🗣️ Language", "lang", ""), ("🛡️ Safety Score", "safety", "/10")]
    elif purpose == "job":
        fields = [("💼 Job Score", "job", "/10"), ("🏢 Top Companies / Sectors", "companies", ""),
                  ("💵 Average Salary", "salary", ""), ("🏠 1BHK Rent", "rent", "/month"),
                  ("🚇 Metro", "metro", ""), ("💰 Monthly Living Cost", "cost", "/month")]
    elif purpose == "tourism":
        fields = [("✈️ Tourism Score", "tour", "/10"), ("📍 Famous Places", "places", ""),
                  ("🍽️ Famous Food", "food", ""), ("📅 Best Time to Visit", "best", ""),
                  ("💰 2-Day Trip Cost (approx)", "trip", ""), ("👥 Crowd", "crowd", "")]
    else:
        fields = [("🏠 Living Score", "live", "/10"), ("🏠 1BHK Rent", "rent", "/month"),
                  ("💰 Monthly Living Cost", "cost", "/month"), ("🚇 Metro", "metro", ""),
                  ("🛡️ Safety Score", "safety", "/10"), ("🗣️ Language", "lang", "")]
    rows = []
    for label, key, suffix in fields:
        v1, v2 = i1.get(key), i2.get(key)
        if key in ("pg", "student", "rent", "cost", "trip"):
            v1, v2 = money(v1), money(v2)
        rows.append({"label": label, "v1": f"{v1}{suffix}", "v2": f"{v2}{suffix}"})
    return rows

def make_verdict(city1, city2, purpose):
    icon, label, key = PURPOSES.get(purpose, PURPOSES["education"])
    i1, i2 = city1.get("info"), city2.get("info")
    if not i1 or not i2:
        missing = [c["name"] for c in (city1, city2) if not c.get("info")]
        return {"title": f"{icon} {label} Verdict",
                "text": f"Detailed {label.lower()} data is available for major Indian cities only. "
                        f"No detailed data for: {', '.join(missing)}. Weather and AQI comparison is shown above."}
    s1, s2 = i1[key], i2[key]
    if s1 == s2:
        text = (f"Both cities are equally good for {label.lower()} with a score of {s1}/10. "
                f"Choose based on cost, weather and distance from home.")
    else:
        winner, loser = (city1, city2) if s1 > s2 else (city2, city1)
        ws, ls = max(s1, s2), min(s1, s2)
        text = (f"For {label.lower()}, {winner['name']} is the better choice with a score of {ws}/10, "
                f"compared to {loser['name']} at {ls}/10.")
    return {"title": f"{icon} Final Verdict: {label}", "text": text}

@app.route("/")
def home():
    return render_template("index.html", purpose="education", cities=sorted(CITY_INFO.keys()))

@app.route("/compare", methods=["GET", "POST"])
def compare():
    if request.method == "GET":
        return render_template("index.html", purpose="education", cities=sorted(CITY_INFO.keys()))
    name1 = request.form.get("city1", "").strip()
    name2 = request.form.get("city2", "").strip()
    purpose = request.form.get("purpose", "education")
    if purpose not in PURPOSES:
        purpose = "education"
    common = dict(purpose=purpose, cities=sorted(CITY_INFO.keys()),
                  city_input1=name1, city_input2=name2)
    if not name1 or not name2:
        return render_template("index.html", error="Please enter both city names.", **common)
    if name1.casefold() == name2.casefold():
        return render_template("index.html", error="Please enter two different cities.", **common)
    city1, error = get_city_data(name1)
    if error:
        return render_template("index.html", error=error, **common)
    city2, error = get_city_data(name2)
    if error:
        return render_template("index.html", error=error, **common)
    return render_template("index.html", city1=city1, city2=city2,
                           comparison=make_comparison(city1, city2),
                           insights=make_insights(city1, city2),
                           purpose_rows=purpose_rows(city1, city2, purpose),
                           verdict=make_verdict(city1, city2, purpose), **common)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
