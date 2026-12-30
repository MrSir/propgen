from propgen.services.geometry.vector_math import Vector3
from propgen.services.mesh.shape import Face, Shape
from propgen.services.primitives.ring import Ring
from propgen.services.primitives.tube_path import TubePath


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
        return tuple(
            ring.points(point, self._radius, frame.first_axis, frame.second_axis)
            for point, frame in zip(self._path, TubePath(self._path).frames(), strict=True)
        )
