
import os
import sys
import json
import django

from pathlib import Path
from datetime import datetime, timezone

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.test import Client


def test_route_api():
    client = Client()

    payload = {
        "origin": "Chennai",
        "destination": "Bengaluru",
        "departure_time": datetime.now(timezone.utc).isoformat(),
        "load_weight": 35000,
        "interval_miles": 50,
    }

    print("\n========== API TEST RESULT ==========")

    response = client.post(
        "/api/calculate/",
        data=json.dumps(payload),
        content_type="application/json",
    )

    print("Status Code:", response.status_code)

    try:
        result = response.json()
    except ValueError:
        print("Response:", response.content.decode())
        return

    print("Message:", result.get("message", "No message"))

    if response.status_code != 200:
        print(result)
        return

    routes = result.get("routes", [])
    print("Routes Returned:", len(routes))

    for index, route_data in enumerate(routes, start=1):
        print(f"\n========== ROUTE {index} ==========")

        checkpoints = route_data.get("checkpoints", [])
        summary = route_data.get("risk_summary", {})

        print("Checkpoints:", len(checkpoints))
        print("No Travel miles:", summary.get("no_travel_miles"))
        print("Severe miles:", summary.get("severe_miles"))
        print("High-risk miles:", summary.get("high_miles"))
        print("Unavailable miles:", summary.get("unavailable_miles"))
        print("Average risk:", summary.get("average_risk"))

        if checkpoints:
            forecast = checkpoints[0].get("weather_forecast", [])
            if forecast:
                print("First checkpoint weather:", forecast[0])

    print("\n========== TEST COMPLETED ==========")


if __name__ == "__main__":
    test_route_api()
