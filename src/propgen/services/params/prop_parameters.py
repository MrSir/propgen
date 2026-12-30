from dataclasses import dataclass
from typing import TypeAlias

from propgen.services.geometry.placement import Placement
from propgen.services.geometry.vector_math import Vector2, Vector3


@dataclass(frozen=True)
class BoxSpec:
    size: Vector3


@dataclass(frozen=True)
class CylinderSpec:
    radius: float
    height: float
    segments: int


@dataclass(frozen=True)
class TubeSpec:
    path: tuple[Vector3, ...]
    radius: float
    segments: int
    capped: bool


@dataclass(frozen=True)
class ExtrusionSpec:
    profile: tuple[Vector2, ...]
    depth: float


@dataclass(frozen=True)
class MeshSpec:
    positions: tuple[Vector3, ...]
    faces: tuple[tuple[int, ...], ...]
    smooth: tuple[bool, ...] = ()


PrimitiveSpec: TypeAlias = BoxSpec | CylinderSpec | TubeSpec | ExtrusionSpec | MeshSpec
CollisionSpec: TypeAlias = BoxSpec | CylinderSpec | MeshSpec


@dataclass(frozen=True)
class PartParameters:
    primitive: PrimitiveSpec
    placement: Placement
    slot: str
    fit_uv: bool = False
    turn_uv: bool = False
    bounded_uv: bool = False


@dataclass(frozen=True)
class CollisionParameters:
    primitive: CollisionSpec
    placement: Placement


@dataclass(frozen=True)
class PropShapes:
    parts: tuple[PartParameters, ...]
    collision: tuple[CollisionParameters, ...]


@dataclass(frozen=True)
class PropParameters:
    name: str
    lod_ratios: tuple[float, ...]
    parts: tuple[PartParameters, ...]
    collision: tuple[CollisionParameters, ...]
