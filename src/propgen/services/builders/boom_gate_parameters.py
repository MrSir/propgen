from dataclasses import dataclass

from propgen.constants import BOOM_GATE_CABINET_RISE_RATIO, BOOM_GATE_HUB_LENGTH_RATIO, BOOM_GATE_HUB_RADIUS_RATIO


@dataclass(frozen=True)
class BoomGateParameters:
    piece: str
    arm_length: float
    arm_height: float
    arm_thickness: float
    band_length: float
    housing_size: float
    rest_post_size: float
    footing_height: float

    @property
    def band_count(self) -> int:
        return -int(-self.arm_length // self.band_length)

    @property
    def hinge_offset(self) -> float:
        return self.housing_size / 2.0 + self.arm_thickness * (BOOM_GATE_HUB_LENGTH_RATIO + 0.5)

    @property
    def hub_radius(self) -> float:
        return self.arm_thickness * BOOM_GATE_HUB_RADIUS_RATIO

    @property
    def cabinet_top(self) -> float:
        return self.arm_height + self.housing_size * BOOM_GATE_CABINET_RISE_RATIO

    @property
    def arm_underside(self) -> float:
        return self.arm_height - self.arm_thickness / 2.0
