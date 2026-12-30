import math
import sys
from typing import TypeAlias

from propgen.constants import AREA_NOISE_FACTOR, GEOMETRY_EPSILON

Vector2: TypeAlias = tuple[float, float]
Vector3: TypeAlias = tuple[float, float, float]


class DegenerateVectorError(ValueError):
    pass


class NonFiniteValueError(ValueError):
    pass


def require_finite(name: str, *values: float) -> None:
    if not all(math.isfinite(value) for value in values):
        raise NonFiniteValueError(f"{name} must be finite, got {values}")


def add(a: Vector3, b: Vector3) -> Vector3:
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def subtract(a: Vector3, b: Vector3) -> Vector3:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def scale(a: Vector3, factor: float) -> Vector3:
    return (a[0] * factor, a[1] * factor, a[2] * factor)


def dot(a: Vector3, b: Vector3) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a: Vector3, b: Vector3) -> Vector3:
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def length(a: Vector3) -> float:
    return math.sqrt(dot(a, a))


def require_direction(a: Vector3) -> float:
    size = length(a)
    if size < GEOMETRY_EPSILON:
        raise DegenerateVectorError(f"cannot normalize the zero-length vector {a}")
    return size


def normalize(a: Vector3) -> Vector3:
    return scale(a, 1.0 / require_direction(a))


def largest_component(vectors: tuple[tuple[float, ...], ...]) -> float:
    return max((abs(value) for vector in vectors for value in vector), default=0.0)


def reach_from_first(points: tuple[tuple[float, ...], ...]) -> float:
    return max((math.dist(point, points[0]) for point in points), default=0.0)


def area_noise(points: tuple[tuple[float, ...], ...]) -> float:
    return area_noise_within(points, largest_component(points))


def area_noise_within(points: tuple[tuple[float, ...], ...], largest: float) -> float:
    return len(points) * AREA_NOISE_FACTOR * sys.float_info.epsilon * largest * reach_from_first(points)


def polygon_normal(points: tuple[Vector3, ...]) -> Vector3:
    total = (0.0, 0.0, 0.0)
    offsets = tuple(subtract(point, points[0]) for point in points)
    for index, current in enumerate(offsets):
        total = add(total, cross(current, offsets[(index + 1) % len(offsets)]))
    size = length(total)
    require_finite("polygon area", size)
    if size <= max(GEOMETRY_EPSILON * min(1.0, reach_from_first(points)) ** 2, area_noise(points)):
        raise DegenerateVectorError(f"cannot normalize the zero-length vector {total}")
    return scale(total, 1.0 / size)


def signed_area(points: tuple[Vector2, ...]) -> float:
    total = 0.0
    offsets = tuple((point[0] - points[0][0], point[1] - points[0][1]) for point in points)
    for index, current in enumerate(offsets):
        following = offsets[(index + 1) % len(offsets)]
        total += current[0] * following[1] - following[0] * current[1]
    return total * 0.5


def as_vector3(values: tuple[float, ...]) -> Vector3:
    return (values[0], values[1], values[2])
