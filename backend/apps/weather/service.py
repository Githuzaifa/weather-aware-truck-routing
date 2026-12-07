from django.core.cache import cache

from .providers import get_weather_provider

DEFAULT_GRID_STEP = 0.1
MAX_CELLS = 220
CACHE_SECONDS = 20 * 60


def snap(value, step):
    return round(round(value / step) * step, 4)


def fit_step(points, step, max_cells):
    while len({(snap(lat, step), snap(lng, step)) for lat, lng in points}) > max_cells:
        step = round(step * 1.25, 3)
    return step


class ForecastBook:
    def __init__(self, forecasts, step):
        self.forecasts = forecasts
        self.step = step

    def sample(self, lat, lng, when):
        return self.forecasts[(snap(lat, self.step), snap(lng, self.step))].at(when)


def load_forecasts(points, start_date, end_date, step=DEFAULT_GRID_STEP):
    step = fit_step(points, step, MAX_CELLS)
    cells = sorted({(snap(lat, step), snap(lng, step)) for lat, lng in points})
    keys = {cell: f'forecast:{cell[0]}:{cell[1]}:{start_date}:{end_date}' for cell in cells}

    cached = cache.get_many(keys.values())
    forecasts = {cell: cached[key] for cell, key in keys.items() if key in cached}

    missing = [cell for cell in cells if cell not in forecasts]
    if missing:
        fetched = get_weather_provider().forecasts(missing, start_date, end_date)
        fresh = dict(zip(missing, fetched))
        cache.set_many({keys[cell]: forecast for cell, forecast in fresh.items()}, CACHE_SECONDS)
        forecasts.update(fresh)

    return ForecastBook(forecasts, step)
