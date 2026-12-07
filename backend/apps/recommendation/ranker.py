from dataclasses import dataclass

from .scoring import RouteScore


@dataclass(frozen=True)
class Candidate:
    id: str
    score: RouteScore
    duration_minutes: float


def ranking_key(candidate):
    miles = candidate.score.miles
    return (
        round(miles['severe'] + miles['no_travel'], 1),
        round(miles['high'], 1),
        round(candidate.score.average_risk, 3),
        candidate.duration_minutes,
    )


def rank_routes(candidates):
    return sorted(candidates, key=ranking_key)
