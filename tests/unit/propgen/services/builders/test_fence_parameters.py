import pytest

from tests.helpers import fence_parameters


def test_rail_path_bends_from_the_ends_to_the_middle() -> None:
    path = fence_parameters(span_length=2.0, end_overlap=0.06, sag=0.04, lean=-0.08).rail_path(1.0)

    assert [
        pytest.approx((-0.06, 0.0, 1.0)),
        pytest.approx((0.5, -0.06, 0.97)),
        pytest.approx((1.0, -0.08, 0.96)),
        pytest.approx((1.5, -0.06, 0.97)),
        pytest.approx((2.06, 0.0, 1.0)),
    ] == list(path)


def test_rail_path_is_straight_without_sag_and_lean() -> None:
    path = fence_parameters(sag=0.0, lean=0.0).rail_path(0.5)

    assert [(0.0, 0.5)] * len(path) == [point[1:] for point in path]
