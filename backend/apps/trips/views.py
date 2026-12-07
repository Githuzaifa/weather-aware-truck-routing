from rest_framework.response import Response
from rest_framework.views import APIView

from apps.routing.errors import PlaceNotFoundError, RoutingError
from apps.weather.errors import WeatherError

from .errors import TripExpiredError
from .serializers import AnalyzeTripSerializer
from .services.analyze_trip import analyze_trip
from .services.get_heatmap import get_trip_heatmap

UPSTREAM_ERRORS = (RoutingError, WeatherError)


class AnalyzeTripView(APIView):
    def post(self, request):
        serializer = AnalyzeTripSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            result = analyze_trip(**serializer.validated_data)
        except PlaceNotFoundError as exc:
            return Response({'detail': str(exc)}, status=400)
        except UPSTREAM_ERRORS as exc:
            return Response({'detail': str(exc)}, status=502)
        return Response(result)


class HeatmapView(APIView):
    def get(self, request, trip_id):
        try:
            heatmap = get_trip_heatmap(trip_id)
        except TripExpiredError as exc:
            return Response({'detail': str(exc)}, status=404)
        except WeatherError as exc:
            return Response({'detail': str(exc)}, status=502)
        return Response(heatmap)
