from dataclasses import dataclass

from .thresholds import RiskLevel


@dataclass(frozen=True)
class LoadRule:
    wind_from: float
    wind_below: float
    weight_over: float
    level: RiskLevel


LOAD_RULES = (
    LoadRule(wind_from=55, wind_below=float('inf'), weight_over=0, level=RiskLevel.NO_TRAVEL),
    LoadRule(wind_from=45, wind_below=55, weight_over=30000, level=RiskLevel.NO_TRAVEL),
    LoadRule(wind_from=35, wind_below=45, weight_over=40000, level=RiskLevel.SEVERE),
)


def apply_load_rules(level, wind_mph, weight_lbs):
    for rule in LOAD_RULES:
        if rule.wind_from <= wind_mph < rule.wind_below and weight_lbs > rule.weight_over:
            level = max(level, rule.level)
    return level
