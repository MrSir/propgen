from propgen.constants import UV_METRES_PER_UNIT
from propgen.services.geometry.vector_math import Vector2, Vector3, polygon_normal
from propgen.services.mesh.shape import Shape


class BoxProjector:
    def __init__(self, metres_per_unit: float) -> None:
        self._metres_per_unit = metres_per_unit

    def project(self, shape: Shape) -> tuple[tuple[Vector2, ...], ...]:
        return tuple(self._face_uvs(shape.face_points(index)) for index in range(len(shape.faces)))

    def _face_uvs(self, points: tuple[Vector3, ...]) -> tuple[Vector2, ...]:
        normal = polygon_normal(points)
        axis = max(range(3), key=lambda component: abs(normal[component]))
        side = 1.0 if normal[axis] >= 0.0 else -1.0
        return tuple(self._scaled(self._planar(point, axis, side)) for point in points)

    @staticmethod
    def _planar(point: Vector3, axis: int, side: float) -> Vector2:
        if axis == 0:
            return (point[1] * side, point[2])
        if axis == 1:
            return (-point[0] * side, point[2])
        return (point[0], point[1] * side)

    def _scaled(self, uv: Vector2) -> Vector2:
        return (uv[0] / self._metres_per_unit, uv[1] / self._metres_per_unit)


def create_box_projector() -> BoxProjector:
    return BoxProjector(UV_METRES_PER_UNIT)
