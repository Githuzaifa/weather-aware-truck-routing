import math

from .errors import RoutingError
from .geometry import path_miles, remove_spurs
from .providers.base import Route

DETOUR_OFFSETS = (0.18, -0.18, 0.32, -0.32, 0.1, -0.1, 0.45, -0.45)
MAX_LENGTH_RATIO = 1.6
DUPLICATE_SHARE = 0.8
CELL_DEGREES = 0.05


def _cells(points):
    return {(round(lat / CELL_DEGREES), round(lng / CELL_DEGREES)) for lat, lng in points}


def _is_new(route, known_cells):
    sample = route.points[::10]
    shared = sum((round(lat / CELL_DEGREES), round(lng / CELL_DEGREES)) in known_cells for lat, lng in sample)
    return shared / len(sample) < DUPLICATE_SHARE


def _detour_point(origin, destination, offset):
    mid_lat = (origin[0] + destination[0]) / 2
    mid_lng = (origin[1] + destination[1]) / 2
    squeeze = math.cos(math.radians(mid_lat))
    d_lat = destination[0] - origin[0]
    d_lng = (destination[1] - origin[1]) * squeeze
    return (mid_lat - offset * d_lng, mid_lng + offset * d_lat / squeeze)


def _without_spurs(route):
    points = remove_spurs(route.points)
    share = path_miles(points) / path_miles(route.points)
    return Route(points, route.distance_miles * share, route.duration_seconds * share)


def find_routes(provider, origin, destination, wanted=3):
    chosen = []
    known = set()

    def consider(route):
        if chosen and (not _is_new(route, known) or route.distance_miles > chosen[0].distance_miles * MAX_LENGTH_RATIO):
            return
        chosen.append(route)
        known.update(_cells(route.points))

    for route in provider.routes([origin, destination], alternatives=wanted):
        consider(route)

    for offset in DETOUR_OFFSETS:
        if len(chosen) >= wanted:
            break
        via = _detour_point(origin, destination, offset)
        try:
            candidates = provider.routes([origin, via, destination])
        except RoutingError:
            continue
        for route in candidates:
            consider(_without_spurs(route))

    return chosen[:wanted]
