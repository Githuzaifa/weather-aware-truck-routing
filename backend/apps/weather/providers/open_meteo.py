from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

import requests
from django.conf import settings

from ..errors import WeatherError
from .base import HourlyForecast, WeatherProvider

CHUNK_SIZE = 50
WORKERS = 4
VARIABLES = 'wind_speed_10m,rain,showers,snowfall'


def _parse(item):
    hourly = item['hourly']
    return HourlyForecast(
        times=[datetime.fromisoformat(value).replace(tzinfo=timezone.utc) for value in hourly['time']],
        wind_mph=[value or 0.0 for value in hourly['wind_speed_10m']],
        rain_in_hr=[(rain or 0.0) + (showers or 0.0) for rain, showers in zip(hourly['rain'], hourly['showers'])],
        snow_in_hr=[value or 0.0 for value in hourly['snowfall']],
    )


class OpenMeteoProvider(WeatherProvider):
    def forecasts(self, points, start_date, end_date):
        chunks = [points[i:i + CHUNK_SIZE] for i in range(0, len(points), CHUNK_SIZE)]
        with ThreadPoolExecutor(max_workers=WORKERS) as pool:
            results = pool.map(lambda chunk: self._fetch(chunk, start_date, end_date), chunks)
            return [forecast for chunk in results for forecast in chunk]

    def _fetch(self, points, start_date, end_date):
        try:
            response = requests.get(
                settings.OPEN_METEO_URL,
                params={
                    'latitude': ','.join(f'{lat:.2f}' for lat, _ in points),
                    'longitude': ','.join(f'{lng:.2f}' for _, lng in points),
                    'hourly': VARIABLES,
                    'wind_speed_unit': 'mph',
                    'precipitation_unit': 'inch',
                    'timezone': 'GMT',
                    'start_date': start_date.isoformat(),
                    'end_date': end_date.isoformat(),
                },
                headers={'User-Agent': settings.HTTP_USER_AGENT},
                timeout=settings.HTTP_TIMEOUT_SECONDS,
            )
            response.raise_for_status()
            payload = response.json()
        except (requests.RequestException, ValueError) as exc:
            raise WeatherError('The weather service is not responding. Please try again.') from exc

        items = payload if isinstance(payload, list) else [payload]
        try:
            return [_parse(item) for item in items]
        except (KeyError, TypeError, ValueError) as exc:
            raise WeatherError('The weather service returned data we could not read.') from exc
