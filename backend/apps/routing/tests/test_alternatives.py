from unittest import TestCase

from apps.routing.alternatives import find_routes
from apps.routing.providers.base import Route, RoutingProvider


def straight(lat, miles=100):
    return Route(points=[(lat, -100 + i * 0.1) for i in range(60)], distance_miles=miles, duration_seconds=miles * 60)


class FakeProvider(RoutingProvider):
    def __init__(self, direct, detours):
        self.direct = direct
        self.detours = list(detours)
        self.calls = 0

    def routes(self, waypoints, alternatives=0):
        self.calls += 1
        if len(waypoints) == 2:
            return self.direct
        return [self.detours.pop(0)] if self.detours else []


class FindRoutesTests(TestCase):
    def test_returns_provider_alternatives_when_there_are_enough(self):
        provider = FakeProvider([straight(30), straight(33), straight(36)], [])
        self.assertEqual(len(find_routes(provider, (30, -100), (30, -94))), 3)
        self.assertEqual(provider.calls, 1)

    def test_fills_missing_routes_with_detours(self):
        provider = FakeProvider([straight(30), straight(33)], [straight(36)])
        self.assertEqual(len(find_routes(provider, (30, -100), (30, -94))), 3)

    def test_duplicate_detours_are_dropped(self):
        provider = FakeProvider([straight(30)], [straight(30), straight(30), straight(30), straight(30)])
        self.assertEqual(len(find_routes(provider, (30, -100), (30, -94))), 1)

    def test_absurdly_long_detours_are_dropped(self):
        provider = FakeProvider([straight(30)], [straight(36, miles=500), straight(39, miles=500)])
        self.assertEqual(len(find_routes(provider, (30, -100), (30, -94))), 1)
