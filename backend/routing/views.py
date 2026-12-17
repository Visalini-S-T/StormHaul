
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from datetime import datetime
from django.utils import timezone

from .services import (
    get_routes,
    get_route_checkpoints,
    summarize_route_risk,
    recommend_best_route,
)


@api_view(['GET'])
def home(request):
    return Response({
        "message": "Welcome to StormHaul Routing API",
        "status": "success"
    })


@api_view(['POST'])
def calculate_routes(request):
    origin = request.data.get("origin")
    destination = request.data.get("destination")
    departure_time = request.data.get("departure_time")
    load_weight = request.data.get("load_weight")
    interval_miles = request.data.get("interval_miles", 25)

    if not origin or not destination:
        return Response(
            {"error": "Origin and destination are required."},
            status=status.HTTP_400_BAD_REQUEST
        )

    if not departure_time or load_weight is None:
        return Response(
            {"error": "Departure time and load weight are required."},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        load_weight = float(load_weight)

        if load_weight <= 0:
            raise ValueError

        interval_miles = int(interval_miles)

        if interval_miles not in [10, 25, 50]:
            raise ValueError

        departure_time = datetime.fromisoformat(
            departure_time.replace("Z", "+00:00")
        )

        if timezone.is_naive(departure_time):
            raise ValueError

    except (ValueError, TypeError, AttributeError):
        return Response(
            {
                "error": "Invalid departure time, load weight, or checkpoint interval."
            },
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        result = get_routes(origin, destination)

        route_results = []
        route_summaries = []

        for route in result["routes"]:
            checkpoints = get_route_checkpoints(
                route=route,
                departure_time=departure_time,
                load_weight=load_weight,
                interval_miles=interval_miles
            )

            summary = summarize_route_risk(route, checkpoints)
            summary["route_id"] = route["route_id"]

            route_summaries.append(summary)

            route_results.append({
                "route": route,
                "checkpoints": checkpoints,
                "risk_summary": summary,
            })

        best_route = recommend_best_route(route_summaries)

        return Response({
            "message": "Routes calculated successfully.",
            "origin": result["origin"],
            "destination": result["destination"],
            "route_count": result["route_count"],
            "routes": route_results,
            "recommended_route": best_route,
        })

    except Exception as error:
        return Response(
            {"error": str(error)},
            status=status.HTTP_502_BAD_GATEWAY
        )
