from typing import Any

from propgen.services.geometry.vector_math import Vector3, dot, polygon_normal, subtract
from propgen.services.mesh.shape import Shape


def centre(points: tuple[Vector3, ...]) -> Vector3:
    return (
        sum(point[0] for point in points) / len(points),
        sum(point[1] for point in points) / len(points),
        sum(point[2] for point in points) / len(points),
    )


def faces_pointing_away(shape: Shape, inside: Vector3) -> list[bool]:
    return [
        dot(polygon_normal(shape.face_points(index)), subtract(centre(shape.face_points(index)), inside)) > 0.0
        for index in range(len(shape.faces))
    ]


def flat(pairs: tuple[tuple[float, ...], ...] | list[tuple[float, ...]]) -> list[float]:
    return [value for pair in pairs for value in pair]


def prop_data(**overrides: Any) -> dict[str, Any]:
    data: dict[str, Any] = {
        "format_version": 1,
        "name": "TestProp",
        "parts": [{"primitive": "box", "slot": "Paint", "size": [1.0, 1.0, 1.0]}],
    }
    data.update(overrides)
    return data
