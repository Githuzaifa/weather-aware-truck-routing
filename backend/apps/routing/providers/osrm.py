import requests
from django.conf import settings

from ..errors import RoutingError
from .base import Route, RoutingProvider

METERS_PER_MILE = 1609.344


class OsrmProvider(RoutingProvider):
    def routes(self, waypoints, alternatives=0):
        coordinates = ';'.join(f'{lng},{lat}' for lat, lng in waypoints)
        try:
            response = requests.get(
                f'{settings.OSRM_URL}/route/v1/driving/{coordinates}',
                params={
                    'alternatives': alternatives if alternatives else 'false',
                    'overview': 'full',
                    'geometries': 'geojson',
                },
                headers={'User-Agent': settings.HTTP_USER_AGENT},
                timeout=settings.HTTP_TIMEOUT_SECONDS,
            )
            payload = response.json()
        except (requests.RequestException, ValueError) as exc:
            raise RoutingError('The routing service is not responding. Please try again.') from exc

        if payload.get('code') == 'NoRoute':
            raise RoutingError('No drivable route exists between those two places.')
        if response.status_code != 200 or payload.get('code') != 'Ok':
            raise RoutingError('The routing service could not build a route for that trip.')

        return [
            Route(
                points=[(lat, lng) for lng, lat in item['geometry']['coordinates']],
                distance_miles=item['distance'] / METERS_PER_MILE,
                duration_seconds=item['duration'],
            )
            for item in payload['routes']
            if len(item['geometry']['coordinates']) > 1
        ]
