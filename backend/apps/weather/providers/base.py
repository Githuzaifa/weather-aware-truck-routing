from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class WeatherSample:
    wind_mph: float
    rain_in_hr: float
    snow_in_hr: float


@dataclass(frozen=True)
class HourlyForecast:
    times: list
    wind_mph: list
    rain_in_hr: list
    snow_in_hr: list

    def at(self, when):
        hours = (when - self.times[0]).total_seconds() / 3600
        index = min(max(round(hours), 0), len(self.times) - 1)
        return WeatherSample(self.wind_mph[index], self.rain_in_hr[index], self.snow_in_hr[index])


class WeatherProvider(ABC):
    @abstractmethod
    def forecasts(self, points, start_date, end_date):
        ...
