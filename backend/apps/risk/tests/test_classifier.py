from unittest import TestCase

from apps.risk.classifier import classify, level_for
from apps.risk.thresholds import RAIN, SNOW, WIND, RiskLevel


class LevelForTests(TestCase):
    def test_wind_bands(self):
        cases = [(10, RiskLevel.LOW), (24.9, RiskLevel.LOW), (25, RiskLevel.MODERATE), (34.9, RiskLevel.MODERATE),
                 (35, RiskLevel.HIGH), (44.9, RiskLevel.HIGH), (45, RiskLevel.SEVERE), (54.9, RiskLevel.SEVERE),
                 (55, RiskLevel.NO_TRAVEL), (80, RiskLevel.NO_TRAVEL)]
        for value, expected in cases:
            with self.subTest(value=value):
                self.assertEqual(level_for(value, WIND), expected)

    def test_rain_bands(self):
        cases = [(0.09, RiskLevel.LOW), (0.10, RiskLevel.MODERATE), (0.25, RiskLevel.HIGH),
                 (0.50, RiskLevel.SEVERE), (1.00, RiskLevel.SEVERE), (1.01, RiskLevel.NO_TRAVEL)]
        for value, expected in cases:
            with self.subTest(value=value):
                self.assertEqual(level_for(value, RAIN), expected)

    def test_snow_bands(self):
        cases = [(0.4, RiskLevel.LOW), (0.5, RiskLevel.MODERATE), (1.0, RiskLevel.HIGH),
                 (2.0, RiskLevel.SEVERE), (3.0, RiskLevel.SEVERE), (3.1, RiskLevel.NO_TRAVEL)]
        for value, expected in cases:
            with self.subTest(value=value):
                self.assertEqual(level_for(value, SNOW), expected)


class ClassifyTests(TestCase):
    def test_worst_condition_wins(self):
        self.assertEqual(classify(10, 0.3, 0, 20000), RiskLevel.HIGH)
        self.assertEqual(classify(30, 0.05, 2.5, 20000), RiskLevel.SEVERE)

    def test_no_travel_wind_for_any_load(self):
        self.assertEqual(classify(55, 0, 0, 1000), RiskLevel.NO_TRAVEL)

    def test_heavy_load_in_severe_wind_cannot_travel(self):
        self.assertEqual(classify(50, 0, 0, 30000), RiskLevel.SEVERE)
        self.assertEqual(classify(50, 0, 0, 30001), RiskLevel.NO_TRAVEL)

    def test_heavy_load_in_high_wind_becomes_severe(self):
        self.assertEqual(classify(40, 0, 0, 40000), RiskLevel.HIGH)
        self.assertEqual(classify(40, 0, 0, 40001), RiskLevel.SEVERE)

    def test_load_rules_never_lower_a_level(self):
        self.assertEqual(classify(40, 0.9, 0, 45000), RiskLevel.SEVERE)
        self.assertEqual(classify(40, 1.5, 0, 45000), RiskLevel.NO_TRAVEL)
