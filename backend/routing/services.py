
import math
from datetime import timezone, timedelta

import requests
from django.conf import settings


MAPBOX_GEOCODING_URL = (
    "https://api.mapbox.com/geocoding/v5/mapbox.places"
)

MAPBOX_DIRECTIONS_URL = (
    "https://api.mapbox.com/directions/v5/mapbox/driving"
)

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"


def unavailable_weather(forecast_time=None):
    """Return a weather reading when forecast data is unavailable."""

    return {
        "forecast_time": forecast_time,
        "available": False,
        "wind_mph": None,
        "rain_inches_per_hour": None,
        "snow_inches_per_hour": None,
    }


def unavailable_risk():
    """Return an unavailable risk result."""

    return {
        "wind_risk": "Unavailable",
        "rain_risk": "Unavailable",
        "snow_risk": "Unavailable",
        "overall_risk": "Unavailable",
    }


def geocode_location(place):
    """Convert a place name into longitude and latitude."""

    token = settings.MAPBOX_ACCESS_TOKEN

    if not token:
        raise ValueError("Mapbox access token is not configured.")

    url = f"{MAPBOX_GEOCODING_URL}/{requests.utils.quote(place)}.json"

    response = requests.get(
        url,
        params={"access_token": token, "limit": 1},
        timeout=20,
    )
    response.raise_for_status()

    data = response.json()
    features = data.get("features", [])

    if not features:
        raise ValueError(f"Location not found: {place}")

    longitude, latitude = features[0]["center"]

    return {
        "longitude": longitude,
        "latitude": latitude,
        "place_name": features[0]["place_name"],
    }


def get_routes(origin, destination):
    """Fetch available driving routes from Mapbox."""

    token = settings.MAPBOX_ACCESS_TOKEN

    if not token:
        raise ValueError("Mapbox access token is not configured.")

    start = geocode_location(origin)
    end = geocode_location(destination)

    coordinates = (
        f"{start['longitude']},{start['latitude']};"
        f"{end['longitude']},{end['latitude']}"
    )

    url = f"{MAPBOX_DIRECTIONS_URL}/{coordinates}"

    response = requests.get(
        url,
        params={
            "access_token": token,
            "alternatives": "true",
            "geometries": "geojson",
            "overview": "full",
            "steps": "false",
        },
        timeout=30,
    )
    response.raise_for_status()

    data = response.json()

    if data.get("code") != "Ok":
        raise ValueError(
            data.get("message", "Unable to find routes.")
        )

    routes = []

    for index, route in enumerate(data.get("routes", [])):
        routes.append({
            "route_id": index + 1,
            "distance_miles": round(
                route["distance"] / 1609.344, 2
            ),
            "duration_minutes": round(
                route["duration"] / 60, 2
            ),
            "geometry": route["geometry"],
        })

    if not routes:
        raise ValueError("Mapbox returned no available routes.")

    return {
        "origin": start,
        "destination": end,
        "route_count": len(routes),
        "routes": routes,
    }


def convert_weather_reading(hourly, index, forecast_time):
    """Convert one Open-Meteo reading into the app's weather units."""

    wind = hourly["wind_speed_10m"][index]
    rain = hourly["precipitation"][index]
    snow = hourly["snowfall"][index]

    if wind is None or rain is None or snow is None:
        return unavailable_weather(forecast_time)

    return {
        "forecast_time": forecast_time,
        "available": True,
        "wind_mph": wind,
        "rain_inches_per_hour": round(rain / 25.4, 4),
        "snow_inches_per_hour": round(snow / 2.54, 4),
    }


def get_weather(latitude, longitude, arrival_time):
    """
    Get checkpoint weather and up to 48 additional hourly readings.

    If the requested time is outside the provider's forecast range,
    return unavailable readings instead of failing route calculation.
    """

    if arrival_time.tzinfo is None:
        raise ValueError("arrival_time must include a timezone.")

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": (
            "wind_speed_10m,"
            "precipitation,"
            "snowfall"
        ),
        "wind_speed_unit": "mph",
        "timezone": "UTC",
        "forecast_days": 16,
    }

    response = requests.get(
        OPEN_METEO_URL,
        params=params,
        timeout=(10, 60),
    )
    response.raise_for_status()

    data = response.json()
    hourly = data.get("hourly", {})
    forecast_times = hourly.get("time", [])

    arrival_utc = arrival_time.astimezone(timezone.utc)

    target_hour = arrival_utc.replace(
        minute=0,
        second=0,
        microsecond=0,
    ).strftime("%Y-%m-%dT%H:00")

    # If the requested hour is outside the returned forecast,
    # provide 49 unavailable readings.
    if target_hour not in forecast_times:
        forecast = []

        for hour_offset in range(49):
            forecast.append({
                **unavailable_weather(),
                "hour_offset": hour_offset,
            })

        current_weather = unavailable_weather(target_hour)
        current_weather["weather_forecast"] = forecast

        return current_weather

    start_index = forecast_times.index(target_hour)

    current_weather = convert_weather_reading(
        hourly,
        start_index,
        target_hour,
    )

    forecast = []

    # Collect hour 0 through hour 48.
    for hour_offset in range(49):
        index = start_index + hour_offset

        if index >= len(forecast_times):
            reading = unavailable_weather()
        else:
            forecast_time = forecast_times[index]

            reading = convert_weather_reading(
                hourly,
                index,
                forecast_time,
            )

        reading["hour_offset"] = hour_offset
        forecast.append(reading)

    current_weather["weather_forecast"] = forecast

    return current_weather


def haversine_miles(point1, point2):
    """Calculate distance between two [longitude, latitude] points."""

    lon1, lat1 = point1
    lon2, lat2 = point2

    radius = 3958.8

    lat1 = math.radians(lat1)
    lat2 = math.radians(lat2)

    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)

    a = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2)
        * math.sin(delta_lon / 2) ** 2
    )

    return 2 * radius * math.asin(math.sqrt(a))


def get_route_checkpoints(
    route,
    departure_time,
    load_weight,
    interval_miles=25,
):
    """Sample weather and hourly forecasts along a route."""

    if interval_miles not in (10, 25, 50):
        raise ValueError("Interval must be 10, 25, or 50 miles.")

    if departure_time.tzinfo is None:
        raise ValueError("Departure time must include a timezone.")

    coordinates = route["geometry"]["coordinates"]

    if len(coordinates) < 2:
        raise ValueError("Route geometry is insufficient.")

    segment_lengths = [
        haversine_miles(coordinates[i], coordinates[i + 1])
        for i in range(len(coordinates) - 1)
    ]

    geometry_distance = sum(segment_lengths)
    route_distance = route["distance_miles"]

    if geometry_distance <= 0 or route_distance <= 0:
        raise ValueError("Invalid route distance.")

    total_duration = route["duration_minutes"]

    targets = list(
        range(0, int(route_distance), interval_miles)
    )

    if not targets or targets[0] != 0:
        targets.insert(0, 0)

    if targets[-1] != route_distance:
        targets.append(route_distance)

    checkpoints = []

    for target in targets:
        geometry_target = (
            target / route_distance * geometry_distance
        )

        travelled = 0

        for i, segment_length in enumerate(segment_lengths):
            if travelled + segment_length >= geometry_target:
                fraction = (
                    (geometry_target - travelled) / segment_length
                    if segment_length > 0 else 0
                )

                start = coordinates[i]
                end = coordinates[i + 1]

                longitude = (
                    start[0] + fraction * (end[0] - start[0])
                )
                latitude = (
                    start[1] + fraction * (end[1] - start[1])
                )

                break

            travelled += segment_length
        else:
            longitude, latitude = coordinates[-1]

        estimated_arrival = departure_time + timedelta(
            minutes=total_duration * target / route_distance
        )

        weather = get_weather(
            latitude,
            longitude,
            estimated_arrival,
        )

        if weather["available"]:
            risk = get_weather_risk(weather, load_weight)
        else:
            risk = unavailable_risk()

        weather_forecast = []

        for reading in weather["weather_forecast"]:
            forecast_reading = dict(reading)

            if forecast_reading["available"]:
                forecast_reading["risk"] = get_weather_risk(
                    forecast_reading,
                    load_weight,
                )
            else:
                forecast_reading["risk"] = unavailable_risk()

            weather_forecast.append(forecast_reading)

        checkpoints.append({
            "distance_miles": round(target, 2),
            "latitude": latitude,
            "longitude": longitude,
            "estimated_arrival": estimated_arrival.isoformat(),
            "weather": weather,
            "risk": risk,
            "weather_forecast": weather_forecast,
        })

    return checkpoints


def get_weather_risk(weather, load_weight):
    """
    Calculate combined weather risk using assignment thresholds.
    Load weight is in pounds.
    """

    wind = weather["wind_mph"]
    rain = weather["rain_inches_per_hour"]
    snow = weather["snow_inches_per_hour"]

    levels = {
        "Low": 0,
        "Moderate": 1,
        "High": 2,
        "Severe": 3,
        "No Travel": 4,
    }

    if wind >= 55:
        wind_risk = "No Travel"
    elif wind >= 45:
        wind_risk = "Severe"
    elif wind >= 35:
        wind_risk = "High"
    elif wind >= 25:
        wind_risk = "Moderate"
    else:
        wind_risk = "Low"

    if rain > 1.0:
        rain_risk = "No Travel"
    elif rain >= 0.50:
        rain_risk = "Severe"
    elif rain >= 0.25:
        rain_risk = "High"
    elif rain >= 0.10:
        rain_risk = "Moderate"
    else:
        rain_risk = "Low"

    if snow > 3.0:
        snow_risk = "No Travel"
    elif snow >= 2.0:
        snow_risk = "Severe"
    elif snow >= 1.0:
        snow_risk = "High"
    elif snow >= 0.5:
        snow_risk = "Moderate"
    else:
        snow_risk = "Low"

    if 45 <= wind < 55 and load_weight > 30000:
        wind_risk = "No Travel"
    elif 35 <= wind < 45 and load_weight > 40000:
        wind_risk = "Severe"

    risks = {
        "wind": wind_risk,
        "rain": rain_risk,
        "snow": snow_risk,
    }

    overall_risk = max(
        risks.values(),
        key=lambda risk: levels[risk],
    )

    return {
        "wind_risk": wind_risk,
        "rain_risk": rain_risk,
        "snow_risk": snow_risk,
        "overall_risk": overall_risk,
    }


def summarize_route_risk(route, checkpoints):
    """Summarize route risk without treating missing weather as safe."""

    risk_scores = {
        "Low": 0,
        "Moderate": 1,
        "High": 2,
        "Severe": 3,
        "No Travel": 4,
    }

    summary = {
        "no_travel_miles": 0,
        "severe_miles": 0,
        "high_miles": 0,
        "unavailable_miles": 0,
        "average_risk": None,
    }

    total_risk_score = 0
    total_available_miles = 0

    for index in range(len(checkpoints) - 1):
        checkpoint = checkpoints[index]
        next_checkpoint = checkpoints[index + 1]

        segment_miles = (
            next_checkpoint["distance_miles"]
            - checkpoint["distance_miles"]
        )

        risk_level = checkpoint["risk"]["overall_risk"]

        if risk_level not in risk_scores:
            summary["unavailable_miles"] += segment_miles
            continue

        risk_score = risk_scores[risk_level]

        total_risk_score += risk_score * segment_miles
        total_available_miles += segment_miles

        if risk_level == "No Travel":
            summary["no_travel_miles"] += segment_miles
        elif risk_level == "Severe":
            summary["severe_miles"] += segment_miles
        elif risk_level == "High":
            summary["high_miles"] += segment_miles

    if total_available_miles > 0:
        summary["average_risk"] = round(
            total_risk_score / total_available_miles,
            2,
        )

    for key in (
        "no_travel_miles",
        "severe_miles",
        "high_miles",
        "unavailable_miles",
    ):
        summary[key] = round(summary[key], 2)

    summary["distance_miles"] = route["distance_miles"]
    summary["duration_minutes"] = route["duration_minutes"]

    return summary


def recommend_best_route(route_summaries):
    """Recommend using known risk first, then travel time."""

    if not route_summaries:
        return None

    ranked_routes = sorted(
        route_summaries,
        key=lambda route: (
            route["no_travel_miles"],
            route["severe_miles"],
            route["high_miles"],
            (
                route["average_risk"]
                if route["average_risk"] is not None
                else 5
            ),
            route.get("unavailable_miles", 0),
            route["duration_minutes"],
        ),
    )

    return ranked_routes[0]
