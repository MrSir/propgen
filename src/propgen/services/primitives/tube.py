from propgen.constants import PARALLEL_LIMIT, X_AXIS, Z_AXIS
from propgen.services.geometry.vector_math import Vector3, cross, dot, normalize, scale, subtract
from propgen.services.mesh.shape import Face, Shape
from propgen.services.primitives.ring import Ring


class TubePrimitive:
    def __init__(self, path: tuple[Vector3, ...], radius: float, segments: int, capped: bool) -> None:
        self._path = path
        self._radius = radius
        self._segments = segments
        self._capped = capped

    def shape(self) -> Shape:
        ring = Ring(self._segments)
        rings = self._rings(ring)
        positions = tuple(point for points in rings for point in points)
        sides = tuple(
            face
            for index in range(len(rings) - 1)
            for face in ring.side_faces(index * self._segments, (index + 1) * self._segments)
        )
        if not self._capped:
            return Shape(positions, sides, tuple(True for _ in sides))
        caps_start = len(positions)
        caps: tuple[Face, ...] = (ring.cap(caps_start, False), ring.cap(caps_start + self._segments, True))
        return Shape(positions + rings[0] + rings[-1], sides + caps, tuple(True for _ in sides) + (False, False))

    def _rings(self, ring: Ring) -> tuple[tuple[Vector3, ...], ...]:
        tangents = self._tangents()
        normal = self._first_normal(tangents[0])
        rings = []
        for point, tangent in zip(self._path, tangents, strict=True):
            normal = normalize(subtract(normal, scale(tangent, dot(normal, tangent))))
            rings.append(ring.points(point, self._radius, normal, cross(tangent, normal)))
        return tuple(rings)

    def _tangents(self) -> tuple[Vector3, ...]:
        last = len(self._path) - 1
        return tuple(
            normalize(subtract(self._path[min(index + 1, last)], self._path[max(index - 1, 0)]))
            for index in range(len(self._path))
        )

    @staticmethod
    def _first_normal(tangent: Vector3) -> Vector3:
        reference = X_AXIS if abs(dot(tangent, Z_AXIS)) > PARALLEL_LIMIT else Z_AXIS
        return normalize(cross(reference, tangent))
