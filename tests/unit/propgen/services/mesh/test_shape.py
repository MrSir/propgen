import pytest_mock

from propgen.services.geometry.placement import Placement
from propgen.services.mesh.shape import Shape

TRIANGLE = Shape(((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)), ((0, 1, 2),), (True,))


def test_triangle_count_splits_polygons() -> None:
    shape = Shape(((0.0, 0.0, 0.0),) * 5, ((0, 1, 2), (0, 1, 2, 3), (0, 1, 2, 3, 4)), (False, False, False))
    assert 6 == shape.triangle_count


def test_placed(mocker: pytest_mock.MockerFixture) -> None:
    placement = mocker.MagicMock(spec=Placement)
    placement.apply.side_effect = lambda point: (point[0] + 10.0, point[1], point[2])

    placed = TRIANGLE.placed(placement)

    assert ((10.0, 0.0, 0.0), (11.0, 0.0, 0.0), (10.0, 1.0, 0.0)) == placed.positions
    assert TRIANGLE.faces == placed.faces
    assert TRIANGLE.smooth == placed.smooth
    assert 3 == placement.apply.call_count


def test_face_points() -> None:
    shape = Shape(((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)), ((2, 0, 1),), (False,))
    assert ((0.0, 1.0, 0.0), (0.0, 0.0, 0.0), (1.0, 0.0, 0.0)) == shape.face_points(0)
