import pytest

from propgen.constants import DEFAULT_SEGMENTS, HUB_AXIS_ROTATION_DEGREES
from propgen.services.builders.boom_gate_builder import BoomGateBuilder
from propgen.services.geometry.placement import Placement
from propgen.services.params.prop_parameters import BoxSpec, CollisionParameters, CylinderSpec, PropShapes
from tests.constants import (
    BOOM_GATE_ARM_LENGTH,
    BOOM_GATE_ARM_UNDERSIDE,
    BOOM_GATE_BAND_COUNT,
    BOOM_GATE_CABINET_TOP,
    BOOM_GATE_HINGE_OFFSET,
    BOOM_GATE_HUB_RADIUS,
    BOOM_GATE_LENGTH_TOLERANCE,
)
from tests.helpers import boom_gate_parameters, box_extent


def build(piece: str, **overrides: float) -> PropShapes:
    return BoomGateBuilder(boom_gate_parameters(piece=piece, **overrides)).build()


def test_build_arm_spans_the_arm_length_from_the_pivot() -> None:
    parts = build("arm").parts

    assert pytest.approx(0.0, abs=BOOM_GATE_LENGTH_TOLERANCE) == min(box_extent(part, 0)[0] for part in parts)
    assert pytest.approx(BOOM_GATE_ARM_LENGTH, abs=BOOM_GATE_LENGTH_TOLERANCE) == max(
        box_extent(part, 0)[1] for part in parts
    )
    assert [pytest.approx((-0.05, 0.05))] * BOOM_GATE_BAND_COUNT == [box_extent(part, 1) for part in parts]
    assert [pytest.approx((-0.05, 0.05))] * BOOM_GATE_BAND_COUNT == [box_extent(part, 2) for part in parts]


def test_build_arm_alternates_red_and_white_bands_from_the_pivot() -> None:
    assert ["BandRed", "BandWhite"] * (BOOM_GATE_BAND_COUNT // 2) == [part.slot for part in build("arm").parts]


def test_build_arm_bands_follow_each_other_without_gaps() -> None:
    extents = [box_extent(part, 0) for part in build("arm").parts]

    assert [pytest.approx(end) for _, end in extents[:-1]] == [start for start, _ in extents[1:]]


def test_build_arm_shortens_the_last_band() -> None:
    parts = build("arm", arm_length=6.2).parts

    assert 13 == len(parts)
    assert pytest.approx((6.0, 6.2)) == box_extent(parts[-1], 0)


def test_build_arm_collision_is_one_box_over_the_arm() -> None:
    assert (CollisionParameters(BoxSpec((6.0, 0.1, 0.1)), Placement((3.0, 0.0, 0.0))),) == build("arm").collision


def test_build_housing_parts_and_slots() -> None:
    parts = build("housing").parts

    assert ["Footing", "Housing", "Housing", "Mechanism", "Mechanism"] == [part.slot for part in parts]
    assert pytest.approx((0.0, 0.15)) == box_extent(parts[0], 2)
    assert pytest.approx((-0.3, 0.3)) == box_extent(parts[0], 0)
    assert pytest.approx((0.15, BOOM_GATE_CABINET_TOP)) == box_extent(parts[1], 2)
    assert pytest.approx((-0.2, 0.2)) == box_extent(parts[1], 1)
    assert pytest.approx((BOOM_GATE_CABINET_TOP, 1.24)) == box_extent(parts[2], 2)
    assert pytest.approx((-0.22, 0.22)) == box_extent(parts[2], 0)


def test_build_housing_hub_ends_where_the_arm_side_starts() -> None:
    hub = build("housing").parts[3]

    assert isinstance(hub.primitive, CylinderSpec)
    assert pytest.approx((BOOM_GATE_HUB_RADIUS, 0.1)) == (hub.primitive.radius, hub.primitive.height)
    assert DEFAULT_SEGMENTS == hub.primitive.segments
    assert Placement((0.0, 0.2, 1.0), HUB_AXIS_ROTATION_DEGREES) == hub.placement
    assert pytest.approx(BOOM_GATE_HINGE_OFFSET - 0.05) == hub.placement.apply((0.0, 0.0, 0.1))[1]


def test_build_housing_counterweight_sits_behind_the_hub_against_the_cabinet() -> None:
    counterweight = build("housing").parts[4]

    assert pytest.approx((-0.3, -BOOM_GATE_HUB_RADIUS)) == box_extent(counterweight, 0)
    assert pytest.approx((0.2, 0.3)) == box_extent(counterweight, 1)
    assert pytest.approx((0.9, 1.1)) == box_extent(counterweight, 2)


def test_build_housing_collision_covers_footing_cabinet_and_counterweight() -> None:
    shapes = build("housing")
    collision = shapes.collision

    assert 3 == len(collision)
    assert pytest.approx(box_extent(shapes.parts[0], 2)) == box_extent(collision[0], 2)
    assert pytest.approx((0.15, 1.24)) == box_extent(collision[1], 2)
    assert pytest.approx((-0.22, 0.22)) == box_extent(collision[1], 1)
    assert collision[2].primitive == shapes.parts[4].primitive
    assert collision[2].placement == shapes.parts[4].placement


def test_build_rest_post_holds_the_arm_at_its_height() -> None:
    parts = build("rest_post").parts

    assert ["Footing", "Post", "Post", "Post"] == [part.slot for part in parts]
    assert pytest.approx((-0.18, 0.18)) == box_extent(parts[0], 0)
    assert pytest.approx((0.15, BOOM_GATE_ARM_UNDERSIDE)) == box_extent(parts[1], 2)
    assert pytest.approx((-0.08, 0.08)) == box_extent(parts[1], 0)
    assert [pytest.approx((-0.07, -0.05)), pytest.approx((0.05, 0.07))] == [box_extent(prong, 1) for prong in parts[2:]]
    assert [pytest.approx((BOOM_GATE_ARM_UNDERSIDE, 1.05))] * 2 == [box_extent(prong, 2) for prong in parts[2:]]


def test_build_rest_post_collision_reaches_the_prong_tops() -> None:
    collision = build("rest_post").collision

    assert 2 == len(collision)
    assert pytest.approx((0.0, 0.15)) == box_extent(collision[0], 2)
    assert pytest.approx((0.15, 1.05)) == box_extent(collision[1], 2)


@pytest.mark.parametrize("piece", ["housing", "rest_post"])
def test_build_footing_follows_footing_height(piece: str) -> None:
    assert pytest.approx((0.0, 0.3)) == box_extent(build(piece, footing_height=0.3).parts[0], 2)
