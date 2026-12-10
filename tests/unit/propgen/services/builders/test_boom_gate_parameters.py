import pytest

from tests.constants import (
    BOOM_GATE_ARM_UNDERSIDE,
    BOOM_GATE_BAND_COUNT,
    BOOM_GATE_CABINET_TOP,
    BOOM_GATE_HINGE_OFFSET,
    BOOM_GATE_HUB_RADIUS,
)
from tests.helpers import boom_gate_parameters


@pytest.mark.parametrize(
    ("arm_length", "band_length", "expected"),
    [(6.0, 0.5, BOOM_GATE_BAND_COUNT), (6.2, 0.5, 13), (0.5, 0.5, 1), (7.0, 2.0, 4)],
)
def test_band_count(arm_length: float, band_length: float, expected: int) -> None:
    assert expected == boom_gate_parameters(arm_length=arm_length, band_length=band_length).band_count


def test_hinge_offset() -> None:
    assert pytest.approx(BOOM_GATE_HINGE_OFFSET) == boom_gate_parameters().hinge_offset


@pytest.mark.parametrize(("housing_size", "arm_thickness", "expected"), [(0.6, 0.1, 0.45), (0.4, 0.2, 0.5)])
def test_hinge_offset_follows_housing_and_arm(housing_size: float, arm_thickness: float, expected: float) -> None:
    assert (
        pytest.approx(expected)
        == boom_gate_parameters(housing_size=housing_size, arm_thickness=arm_thickness).hinge_offset
    )


def test_hub_radius() -> None:
    assert pytest.approx(BOOM_GATE_HUB_RADIUS) == boom_gate_parameters().hub_radius


def test_cabinet_top() -> None:
    assert pytest.approx(BOOM_GATE_CABINET_TOP) == boom_gate_parameters().cabinet_top


def test_arm_underside() -> None:
    assert pytest.approx(BOOM_GATE_ARM_UNDERSIDE) == boom_gate_parameters().arm_underside
