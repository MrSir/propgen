import pytest

from propgen.services.primitives.cylinder import CylinderPrimitive
from tests.constants import CYLINDER_HEIGHT, CYLINDER_RADIUS, CYLINDER_SEGMENTS
from tests.helpers import faces_pointing_away


def cylinder() -> CylinderPrimitive:
    return CylinderPrimitive(CYLINDER_RADIUS, CYLINDER_HEIGHT, CYLINDER_SEGMENTS)


def test_shape_has_sides_and_two_caps() -> None:
    shape = cylinder().shape()

    assert CYLINDER_SEGMENTS + 2 == len(shape.faces)
    assert 2 * CYLINDER_SEGMENTS + 2 * (CYLINDER_SEGMENTS - 2) == shape.triangle_count


def test_shape_stands_on_the_origin() -> None:
    heights = [point[2] for point in cylinder().shape().positions]

    assert 0.0 == min(heights)
    assert CYLINDER_HEIGHT == max(heights)


def test_shape_normals_point_outward() -> None:
    shape = cylinder().shape()
    assert [True] * len(shape.faces) == faces_pointing_away(shape, (0.0, 0.0, CYLINDER_HEIGHT / 2.0))


def test_shape_has_smooth_sides_and_flat_caps() -> None:
    assert (True,) * CYLINDER_SEGMENTS + (False, False) == cylinder().shape().smooth


def test_shape_caps_do_not_share_side_vertices() -> None:
    shape = cylinder().shape()
    side_vertices = {index for face in shape.faces[:CYLINDER_SEGMENTS] for index in face}
    cap_vertices = {index for face in shape.faces[CYLINDER_SEGMENTS:] for index in face}

    assert set() == side_vertices & cap_vertices
    assert pytest.approx(CYLINDER_RADIUS) == max(point[0] for point in shape.positions)
