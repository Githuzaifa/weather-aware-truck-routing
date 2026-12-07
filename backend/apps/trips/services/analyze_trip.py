import uuid
from dataclasses import dataclass

from django.core.cache import cache

from apps.checkpoints.sampler import mile_marks, sample_checkpoints
from apps.recommendation.ranker import Candidate, rank_routes
from apps.recommendation.scoring import score_route
from apps.risk.classifier import classify
from apps.routing.alternatives import find_routes
from apps.routing.geocoding import geocode
from apps.routing.geometry import cumulative_miles, point_at_mile, simplify, slice_between
from apps.routing.providers import get_routing_provider
from apps.weather.service import load_forecasts

TRIP_CACHE_SECONDS = 30 * 60
ANCHOR_SPACING_MILES = 25


def trip_cache_key(trip_id):
    return f'trip:{trip_id}'


@dataclass
class RoutePlan:
    id: str
    name: str
    route: object
    cumulative: list
    checkpoints: list


def _iso(moment):
    return moment.replace(microsecond=0).isoformat().replace('+00:00', 'Z')


def _plan_route(number, route, departure, spacing_miles):
    cumulative = cumulative_miles(route.points, route.distance_miles)
    checkpoints = sample_checkpoints(
        route.points, cumulative, route.distance_miles, route.duration_seconds, departure, spacing_miles,
    )
    name = 'Route 1 (fastest)' if number == 1 else f'Route {number}'
    return RoutePlan(f'route-{number}', name, route, cumulative, checkpoints)


def _assess(plan, book, weight_lbs):
    samples = [book.sample(cp.lat, cp.lng, cp.eta) for cp in plan.checkpoints]
    levels = [classify(s.wind_mph, s.rain_in_hr, s.snow_in_hr, weight_lbs) for s in samples]
    return samples, levels


def _round_path(path):
    return [[round(lat, 5), round(lng, 5)] for lat, lng in path]


def _segments(plan, levels):
    segments = []
    for i in range(len(plan.checkpoints) - 1):
        path = slice_between(plan.route.points, plan.cumulative, plan.checkpoints[i].mile, plan.checkpoints[i + 1].mile)
        segments.append({'risk': levels[i].key, 'path': _round_path(simplify(path))})
    return segments


def _geometry(segments):
    geometry = []
    for segment in segments:
        geometry.extend(segment['path'] if not geometry else segment['path'][1:])
    return geometry


def _serialize(plan, samples, levels, score, departure):
    duration_seconds = plan.route.duration_seconds
    segments = _segments(plan, levels)
    return {
        'id': plan.id,
        'name': plan.name,
        'distance_miles': round(plan.route.distance_miles),
        'duration_minutes': round(duration_seconds / 60),
        'departure': _iso(departure),
        'arrival': _iso(plan.checkpoints[-1].eta),
        'geometry': _geometry(segments),
        'segments': segments,
        'checkpoints': [
            {
                'mile': round(cp.mile, 1),
                'lat': round(cp.lat, 5),
                'lng': round(cp.lng, 5),
                'eta': _iso(cp.eta),
                'wind_mph': round(sample.wind_mph, 1),
                'rain_in_hr': round(sample.rain_in_hr, 2),
                'snow_in_hr': round(sample.snow_in_hr, 2),
                'risk': level.key,
            }
            for cp, sample, level in zip(plan.checkpoints, samples, levels)
        ],
        'summary': {
            'miles': {key: round(value, 1) for key, value in score.miles.items()},
            'average_risk': round(score.average_risk, 2),
            'worst_risk': score.worst_risk.key,
        },
    }


def _anchors(plans):
    anchors = []
    for plan in plans:
        for mile in mile_marks(plan.route.distance_miles, ANCHOR_SPACING_MILES):
            anchors.append(point_at_mile(plan.route.points, plan.cumulative, mile))
    return anchors


def analyze_trip(origin, destination, departure, weight_lbs, spacing_miles):
    start = geocode(origin)
    end = geocode(destination)
    routes = find_routes(get_routing_provider(), (start.lat, start.lng), (end.lat, end.lng))
    plans = [_plan_route(number, route, departure, spacing_miles) for number, route in enumerate(routes, start=1)]

    etas = [cp.eta for plan in plans for cp in plan.checkpoints]
    book = load_forecasts(
        [(cp.lat, cp.lng) for plan in plans for cp in plan.checkpoints],
        min(etas).date(),
        max(etas).date(),
    )

    assessed = {plan.id: _assess(plan, book, weight_lbs) for plan in plans}
    scores = {
        plan.id: score_route(assessed[plan.id][1], [cp.mile for cp in plan.checkpoints])
        for plan in plans
    }
    ranked = rank_routes(
        [Candidate(plan.id, scores[plan.id], plan.route.duration_seconds / 60) for plan in plans]
    )
    by_id = {plan.id: plan for plan in plans}

    trip_id = uuid.uuid4().hex
    cache.set(
        trip_cache_key(trip_id),
        {'anchors': _anchors(plans), 'weight_lbs': weight_lbs},
        TRIP_CACHE_SECONDS,
    )

    return {
        'trip_id': trip_id,
        'origin': {'label': start.label, 'lat': round(start.lat, 5), 'lng': round(start.lng, 5)},
        'destination': {'label': end.label, 'lat': round(end.lat, 5), 'lng': round(end.lng, 5)},
        'recommended_route_id': ranked[0].id,
        'routes': [
            _serialize(by_id[c.id], *assessed[c.id], scores[c.id], departure)
            for c in ranked
        ],
    }
