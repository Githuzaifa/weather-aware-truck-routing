from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class Route:
    points: list
    distance_miles: float
    duration_seconds: float


class RoutingProvider(ABC):
    @abstractmethod
    def routes(self, waypoints, alternatives=0):
        ...
