from dataclasses import dataclass


@dataclass(frozen=True)
class QuarryBlockParameters:
    seed: int
    length: float
    width: float
    height: float
    depth: float
    edge_radius: float
    unevenness: float
