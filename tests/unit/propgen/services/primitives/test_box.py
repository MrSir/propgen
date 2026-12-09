import pytest

from propgen.services.primitives.box import BoxPrimitive
from tests.constants import BOX_CORNERS, BOX_FACE_COUNT, BOX_SIZE, BOX_TRIANGLES
from tests.helpers import faces_pointing_away


def test_shape_has_eight_corners_and_six_quads() -> None:
    shape = BoxPrimitive(BOX_SIZE).shape()

    assert BOX_CORNERS == len(set(shape.positions))
    assert BOX_FACE_COUNT == len(shape.faces)
    assert all(4 == len(face) for face in shape.faces)
    assert BOX_TRIANGLES == shape.triangle_count


def test_shape_corners_span_the_size_around_the_origin() -> None:
    shape = BoxPrimitive(BOX_SIZE).shape()

    for axis, size in enumerate(BOX_SIZE):
        assert pytest.approx(-size / 2.0) == min(point[axis] for point in shape.positions)
        assert pytest.approx(size / 2.0) == max(point[axis] for point in shape.positions)


def test_shape_normals_point_outward() -> None:
    assert [True] * BOX_FACE_COUNT == faces_pointing_away(BoxPrimitive(BOX_SIZE).shape(), (0.0, 0.0, 0.0))


def test_shape_is_flat() -> None:
    assert (False,) * BOX_FACE_COUNT == BoxPrimitive(BOX_SIZE).shape().smooth
