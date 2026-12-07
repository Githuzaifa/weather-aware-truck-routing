from unittest import TestCase

from apps.weather.heatmap import MAX_CELLS, fit_corridor
from apps.weather.service import fit_step

LONG_ROUTE = [(25 + i * 0.1, -122 + i * 0.2) for i in range(220)]


class RequestSizeTests(TestCase):
    def test_short_trips_keep_the_fine_grid(self):
        self.assertEqual(fit_step([(32.0, -97.0), (32.5, -96.0)], 0.1, 220), 0.1)

    def test_long_trips_use_a_coarser_grid(self):
        self.assertGreater(fit_step(LONG_ROUTE, 0.1, 100), 0.1)

    def test_heatmap_corridor_is_capped(self):
        cells, step = fit_corridor(LONG_ROUTE)
        self.assertLessEqual(len(cells), MAX_CELLS)
        self.assertGreater(step, 0.5)
