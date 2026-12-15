from propgen.constants import GEOMETRY_EPSILON
from propgen.services.geometry.vector_math import Vector2, Vector3, polygon_normal
from propgen.services.mesh.shape import Shape


class FitProjector:
    def project(self, shape: Shape) -> tuple[tuple[Vector2, ...], ...]:
        low, high = self._bounds(shape.positions)
        return tuple(self._face_uvs(shape.face_points(index), low, high) for index in range(len(shape.faces)))

    def _face_uvs(self, points: tuple[Vector3, ...], low: Vector3, high: Vector3) -> tuple[Vector2, ...]:
        mirrored = polygon_normal(points)[1] > GEOMETRY_EPSILON
        return tuple(self._fitted(point, low, high, mirrored) for point in points)

    @staticmethod
    def _fitted(point: Vector3, low: Vector3, high: Vector3, mirrored: bool) -> Vector2:
        u = (point[0] - low[0]) / max(high[0] - low[0], GEOMETRY_EPSILON)
        v = (point[2] - low[2]) / max(high[2] - low[2], GEOMETRY_EPSILON)
        return (1.0 - u if mirrored else u, v)

    @staticmethod
    def _bounds(positions: tuple[Vector3, ...]) -> tuple[Vector3, Vector3]:
        low = (min(p[0] for p in positions), min(p[1] for p in positions), min(p[2] for p in positions))
        high = (max(p[0] for p in positions), max(p[1] for p in positions), max(p[2] for p in positions))
        return low, high
