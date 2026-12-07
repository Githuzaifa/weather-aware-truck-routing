from dataclasses import dataclass
from enum import IntEnum


class RiskLevel(IntEnum):
    LOW = 0
    MODERATE = 1
    HIGH = 2
    SEVERE = 3
    NO_TRAVEL = 4

    @property
    def key(self):
        return self.name.lower()


@dataclass(frozen=True)
class Scale:
    moderate: float
    high: float
    severe: float
    no_travel: float
    no_travel_exclusive: bool = False


WIND = Scale(moderate=25, high=35, severe=45, no_travel=55)
RAIN = Scale(moderate=0.10, high=0.25, severe=0.50, no_travel=1.00, no_travel_exclusive=True)
SNOW = Scale(moderate=0.5, high=1.0, severe=2.0, no_travel=3.0, no_travel_exclusive=True)
