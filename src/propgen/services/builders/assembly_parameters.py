from dataclasses import dataclass

from propgen.services.geometry.placement import Placement
from propgen.services.geometry.vector_math import Vector3


@dataclass(frozen=True)
class AssemblyPiece:
    shape: str
    size: Vector3
    placement: Placement
    bevel: float
    segments: int
    slot: str


@dataclass(frozen=True)
class AssemblyParameters:
    pieces: tuple[AssemblyPiece, ...]
