from dataclasses import dataclass


@dataclass(frozen=True)
class BoulderParameters:
    seed: int
    size: float
    flatness: float
    points: int
    cuts: int
    bevel: float
    noise: float
    subdivisions: int
