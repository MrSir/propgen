import math
from dataclasses import dataclass

from propgen.services.geometry.vector_math import Vector3, add


@dataclass(frozen=True)
class Placement:
    origin: Vector3 = (0.0, 0.0, 0.0)
    rotation_degrees: Vector3 = (0.0, 0.0, 0.0)

    def apply(self, point: Vector3) -> Vector3:
        return add(self._rotate(point), self.origin)

    def _rotate(self, point: Vector3) -> Vector3:
        rotated = point
        for axis, degrees in enumerate(self.rotation_degrees):
            rotated = self._rotate_about(rotated, axis, math.radians(degrees))
        return rotated

    @staticmethod
    def _rotate_about(point: Vector3, axis: int, radians: float) -> Vector3:
        cosine, sine = math.cos(radians), math.sin(radians)
        first, second = (axis + 1) % 3, (axis + 2) % 3
        result = list(point)
        result[first] = point[first] * cosine - point[second] * sine
        result[second] = point[first] * sine + point[second] * cosine
        return (result[0], result[1], result[2])
