from datetime import datetime, timedelta
from unittest.mock import patch

from django.test import SimpleTestCase
from django.utils import timezone

from apps.routing.geocoding import Place
from apps.routing.providers.base import Route
from apps.trips.services.analyze_trip import analyze_trip
from apps.weather.errors import WeatherError
from apps.weather.providers.base import WeatherSample


class WindyBook:
    def sample(self, lat, lng, when):
        return WeatherSample(wind_mph=40, rain_in_hr=0, snow_in_hr=0)


def run_trip():
    route = Route(points=[(32.0, -97.0), (32.0, -96.0)], distance_miles=60, duration_seconds=3600)
    with patch('apps.trips.services.analyze_trip.geocode', side_effect=lambda text: Place(text, 32.0, -97.0)), \
         patch('apps.trips.services.analyze_trip.find_routes', return_value=[route]), \
         patch('apps.trips.services.analyze_trip.load_forecasts', return_value=WindyBook()):
        return analyze_trip('A', 'B', timezone.now() + timedelta(hours=1), 45000, 25)


class PipelineTests(SimpleTestCase):
    def test_result_includes_routes_and_heatmap(self):
        with patch('apps.weather.heatmap.load_forecasts', return_value=WindyBook()):
            result = run_trip()
        self.assertEqual(result['recommended_route_id'], 'route-1')
        self.assertEqual(result['routes'][0]['summary']['worst_risk'], 'severe')
        self.assertEqual(len(result['heatmap']['frames']), 49)
        departure = datetime.fromisoformat(result['routes'][0]['departure'].replace('Z', '+00:00'))
        start = datetime.fromisoformat(result['heatmap']['start_time'].replace('Z', '+00:00'))
        self.assertEqual(start, departure.replace(minute=0, second=0))
        self.assertEqual(result['heatmap']['frames'][0]['points'][0][2], 0.8)

    def test_routes_survive_a_heatmap_failure(self):
        with patch('apps.weather.heatmap.load_forecasts', side_effect=WeatherError('down')):
            result = run_trip()
        self.assertIsNone(result['heatmap'])
        self.assertEqual(len(result['routes']), 1)
