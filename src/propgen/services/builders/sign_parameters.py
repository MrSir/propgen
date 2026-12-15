from dataclasses import dataclass


@dataclass(frozen=True)
class SignParameters:
    piece: str
    board_width: float
    board_height: float
    board_thickness: float
    board_bend: float
    post_height: float
    post_radius: float
    post_spacing: float
