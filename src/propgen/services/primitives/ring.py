import math

from propgen.services.geometry.vector_math import Vector3, add, scale


class Ring:
    def __init__(self, segments: int) -> None:
        self._segments = segments

    def points(self, centre: Vector3, radius: float, first_axis: Vector3, second_axis: Vector3) -> tuple[Vector3, ...]:
        return tuple(
            add(centre, add(scale(first_axis, radius * math.cos(angle)), scale(second_axis, radius * math.sin(angle))))
            for angle in (2.0 * math.pi * index / self._segments for index in range(self._segments))
        )

    def side_faces(self, first_ring_start: int, second_ring_start: int) -> tuple[tuple[int, ...], ...]:
        return tuple(
            (
                first_ring_start + index,
                first_ring_start + (index + 1) % self._segments,
                second_ring_start + (index + 1) % self._segments,
                second_ring_start + index,
            )
            for index in range(self._segments)
        )

    def cap(self, start: int, facing_forward: bool) -> tuple[int, ...]:
        indices = tuple(start + index for index in range(self._segments))
        return indices if facing_forward else tuple(reversed(indices))
