from dataclasses import dataclass
from datetime import datetime, timedelta

from apps.routing.geometry import point_at_mile


@dataclass(frozen=True)
class Checkpoint:
    mile: float
    lat: float
    lng: float
    eta: datetime


def mile_marks(total_miles, spacing_miles):
    marks = []
    mile = 0.0
    while mile < total_miles:
        marks.append(mile)
        mile += spacing_miles
    marks.append(total_miles)
    return marks


def sample_checkpoints(points, cumulative, total_miles, duration_seconds, departure, spacing_miles):
    checkpoints = []
    for mile in mile_marks(total_miles, spacing_miles):
        lat, lng = point_at_mile(points, cumulative, mile)
        travelled = duration_seconds * (mile / total_miles)
        checkpoints.append(Checkpoint(mile=mile, lat=lat, lng=lng, eta=departure + timedelta(seconds=travelled)))
    return checkpoints
