from datetime import datetime, timedelta, timezone
from unittest import TestCase

from apps.checkpoints.sampler import mile_marks, sample_checkpoints
from apps.routing.geometry import cumulative_miles

DEPARTURE = datetime(2026, 12, 10, 8, 0, tzinfo=timezone.utc)


class MileMarkTests(TestCase):
    def test_marks_include_start_and_destination(self):
        self.assertEqual(mile_marks(60, 25), [0.0, 25.0, 50.0, 60])

    def test_exact_multiple_does_not_duplicate_the_end(self):
        self.assertEqual(mile_marks(50, 25), [0.0, 25.0, 50])


class SamplerTests(TestCase):
    def setUp(self):
        self.points = [(0.0, 0.0), (0.0, 1.0), (0.0, 2.0)]
        self.cumulative = cumulative_miles(self.points, 100)

    def test_eta_grows_linearly_with_distance(self):
        checkpoints = sample_checkpoints(self.points, self.cumulative, 100, 7200, DEPARTURE, 50)
        self.assertEqual([cp.mile for cp in checkpoints], [0.0, 50.0, 100])
        self.assertEqual(checkpoints[0].eta, DEPARTURE)
        self.assertEqual(checkpoints[1].eta, DEPARTURE + timedelta(hours=1))
        self.assertEqual(checkpoints[2].eta, DEPARTURE + timedelta(hours=2))

    def test_positions_follow_the_route(self):
        checkpoints = sample_checkpoints(self.points, self.cumulative, 100, 7200, DEPARTURE, 50)
        self.assertAlmostEqual(checkpoints[1].lng, 1.0)
