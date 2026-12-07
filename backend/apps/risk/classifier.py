from .load_rules import apply_load_rules
from .thresholds import RAIN, SNOW, WIND, RiskLevel


def level_for(value, scale):
    over_top = value > scale.no_travel if scale.no_travel_exclusive else value >= scale.no_travel
    if over_top:
        return RiskLevel.NO_TRAVEL
    if value >= scale.severe:
        return RiskLevel.SEVERE
    if value >= scale.high:
        return RiskLevel.HIGH
    if value >= scale.moderate:
        return RiskLevel.MODERATE
    return RiskLevel.LOW


def classify(wind_mph, rain_in_hr, snow_in_hr, weight_lbs):
    level = max(
        level_for(wind_mph, WIND),
        level_for(rain_in_hr, RAIN),
        level_for(snow_in_hr, SNOW),
    )
    return apply_load_rules(level, wind_mph, weight_lbs)
