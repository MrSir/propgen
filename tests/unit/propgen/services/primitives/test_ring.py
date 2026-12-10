import math

import pytest

from propgen.services.primitives.ring import Ring
from tests.helpers import flat


def test_points_go_round_from_the_first_axis_towards_the_second() -> None:
    points = Ring(4).points((1.0, 1.0, 1.0), 2.0, (1.0, 0.0, 0.0), (0.0, 1.0, 0.0))

    assert pytest.approx(flat([(3.0, 1.0, 1.0), (1.0, 3.0, 1.0), (-1.0, 1.0, 1.0), (1.0, -1.0, 1.0)])) == flat(points)


def test_points_lie_on_the_radius() -> None:
    points = Ring(7).points((0.0, 0.0, 0.0), 0.5, (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))

    assert [pytest.approx(0.5)] * 7 == [math.dist(point, (0.0, 0.0, 0.0)) for point in points]


def test_side_faces_wrap_round() -> None:
    assert ((0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)) == Ring(3).side_faces(0, 3)


@pytest.mark.parametrize(("facing_forward", "expected"), [(True, (6, 7, 8)), (False, (8, 7, 6))])
def test_cap(facing_forward: bool, expected: tuple[int, ...]) -> None:
    assert expected == Ring(3).cap(6, facing_forward)
