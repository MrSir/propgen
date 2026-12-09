from dataclasses import dataclass
from typing import TypeAlias

from propgen.services.geometry.placement import Placement
from propgen.services.geometry.vector_math import Vector3

Face: TypeAlias = tuple[int, ...]


@dataclass(frozen=True)
class Shape:
    positions: tuple[Vector3, ...]
    faces: tuple[Face, ...]
    smooth: tuple[bool, ...]

    @property
    def triangle_count(self) -> int:
        return sum(len(face) - 2 for face in self.faces)

    def placed(self, placement: Placement) -> "Shape":
        return Shape(tuple(placement.apply(position) for position in self.positions), self.faces, self.smooth)

    def face_points(self, face_index: int) -> tuple[Vector3, ...]:
        return tuple(self.positions[index] for index in self.faces[face_index])
