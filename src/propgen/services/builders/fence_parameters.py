from dataclasses import dataclass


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
