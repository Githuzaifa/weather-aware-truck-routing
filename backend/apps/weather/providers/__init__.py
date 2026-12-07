from .open_meteo import OpenMeteoProvider


def get_weather_provider():
    return OpenMeteoProvider()
