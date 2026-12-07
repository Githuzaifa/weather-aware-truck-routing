from datetime import timezone

from apps.risk.classifier import classify
from apps.risk.thresholds import RiskLevel
from apps.weather.errors import WeatherError
from apps.weather.heatmap import build_heatmap

INTENSITY = {
    RiskLevel.LOW: 0.0,
    RiskLevel.MODERATE: 0.4,
    RiskLevel.HIGH: 0.6,
    RiskLevel.SEVERE: 0.8,
    RiskLevel.NO_TRAVEL: 1.0,
}


def build_trip_heatmap(anchors, departure, weight_lbs):
    base_time = departure.astimezone(timezone.utc).replace(minute=0, second=0, microsecond=0)

    def intensity_of(sample):
        level = classify(sample.wind_mph, sample.rain_in_hr, sample.snow_in_hr, weight_lbs)
        return INTENSITY[level]

    try:
        return build_heatmap(anchors, base_time, intensity_of)
    except WeatherError:
        return None
