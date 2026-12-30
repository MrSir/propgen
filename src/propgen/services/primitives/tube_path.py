from dataclasses import dataclass

from propgen.constants import PARALLEL_LIMIT, TUBE_MIN_INNER_RATIO, TUBE_MIN_RING_ALIGNMENT, X_AXIS, Z_AXIS, ZERO_VECTOR
from propgen.services.geometry.vector_math import Vector3, add, cross, dot, length, normalize, scale, subtract
from propgen.services.primitives.ring import Ring


@dataclass(frozen=True)
class RingFrame:
    first_axis: Vector3
    second_axis: Vector3


class TubePath:
    def __init__(self, points: tuple[Vector3, ...]) -> None:
        self._segments = tuple(subtract(end, start) for start, end in zip(points, points[1:], strict=False))

    def sharp_turn(self) -> int | None:
        directions = self._directions()
        for index in range(1, len(directions)):
            if length(add(directions[index - 1], directions[index])) <= 2.0 * TUBE_MIN_RING_ALIGNMENT:
                return index
        return None

    def folds(self, radius: float, segments: int) -> bool:
        ring = Ring(segments)
        offsets = tuple(
            ring.points(ZERO_VECTOR, radius, frame.first_axis, frame.second_axis) for frame in self.frames()
        )
        return any(
            self._segment_folds(segment, offsets[index], offsets[index + 1])
            for index, segment in enumerate(self._segments)
        )

    def frames(self) -> tuple[RingFrame, ...]:
        directions = self._directions()
        tangents = tuple(
            normalize(add(before, after))
            for before, after in zip((directions[0], *directions), (*directions, directions[-1]), strict=True)
        )
        axis = self._first_axis(tangents[0])
        frames = [self._frame(axis, tangents[0])]
        for index, direction in enumerate(directions):
            axis = self._turned(axis, tangents[index], direction)
            axis = self._turned(axis, direction, tangents[index + 1])
            frames.append(self._frame(axis, tangents[index + 1]))
        return tuple(frames)

    def _directions(self) -> tuple[Vector3, ...]:
        return tuple(normalize(segment) for segment in self._segments)

    def _segment_folds(self, segment: Vector3, start: tuple[Vector3, ...], end: tuple[Vector3, ...]) -> bool:
        edges = tuple(add(segment, subtract(last, first)) for first, last in zip(start, end, strict=True))
        shortest = TUBE_MIN_INNER_RATIO * dot(segment, segment)
        return any(
            dot(edges[index], segment) < shortest
            or self._faces_inward(segment, (start[index - 1], start[index]), (end[index - 1], end[index]))
            for index in range(len(edges))
        )

    @staticmethod
    def _faces_inward(segment: Vector3, start: tuple[Vector3, Vector3], end: tuple[Vector3, Vector3]) -> bool:
        normal = cross(add(segment, subtract(end[1], start[0])), add(segment, subtract(end[0], start[1])))
        middle = add(add(start[0], start[1]), add(end[0], end[1]))
        direction = normalize(segment)
        return dot(normal, subtract(middle, scale(direction, dot(middle, direction)))) <= 0.0

    @staticmethod
    def _frame(axis: Vector3, tangent: Vector3) -> RingFrame:
        return RingFrame(axis, cross(tangent, axis))

    @staticmethod
    def _turned(axis: Vector3, start: Vector3, end: Vector3) -> Vector3:
        turned = subtract(axis, scale(add(start, end), dot(axis, end) / (1.0 + dot(start, end))))
        return normalize(subtract(turned, scale(end, dot(turned, end))))

    @staticmethod
    def _first_axis(tangent: Vector3) -> Vector3:
        reference = X_AXIS if abs(dot(tangent, Z_AXIS)) > PARALLEL_LIMIT else Z_AXIS
        return normalize(cross(reference, tangent))
