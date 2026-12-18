from dataclasses import dataclass


@dataclass(frozen=True)
class CutFaceParameters:
    piece: str
    seed: int
    width: float
    height: float
    depth: float
    edge_margin: float
    lean: float
    bedding_spacing: float
    drill_spacing: float
    fracture: float
    corner_degrees: float
    collision_width: float
    skirt_depth: float
    toe_height: float = 0.0
    toe_ground: float = 0.0
    toe_lean_degrees: float = 0.0
