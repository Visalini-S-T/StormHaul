
from routing.services import get_routes

try:
    result = get_routes("Chennai, India", "Bengaluru, India")

    print("Mapbox connection successful!")
    print("Routes returned:", result["route_count"])

    for route in result["routes"]:
        print(
            f"Route {route['route_id']}: "
            f"{route['distance_miles']} miles, "
            f"{route['duration_minutes']} minutes"
        )

except Exception as error:
    print("Mapbox test failed:", error)
