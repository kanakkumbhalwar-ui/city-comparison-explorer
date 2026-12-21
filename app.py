
from flask import Flask, render_template, request
import requests
import time

app = Flask(__name__)

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

CITY_CACHE = {}
CACHE_DURATION = 300

CITY_DATA = {
    "mumbai": {
        "latitude": 19.0760, "longitude": 72.8777,
        "population": 12442373
    },
    "pune": {
        "latitude": 18.5204, "longitude": 73.8567,
        "population": 3124458
    },
    "nagpur": {
        "latitude": 21.1458, "longitude": 79.0882,
        "population": 2405665
    },
    "nashik": {
        "latitude": 19.9975, "longitude": 73.7898,
        "population": 1486053
    },
    "jaipur": {
        "latitude": 26.9124, "longitude": 75.7873,
        "population": 3046163
    },
    "ahmedabad": {
        "latitude": 23.0225, "longitude": 72.5714,
        "population": 5570585
    },
    "hyderabad": {
        "latitude": 17.3850, "longitude": 78.4867,
        "population": 6731790
    },
    "chennai": {
        "latitude": 13.0827, "longitude": 80.2707,
        "population": 4646732
    },
    "kolkata": {
        "latitude": 22.5726, "longitude": 88.3639,
        "population": 4496694
    },
    "delhi": {
        "latitude": 28.6139, "longitude": 77.2090,
        "population": 11034555
    },
    "bengaluru": {
        "latitude": 12.9716, "longitude": 77.5946,
        "population": 8443675
    },
    "surat": {
        "latitude": 21.1702, "longitude": 72.8311,
        "population": 4462002
    }
}

WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Rime fog",
    51: "Light drizzle",
    53: "Drizzle",
    55: "Dense drizzle",
    61: "Light rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Light snow",
    73: "Moderate snow",
    75: "Heavy snow",
    80: "Rain showers",
    81: "Moderate rain showers",
    82: "Heavy rain showers",
    95: "Thunderstorm",
    96: "Thunderstorm with hail",
    99: "Thunderstorm with heavy hail"
}


def get_json(url, params, retries=1):
    """Fetch JSON with a limited retry for temporary server errors."""

    for attempt in range(retries + 1):
        try:
            response = requests.get(
                url,
                params=params,
                timeout=15
            )

            if response.status_code == 429 or response.status_code >= 500:
                if attempt < retries:
                    time.sleep(1.5)
                    continue

            response.raise_for_status()
            return response.json()

        except requests.HTTPError:
            raise
        except requests.RequestException:
            if attempt == retries:
                raise
            time.sleep(1)

    return {}


def find_place(city):
    """Find city coordinates and timezone."""

    key = city.casefold()
    local_city = CITY_DATA.get(key)

    if local_city:
        return {
            "name": city.title(),
            "country": "India",
            "country_code": "IN",
            "latitude": local_city["latitude"],
            "longitude": local_city["longitude"],
            "timezone": "Asia/Kolkata"
        }

    result = get_json(
        GEOCODING_URL,
        {
            "name": city,
            "count": 10,
            "language": "en",
            "format": "json"
        }
    )

    places = result.get("results") or []

    if not places:
        return None

    # Prefer an exact city-name match.
    place = next(
        (
            item for item in places
            if item.get("name", "").casefold() == key
        ),
        places[0]
    )

    return {
        "name": place.get("name", city.title()),
        "country": place.get("country", "Unknown"),
        "country_code": place.get("country_code", ""),
        "latitude": place.get("latitude"),
        "longitude": place.get("longitude"),
        "timezone": place.get("timezone", "Unavailable")
    }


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
            return None, f"City not found: {city}. Check spelling."

        population = CITY_DATA.get(
            place["name"].casefold(), {}
        ).get("population")

        data = {
            "name": place["name"],
            "city": place["name"],
            "country": place["country"],
            "country_code": place["country_code"],
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "timezone": place["timezone"],
            "temperature": None,
            "feels_like": None,
            "humidity": None,
            "wind": None,
            "precipitation": None,
            "weather_description": "Weather temporarily unavailable",
            "population": population,
            "population_year": 2011 if population is not None else None
        }

        # Fetch current weather separately.
        try:
            weather = get_json(
                WEATHER_URL,
                {
                    "latitude": place["latitude"],
                    "longitude": place["longitude"],
                    "current": (
                        "temperature_2m,"
                        "relative_humidity_2m,"
                        "wind_speed_10m,"
                        "apparent_temperature,"
                        "precipitation,"
                        "weather_code"
                    ),
                    "wind_speed_unit": "kmh",
                    "timezone": "auto"
                }
            )

            current = weather.get("current") or {}

            if current:
                code = current.get("weather_code")

                data.update({
                    "timezone": weather.get(
                        "timezone",
                        place["timezone"]
                    ),
                    "temperature": current.get("temperature_2m"),
                    "feels_like": current.get("apparent_temperature"),
                    "humidity": current.get("relative_humidity_2m"),
                    "wind": current.get("wind_speed_10m"),
                    "precipitation": current.get("precipitation"),
                    "weather_description": WEATHER_CODES.get(
                        code,
                        "Weather information unavailable"
                    )
                })

        except requests.RequestException as error:
            app.logger.warning(
                "Weather request failed for %s: %s",
                city, error
            )

        except (ValueError, TypeError) as error:
            app.logger.warning(
                "Weather data processing failed for %s: %s",
                city, error
            )

        # Cache successful weather data for five minutes.
        # If weather is unavailable, retry sooner.
        weather_available = data["temperature"] is not None

        CITY_CACHE[key] = {
            "time": now if weather_available else now - CACHE_DURATION + 30,
            "data": data
        }

        return data, None

    except requests.HTTPError as error:
        status = (
            error.response.status_code
            if error.response is not None else "Unknown"
        )

        app.logger.warning(
            "API error for %s: %s", city, status
        )

        if status == 429:
            return None, "City service is busy. Please try again shortly."

        return None, "Could not retrieve city information. Please try again."

    except requests.Timeout:
        return None, "Request timed out. Please try again."

    except requests.RequestException:
        app.logger.exception("City lookup failed for %s", city)
        return None, "Could not connect to the city service."

    except (ValueError, KeyError, TypeError):
        app.logger.exception("Data processing failed for %s", city)
        return None, "City information could not be processed."


def number(value):
    try:
        if value is None:
            return None
        return float(value)
    except (TypeError, ValueError):
        return None


def make_comparison(city1, city2):
    rows = []

    parameters = [
        ("Temperature", "temperature", "°C"),
        ("Humidity", "humidity", "%"),
        ("Wind Speed", "wind", "km/h"),
        ("Feels Like", "feels_like", "°C"),
        ("Precipitation", "precipitation", "mm"),
        ("Population (Census 2011)", "population", "people")
    ]

    for label, key, unit in parameters:
        a = number(city1.get(key))
        b = number(city2.get(key))

        if a is None or b is None:
            continue

        is_population = key == "population"

        rows.append({
            "parameter": label,
            "city1": int(a) if is_population else round(a, 1),
            "city2": int(b) if is_population else round(b, 1),
            "difference": (
                int(abs(a - b))
                if is_population else round(abs(a - b), 1)
            ),
            "unit": unit
        })

    return rows


def make_insights(city1, city2):
    insights = []

    parameters = [
        ("🌡️", "Temperature", "temperature", "°C"),
        ("💧", "Humidity", "humidity", "%"),
        ("💨", "Wind Speed", "wind", "km/h"),
        ("🌧️", "Precipitation", "precipitation", "mm"),
        ("👥", "Population (Census 2011)", "population", "people")
    ]

    for icon, label, key, unit in parameters:
        a = number(city1.get(key))
        b = number(city2.get(key))

        if a is None or b is None:
            continue

        difference = abs(a - b)

        if difference < 0.05:
            message = f"{label} is almost the same in both cities."
        elif a > b:
            message = (
                f"{city1['name']} has a higher {label.lower()} "
                f"than {city2['name']} by {difference:,.1f} {unit}."
            )
        else:
            message = (
                f"{city2['name']} has a higher {label.lower()} "
                f"than {city1['name']} by {difference:,.1f} {unit}."
            )

        insights.append({
            "icon": icon,
            "title": label,
            "text": message
        })

    return insights


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/compare", methods=["GET", "POST"])
def compare():
    if request.method == "GET":
        return render_template("index.html")

    name1 = request.form.get("city1", "").strip()
    name2 = request.form.get("city2", "").strip()

    if not name1 or not name2:
        return render_template(
            "index.html",
            error="Please enter both city names.",
            city_input1=name1,
            city_input2=name2
        )

    if name1.casefold() == name2.casefold():
        return render_template(
            "index.html",
            error="Please enter two different cities.",
            city_input1=name1,
            city_input2=name2
        )

    city1, error = get_city_data(name1)

    if error:
        return render_template(
            "index.html",
            error=error,
            city_input1=name1,
            city_input2=name2
        )

    city2, error = get_city_data(name2)

    if error:
        return render_template(
            "index.html",
            error=error,
            city_input1=name1,
            city_input2=name2
        )

    comparison = make_comparison(city1, city2)
    insights = make_insights(city1, city2)

    return render_template(
        "index.html",
        city1=city1,
        city2=city2,
        comparison=comparison,
        insights=insights
    )


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )
