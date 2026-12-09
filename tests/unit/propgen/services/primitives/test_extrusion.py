from propgen.services.primitives.extrusion import ExtrusionPrimitive
from tests.constants import EXTRUSION_DEPTH, EXTRUSION_PROFILE
from tests.helpers import faces_pointing_away


def test_shape_has_a_side_per_profile_edge_and_two_caps() -> None:
    shape = ExtrusionPrimitive(EXTRUSION_PROFILE, EXTRUSION_DEPTH).shape()

    assert len(EXTRUSION_PROFILE) + 2 == len(shape.faces)
    assert 2 * len(EXTRUSION_PROFILE) == len(shape.positions)


def test_shape_runs_from_zero_to_the_depth() -> None:
    heights = {point[2] for point in ExtrusionPrimitive(EXTRUSION_PROFILE, EXTRUSION_DEPTH).shape().positions}
    assert {0.0, EXTRUSION_DEPTH} == heights


def test_shape_normals_point_outward() -> None:
    shape = ExtrusionPrimitive(EXTRUSION_PROFILE, EXTRUSION_DEPTH).shape()
    assert [True] * len(shape.faces) == faces_pointing_away(shape, (0.5, 0.5, EXTRUSION_DEPTH / 2.0))


def test_shape_is_flat() -> None:
    assert not any(ExtrusionPrimitive(EXTRUSION_PROFILE, EXTRUSION_DEPTH).shape().smooth)
