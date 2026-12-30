from propgen.services.geometry.vector_math import Vector2
from propgen.services.mesh.shape import Shape
from propgen.services.uv.box_projector import BoxProjector


class BoundedProjector:
    def __init__(self, projector: BoxProjector) -> None:
        self._projector = projector

    def project(self, shape: Shape) -> tuple[tuple[Vector2, ...], ...]:
        return tuple(self._bounded(uvs) for uvs in self._projector.project(shape))

    @staticmethod
    def _bounded(uvs: tuple[Vector2, ...]) -> tuple[Vector2, ...]:
        low = (min(uv[0] for uv in uvs), min(uv[1] for uv in uvs))
        span = max(1.0, max(uv[0] for uv in uvs) - low[0], max(uv[1] for uv in uvs) - low[1])
        return tuple(((uv[0] - low[0]) / span, (uv[1] - low[1]) / span) for uv in uvs)
