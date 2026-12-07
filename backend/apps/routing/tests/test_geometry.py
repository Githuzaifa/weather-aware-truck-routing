from unittest import TestCase

from apps.routing.geometry import cumulative_miles, haversine_miles, point_at_mile, remove_spurs, simplify, slice_between

LINE = [(0.0, 0.0), (0.0, 1.0), (0.0, 2.0)]


class GeometryTests(TestCase):
    def test_haversine_one_degree_at_equator(self):
        self.assertAlmostEqual(haversine_miles((0, 0), (0, 1)), 69.09, places=1)

    def test_cumulative_is_scaled_to_total(self):
        cumulative = cumulative_miles(LINE, 200)
        self.assertEqual(cumulative[0], 0)
        self.assertAlmostEqual(cumulative[-1], 200)

    def test_point_at_mile_interpolates(self):
        cumulative = cumulative_miles(LINE, 200)
        lat, lng = point_at_mile(LINE, cumulative, 150)
        self.assertAlmostEqual(lat, 0)
        self.assertAlmostEqual(lng, 1.5)

    def test_point_at_mile_clamps(self):
        cumulative = cumulative_miles(LINE, 200)
        self.assertEqual(point_at_mile(LINE, cumulative, 999), (0.0, 2.0))
        self.assertEqual(point_at_mile(LINE, cumulative, -5), (0.0, 0.0))

    def test_slice_between_keeps_inner_vertices(self):
        cumulative = cumulative_miles(LINE, 200)
        path = slice_between(LINE, cumulative, 50, 150)
        self.assertEqual(path[0], (0.0, 0.5))
        self.assertIn((0.0, 1.0), path)
        self.assertEqual(path[-1], (0.0, 1.5))

    def test_simplify_drops_collinear_points_and_keeps_ends(self):
        points = [(0, 0), (0, 0.5), (0, 1), (0, 1.5), (0, 2)]
        self.assertEqual(simplify(points), [(0, 0), (0, 2)])

    def test_simplify_keeps_corners(self):
        points = [(0, 0), (0, 1), (1, 1)]
        self.assertEqual(simplify(points), points)

    def test_remove_spurs_cuts_an_out_and_back(self):
        road = [(0, 0), (0, 0.1), (0, 0.2)]
        spur = [(0.1, 0.2), (0.2, 0.2), (0.1, 0.2), (0, 0.2)]
        self.assertEqual(remove_spurs(road + spur + [(0, 0.3)]), road + [(0, 0.3)])

    def test_remove_spurs_leaves_a_clean_path_alone(self):
        road = [(0, 0), (0, 0.1), (0.1, 0.2), (0.1, 0.3)]
        self.assertEqual(remove_spurs(road), road)
