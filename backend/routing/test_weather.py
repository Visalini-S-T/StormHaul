
from datetime import datetime, timezone
from routing.services import get_weather

try:
    weather = get_weather(
        latitude=13.0827,
        longitude=80.2707,
        arrival_time=datetime.now(timezone.utc)
    )

    print("Weather API connection successful!")
    print("Chennai checkpoint weather:")
    print("Forecast time:", weather["forecast_time"])
    print("Wind:", weather["wind_mph"], "mph")
    print("Rain:", weather["rain_inches_per_hour"], "in/hr")
    print("Snow:", weather["snow_inches_per_hour"], "in/hr")

except Exception as error:
    print("Weather API test failed:", repr(error))
