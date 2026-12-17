
from routing.services import get_weather_risk

test_cases = [
    {
        "name": "Normal weather",
        "weather": {
            "wind_mph": 15,
            "rain_inches_per_hour": 0,
            "snow_inches_per_hour": 0,
        },
        "load": 20000,
        "expected": "Low",
    },
    {
        "name": "Moderate wind",
        "weather": {
            "wind_mph": 30,
            "rain_inches_per_hour": 0,
            "snow_inches_per_hour": 0,
        },
        "load": 20000,
        "expected": "Moderate",
    },
    {
        "name": "Heavy load and high wind",
        "weather": {
            "wind_mph": 40,
            "rain_inches_per_hour": 0,
            "snow_inches_per_hour": 0,
        },
        "load": 45000,
        "expected": "Severe",
    },
    {
        "name": "Extreme wind",
        "weather": {
            "wind_mph": 56,
            "rain_inches_per_hour": 0,
            "snow_inches_per_hour": 0,
        },
        "load": 20000,
        "expected": "No Travel",
    },
]

for case in test_cases:
    result = get_weather_risk(
        case["weather"],
        case["load"]
    )

    passed = result["overall_risk"] == case["expected"]

    print(
        case["name"],
        "=>",
        result["overall_risk"],
        "|",
        "PASS" if passed else "FAIL"
    )
