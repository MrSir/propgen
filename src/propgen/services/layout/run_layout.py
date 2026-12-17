import math
from collections.abc import Callable
from dataclasses import dataclass
from typing import TypeAlias

from propgen.constants import GEOMETRY_EPSILON, RUN_MIN_POINTS, RUN_MIN_SPAN_RATIO
from propgen.services.geometry.vector_math import Vector2, Vector3, add, length, scale, subtract
from propgen.services.params.field_reader import PropParameterError

GroundHeight: TypeAlias = Callable[[float, float], float]


@dataclass(frozen=True)
class PostTransform:
    location: Vector3
    yaw_degrees: float


@dataclass(frozen=True)
class SpanTransform:
    location: Vector3
    yaw_degrees: float
    pitch_degrees: float
    length_scale: float
    variant: int


@dataclass(frozen=True)
class Run:
    posts: tuple[PostTransform, ...]
    spans: tuple[SpanTransform, ...]


class RunLayout:
    def __init__(
        self, span_length: float, pivot_height: float, variant_count: int, ground_height: GroundHeight
    ) -> None:
        if not math.isfinite(span_length) or span_length <= GEOMETRY_EPSILON:
            raise PropParameterError("span_length", f"must be a positive number, is {span_length}")
        if not math.isfinite(pivot_height) or pivot_height < 0.0:
            raise PropParameterError("pivot_height", f"must be zero or more, is {pivot_height}")
        if variant_count < 1:
            raise PropParameterError("variant_count", f"must be at least 1, is {variant_count}")
        self._span_length = span_length
        self._pivot_height = pivot_height
        self._variant_count = variant_count
        self._ground_height = ground_height

    def layout(self, polyline: tuple[Vector2, ...]) -> Run:
        self._check(polyline)
        bases: list[Vector3] = []
        yaws: list[float] = []
        for start, end in zip(polyline, polyline[1:]):
            yaw = math.degrees(math.atan2(end[1] - start[1], end[0] - start[0]))
            for point in self._segment_points(start, end):
                bases.append(self._base(point))
                yaws.append(yaw)
        bases.append(self._base(polyline[-1]))
        yaws.append(yaws[-1])
        return Run(
            posts=tuple(PostTransform(base, yaw) for base, yaw in zip(bases, yaws, strict=True)),
            spans=tuple(
                self._span(index, bases[index], bases[index + 1], yaws[index]) for index in range(len(bases) - 1)
            ),
        )

    @staticmethod
    def _check(polyline: tuple[Vector2, ...]) -> None:
        if len(polyline) < RUN_MIN_POINTS:
            raise PropParameterError("polyline", f"needs at least {RUN_MIN_POINTS} points, has {len(polyline)}")
        if not all(math.isfinite(value) for point in polyline for value in point):
            raise PropParameterError("polyline", "points must be finite")
        for index, (start, end) in enumerate(zip(polyline, polyline[1:])):
            if math.dist(start, end) <= GEOMETRY_EPSILON:
                raise PropParameterError(f"polyline[{index + 1}]", "repeats the point before it")

    def _segment_points(self, start: Vector2, end: Vector2) -> tuple[Vector2, ...]:
        distance = math.dist(start, end)
        spans = max(1, math.ceil(distance / self._span_length - RUN_MIN_SPAN_RATIO))
        fractions = (index * self._span_length / distance for index in range(spans))
        return tuple(
            (start[0] + (end[0] - start[0]) * fraction, start[1] + (end[1] - start[1]) * fraction)
            for fraction in fractions
        )

    def _base(self, point: Vector2) -> Vector3:
        height = self._ground_height(point[0], point[1])
        if not math.isfinite(height):
            raise PropParameterError("ground_height", f"is {height} at {point}")
        return (point[0], point[1], height)

    def _span(self, index: int, start: Vector3, end: Vector3, yaw: float) -> SpanTransform:
        direction = subtract(end, start)
        pitch = math.atan2(direction[2], math.hypot(direction[0], direction[1]))
        heading = math.radians(yaw)
        offset = scale((math.cos(heading), math.sin(heading), 0.0), self._pivot_height * math.sin(pitch))
        lift = (0.0, 0.0, self._pivot_height * (1.0 - math.cos(pitch)))
        return SpanTransform(
            location=add(start, add(offset, lift)),
            yaw_degrees=yaw,
            pitch_degrees=math.degrees(pitch),
            length_scale=length(direction) / self._span_length,
            variant=index % self._variant_count,
        )
