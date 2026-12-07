from datetime import timedelta
from unittest.mock import patch

from django.core.cache import cache
from django.test import SimpleTestCase
from django.utils import timezone

from apps.routing.errors import PlaceNotFoundError, RoutingError


def payload(**overrides):
    body = {
        'origin': 'Dallas, TX',
        'destination': 'Atlanta, GA',
        'departure': (timezone.now() + timedelta(hours=2)).isoformat(),
        'weight_lbs': 40000,
        'spacing_miles': 25,
    }
    body.update(overrides)
    return body


class AnalyzeApiTests(SimpleTestCase):
    def setUp(self):
        cache.clear()
        self.url = '/api/trips/analyze/'

    def test_rejects_same_origin_and_destination(self):
        response = self.client.post(self.url, payload(destination='dallas, tx'), content_type='application/json')
        self.assertEqual(response.status_code, 400)
        self.assertIn('different', response.json()['detail'])

    def test_rejects_bad_weight(self):
        response = self.client.post(self.url, payload(weight_lbs=0), content_type='application/json')
        self.assertEqual(response.status_code, 400)

    def test_rejects_past_departure(self):
        past = (timezone.now() - timedelta(days=2)).isoformat()
        response = self.client.post(self.url, payload(departure=past), content_type='application/json')
        self.assertEqual(response.status_code, 400)

    def test_unknown_place_is_a_400(self):
        with patch('apps.trips.views.analyze_trip', side_effect=PlaceNotFoundError('nope')):
            response = self.client.post(self.url, payload(), content_type='application/json')
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()['detail'], 'nope')

    def test_upstream_failure_is_a_502(self):
        with patch('apps.trips.views.analyze_trip', side_effect=RoutingError('down')):
            response = self.client.post(self.url, payload(), content_type='application/json')
        self.assertEqual(response.status_code, 502)

    def test_unknown_trip_heatmap_is_a_404(self):
        response = self.client.get('/api/trips/doesnotexist/heatmap/')
        self.assertEqual(response.status_code, 404)
