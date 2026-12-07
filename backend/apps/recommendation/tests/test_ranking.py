from unittest import TestCase

from apps.recommendation.ranker import Candidate, rank_routes
from apps.recommendation.scoring import RouteScore, score_route
from apps.risk.thresholds import RiskLevel


def candidate(route_id, severe=0, no_travel=0, high=0, average=0.0, minutes=600):
    miles = {'low': 0, 'moderate': 0, 'high': high, 'severe': severe, 'no_travel': no_travel}
    return Candidate(route_id, RouteScore(miles, average, RiskLevel.LOW), minutes)


class ScoreTests(TestCase):
    def test_miles_and_average(self):
        levels = [RiskLevel.LOW, RiskLevel.HIGH, RiskLevel.LOW]
        score = score_route(levels, [0, 25, 50])
        self.assertEqual(score.miles['low'], 25)
        self.assertEqual(score.miles['high'], 25)
        self.assertEqual(score.average_risk, 1.0)
        self.assertEqual(score.worst_risk, RiskLevel.HIGH)

    def test_last_checkpoint_adds_no_miles(self):
        score = score_route([RiskLevel.LOW, RiskLevel.SEVERE], [0, 40])
        self.assertEqual(score.miles['severe'], 0)
        self.assertEqual(score.worst_risk, RiskLevel.SEVERE)


class RankingTests(TestCase):
    def test_fewest_severe_miles_beats_everything(self):
        ranked = rank_routes([candidate('a', severe=10, minutes=300), candidate('b', severe=5, high=200, minutes=900)])
        self.assertEqual(ranked[0].id, 'b')

    def test_no_travel_counts_with_severe(self):
        ranked = rank_routes([candidate('a', no_travel=30), candidate('b', severe=20)])
        self.assertEqual(ranked[0].id, 'b')

    def test_high_miles_break_a_severe_tie(self):
        ranked = rank_routes([candidate('a', high=50), candidate('b', high=20)])
        self.assertEqual(ranked[0].id, 'b')

    def test_average_risk_breaks_next_tie(self):
        ranked = rank_routes([candidate('a', average=1.2), candidate('b', average=0.8)])
        self.assertEqual(ranked[0].id, 'b')

    def test_travel_time_is_last(self):
        ranked = rank_routes([candidate('a', minutes=700), candidate('b', minutes=650)])
        self.assertEqual(ranked[0].id, 'b')
