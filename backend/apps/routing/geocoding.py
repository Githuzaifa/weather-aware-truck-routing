from dataclasses import dataclass

import requests
from django.conf import settings
from django.core.cache import cache

from .errors import PlaceNotFoundError, RoutingError

CACHE_SECONDS = 24 * 3600


@dataclass(frozen=True)
class Place:
    label: str
    lat: float
    lng: float


def geocode(query):
    text = query.strip()
    key = f'geocode:{text.lower()}'
    cached = cache.get(key)
    if cached:
        return cached

    try:
        response = requests.get(
            f'{settings.NOMINATIM_URL}/search',
            params={'q': text, 'format': 'jsonv2', 'limit': 1, 'countrycodes': 'us'},
            headers={'User-Agent': settings.HTTP_USER_AGENT},
            timeout=settings.HTTP_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        matches = response.json()
    except (requests.RequestException, ValueError) as exc:
        raise RoutingError('The address lookup service is not responding. Please try again.') from exc

    if not matches:
        raise PlaceNotFoundError(f"We couldn't find '{text}' in the United States.")

    place = Place(label=text, lat=float(matches[0]['lat']), lng=float(matches[0]['lon']))
    cache.set(key, place, CACHE_SECONDS)
    return place
