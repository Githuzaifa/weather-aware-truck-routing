from datetime import datetime, timezone

from django.core.cache import cache

from apps.risk.classifier import classify
from apps.risk.thresholds import RiskLevel
from apps.weather.heatmap import build_heatmap

from ..errors import TripExpiredError
from .analyze_trip import trip_cache_key

HEATMAP_CACHE_SECONDS = 20 * 60

INTENSITY = {
    RiskLevel.LOW: 0.0,
    RiskLevel.MODERATE: 0.4,
    RiskLevel.HIGH: 0.6,
    RiskLevel.SEVERE: 0.8,
    RiskLevel.NO_TRAVEL: 1.0,
}


def get_trip_heatmap(trip_id):
    trip = cache.get(trip_cache_key(trip_id))
    if trip is None:
        raise TripExpiredError('This trip has expired. Please run the search again.')

    base_time = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    key = f'heatmap:{trip_id}:{base_time.isoformat()}'
    cached = cache.get(key)
    if cached:
        return cached

    def intensity_of(sample):
        level = classify(sample.wind_mph, sample.rain_in_hr, sample.snow_in_hr, trip['weight_lbs'])
        return INTENSITY[level]

    heatmap = build_heatmap(trip['anchors'], base_time, intensity_of)
    cache.set(key, heatmap, HEATMAP_CACHE_SECONDS)
    return heatmap
