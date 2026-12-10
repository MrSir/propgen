import pytest

from propgen.services.geometry.placement import Placement
from propgen.services.geometry.vector_math import Vector3
from tests.constants import PLACEMENT_ORIGIN


def test_apply_without_rotation_translates() -> None:
    assert (2.0, 2.0, 3.0) == Placement(origin=PLACEMENT_ORIGIN).apply((1.0, 0.0, 0.0))


def test_apply_defaults_to_identity() -> None:
    assert (1.0, -2.0, 3.0) == Placement().apply((1.0, -2.0, 3.0))


@pytest.mark.parametrize(
    ("rotation", "point", "expected"),
    [
        ((90.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)),
        ((0.0, 90.0, 0.0), (0.0, 0.0, 1.0), (1.0, 0.0, 0.0)),
        ((0.0, 0.0, 90.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)),
        ((90.0, 0.0, 90.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)),
        ((90.0, 90.0, 0.0), (0.0, 1.0, 0.0), (1.0, 0.0, 0.0)),
    ],
)
def test_apply_rotates_x_then_y_then_z(rotation: Vector3, point: Vector3, expected: Vector3) -> None:
    assert pytest.approx(expected, abs=1e-12) == Placement(rotation_degrees=rotation).apply(point)


def test_apply_rotates_before_translating() -> None:
    placement = Placement(origin=PLACEMENT_ORIGIN, rotation_degrees=(0.0, 0.0, 90.0))

    assert pytest.approx((1.0, 3.0, 3.0)) == placement.apply((1.0, 0.0, 0.0))
