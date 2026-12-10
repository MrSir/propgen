from propgen.constants import (
    BOOM_GATE_ARM,
    BOOM_GATE_BAND_SLOTS,
    BOOM_GATE_CAP_HEIGHT,
    BOOM_GATE_CAP_OVERHANG,
    BOOM_GATE_COUNTERWEIGHT_HEIGHT_RATIO,
    BOOM_GATE_COUNTERWEIGHT_LENGTH_RATIO,
    BOOM_GATE_FOOTING_MARGIN,
    BOOM_GATE_FOOTING_SLOT,
    BOOM_GATE_HOUSING,
    BOOM_GATE_HOUSING_SLOT,
    BOOM_GATE_HUB_LENGTH_RATIO,
    BOOM_GATE_MECHANISM_SLOT,
    BOOM_GATE_POST_SLOT,
    BOOM_GATE_PRONG_THICKNESS,
    DEFAULT_SEGMENTS,
    HUB_AXIS_ROTATION_DEGREES,
)
from propgen.services.builders.boom_gate_parameters import BoomGateParameters
from propgen.services.geometry.placement import Placement
from propgen.services.geometry.vector_math import Vector3
from propgen.services.params.prop_parameters import (
    BoxSpec,
    CollisionParameters,
    CylinderSpec,
    PartParameters,
    PropShapes,
)


class BoomGateBuilder:
    def __init__(self, parameters: BoomGateParameters) -> None:
        self._parameters = parameters

    def build(self) -> PropShapes:
        if self._parameters.piece == BOOM_GATE_HOUSING:
            return self._housing()
        if self._parameters.piece == BOOM_GATE_ARM:
            return self._arm()
        return self._rest_post()

    def _housing(self) -> PropShapes:
        gate = self._parameters
        cap_width = gate.housing_size + 2.0 * BOOM_GATE_CAP_OVERHANG
        cabinet_height = gate.cabinet_top - gate.footing_height
        housing_height = gate.cabinet_top + BOOM_GATE_CAP_HEIGHT - gate.footing_height
        counterweight = self._counterweight_box()
        return PropShapes(
            parts=(
                self._footing(gate.housing_size),
                self._part(
                    (gate.housing_size, gate.housing_size, cabinet_height),
                    (0.0, 0.0, gate.footing_height + cabinet_height / 2.0),
                    BOOM_GATE_HOUSING_SLOT,
                ),
                self._part(
                    (cap_width, cap_width, BOOM_GATE_CAP_HEIGHT),
                    (0.0, 0.0, gate.cabinet_top + BOOM_GATE_CAP_HEIGHT / 2.0),
                    BOOM_GATE_HOUSING_SLOT,
                ),
                PartParameters(
                    primitive=CylinderSpec(
                        radius=gate.hub_radius,
                        height=gate.arm_thickness * BOOM_GATE_HUB_LENGTH_RATIO,
                        segments=DEFAULT_SEGMENTS,
                    ),
                    placement=Placement(
                        origin=(0.0, gate.housing_size / 2.0, gate.arm_height),
                        rotation_degrees=HUB_AXIS_ROTATION_DEGREES,
                    ),
                    slot=BOOM_GATE_MECHANISM_SLOT,
                ),
                self._part(counterweight[0], counterweight[1], BOOM_GATE_MECHANISM_SLOT),
            ),
            collision=(
                self._footing_collision(gate.housing_size),
                self._collision(
                    (cap_width, cap_width, housing_height),
                    (0.0, 0.0, gate.footing_height + housing_height / 2.0),
                ),
                self._collision(counterweight[0], counterweight[1]),
            ),
        )

    def _counterweight_box(self) -> tuple[Vector3, Vector3]:
        gate = self._parameters
        length = gate.housing_size * BOOM_GATE_COUNTERWEIGHT_LENGTH_RATIO - gate.hub_radius
        depth = gate.arm_thickness * BOOM_GATE_HUB_LENGTH_RATIO
        return (
            (length, depth, gate.housing_size * BOOM_GATE_COUNTERWEIGHT_HEIGHT_RATIO),
            (-gate.hub_radius - length / 2.0, gate.housing_size / 2.0 + depth / 2.0, gate.arm_height),
        )

    def _arm(self) -> PropShapes:
        gate = self._parameters
        return PropShapes(
            parts=tuple(self._band(index) for index in range(gate.band_count)),
            collision=(
                self._collision(
                    (gate.arm_length, gate.arm_thickness, gate.arm_thickness), (gate.arm_length / 2.0, 0.0, 0.0)
                ),
            ),
        )

    def _band(self, index: int) -> PartParameters:
        gate = self._parameters
        start = index * gate.band_length
        length = min(gate.band_length, gate.arm_length - start)
        return self._part(
            (length, gate.arm_thickness, gate.arm_thickness),
            (start + length / 2.0, 0.0, 0.0),
            BOOM_GATE_BAND_SLOTS[index % len(BOOM_GATE_BAND_SLOTS)],
        )

    def _rest_post(self) -> PropShapes:
        gate = self._parameters
        post_height = gate.arm_underside - gate.footing_height
        prong_offset = gate.arm_thickness / 2.0 + BOOM_GATE_PRONG_THICKNESS / 2.0
        full_height = gate.arm_height + gate.arm_thickness / 2.0 - gate.footing_height
        return PropShapes(
            parts=(
                self._footing(gate.rest_post_size),
                self._part(
                    (gate.rest_post_size, gate.rest_post_size, post_height),
                    (0.0, 0.0, gate.footing_height + post_height / 2.0),
                    BOOM_GATE_POST_SLOT,
                ),
                *(
                    self._part(
                        (gate.rest_post_size, BOOM_GATE_PRONG_THICKNESS, gate.arm_thickness),
                        (0.0, side * prong_offset, gate.arm_height),
                        BOOM_GATE_POST_SLOT,
                    )
                    for side in (-1.0, 1.0)
                ),
            ),
            collision=(
                self._footing_collision(gate.rest_post_size),
                self._collision(
                    (gate.rest_post_size, gate.rest_post_size, full_height),
                    (0.0, 0.0, gate.footing_height + full_height / 2.0),
                ),
            ),
        )

    def _footing(self, post_size: float) -> PartParameters:
        size, origin = self._footing_box(post_size)
        return self._part(size, origin, BOOM_GATE_FOOTING_SLOT)

    def _footing_collision(self, post_size: float) -> CollisionParameters:
        size, origin = self._footing_box(post_size)
        return self._collision(size, origin)

    def _footing_box(self, post_size: float) -> tuple[Vector3, Vector3]:
        width = post_size + 2.0 * BOOM_GATE_FOOTING_MARGIN
        height = self._parameters.footing_height
        return (width, width, height), (0.0, 0.0, height / 2.0)

    @staticmethod
    def _part(size: Vector3, origin: Vector3, slot: str) -> PartParameters:
        return PartParameters(primitive=BoxSpec(size=size), placement=Placement(origin=origin), slot=slot)

    @staticmethod
    def _collision(size: Vector3, origin: Vector3) -> CollisionParameters:
        return CollisionParameters(primitive=BoxSpec(size=size), placement=Placement(origin=origin))
