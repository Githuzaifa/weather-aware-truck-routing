from dataclasses import dataclass

from apps.risk.thresholds import RiskLevel


@dataclass(frozen=True)
class RouteScore:
    miles: dict
    average_risk: float
    worst_risk: RiskLevel


def stretch_miles(marks):
    return [later - earlier for earlier, later in zip(marks, marks[1:])]


def score_route(levels, marks):
    miles = {level.key: 0.0 for level in RiskLevel}
    weighted = 0.0
    stretches = stretch_miles(marks)
    for level, length in zip(levels, stretches):
        miles[level.key] += length
        weighted += int(level) * length
    total = sum(stretches)
    return RouteScore(
        miles=miles,
        average_risk=weighted / total if total else 0.0,
        worst_risk=max(levels),
    )
