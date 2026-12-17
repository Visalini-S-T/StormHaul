

from datetime import datetime, timezone
from routing.services import (
    get_routes,
    get_route_checkpoints,
    summarize_route_risk,
    recommend_best_route,
)

route_summaries = []

try:
    result = get_routes("Chennai, India", "Bengaluru, India")

    print("Routes retrieved:", result["route_count"])

    for route in result["routes"]:
        print("\nTesting Route", route["route_id"])

        checkpoints = get_route_checkpoints(
            route=route,
            departure_time=datetime.now(timezone.utc),
            load_weight=35000,
            interval_miles=50
        )

        summary = summarize_route_risk(route, checkpoints)

        print("\nRoute Risk Summary:")
        print(f"No Travel miles: {summary['no_travel_miles']}")
        print(f"Severe miles: {summary['severe_miles']}")
        print(f"High-risk miles: {summary['high_miles']}")
        print(f"Average risk: {summary['average_risk']}")
        print(f"Distance: {summary['distance_miles']} miles")
        print(f"Duration: {summary['duration_minutes']} minutes")
        
        summary["route_id"] = route["route_id"]
        route_summaries.append(summary)

        print("Checkpoints:", len(checkpoints))

        for checkpoint in checkpoints:
            weather = checkpoint["weather"]

            print(
                f"\nDistance: {checkpoint['distance_miles']} miles"
                f"\nArrival: {checkpoint['estimated_arrival']}"
                f"\nWind: {weather['wind_mph']} mph"
                f"\nRain: {weather['rain_inches_per_hour']} in/hr"
                f"\nSnow: {weather['snow_inches_per_hour']} in/hr"
            )

            print(f"Risk: {checkpoint['risk']['overall_risk']}")

except Exception as error:
    print("Checkpoint test failed:", repr(error))
if route_summaries:
    best_route = recommend_best_route(route_summaries)

    print("\n========== BEST ROUTE RECOMMENDATION ==========")
    print(f"Recommended Route: {best_route['route_id']}")
    print(f"Distance: {best_route['distance_miles']} miles")
    print(f"Duration: {best_route['duration_minutes']} minutes")
    print(f"Average Risk: {best_route['average_risk']}")
    print(f"No Travel Miles: {best_route['no_travel_miles']}")
    print(f"Severe Miles: {best_route['severe_miles']}")
    print(f"High-risk Miles: {best_route['high_miles']}")