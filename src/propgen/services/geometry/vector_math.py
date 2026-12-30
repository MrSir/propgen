import math
from typing import TypeAlias

from propgen.constants import GEOMETRY_EPSILON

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


def polygon_normal(points: tuple[Vector3, ...]) -> Vector3:
    total = (0.0, 0.0, 0.0)
    for index, current in enumerate(points):
        following = points[(index + 1) % len(points)]
        total = add(total, cross(current, following))
    reach = max(length(subtract(point, points[0])) for point in points)
    size = length(total)
    if size <= GEOMETRY_EPSILON * min(1.0, reach * reach):
        raise DegenerateVectorError(f"cannot normalize the zero-length vector {total}")
    return scale(total, 1.0 / size)


def signed_area(points: tuple[Vector2, ...]) -> float:
    total = 0.0
    for index, current in enumerate(points):
        following = points[(index + 1) % len(points)]
        total += current[0] * following[1] - following[0] * current[1]
    return total * 0.5


def as_vector3(values: tuple[float, ...]) -> Vector3:
    return (values[0], values[1], values[2])
