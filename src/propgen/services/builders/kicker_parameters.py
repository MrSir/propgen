from dataclasses import dataclass


@dataclass(frozen=True)
class KickerParameters:
    height: float
    lip_angle: float
    width: float
