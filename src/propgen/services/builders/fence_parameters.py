from dataclasses import dataclass

from propgen.constants import FENCE_RAIL_PATH_SEGMENTS
from propgen.services.geometry.vector_math import Vector3


@dataclass(frozen=True)
class FenceParameters:
    piece: str
    span_length: float
    post_height: float
    post_radius: float
    rail_radius: float
    post_segments: int
    rail_segments: int
    rail_heights: tuple[float, ...]
    end_overlap: float
    sag: float
    lean: float
    post_embed: float

    def rail_path(self, height: float) -> tuple[Vector3, ...]:
        return tuple(self._rail_point(height, index) for index in range(FENCE_RAIL_PATH_SEGMENTS + 1))

    def _rail_point(self, height: float, index: int) -> Vector3:
        along = index / FENCE_RAIL_PATH_SEGMENTS
        bend = 4.0 * along * (1.0 - along)
        overlap = self.end_overlap * ((index == FENCE_RAIL_PATH_SEGMENTS) - (index == 0))
        return (self.span_length * along + overlap, self.lean * bend, height - self.sag * bend)
