import math

import pytest

from propgen.services.geometry.vector_math import (
    DegenerateVectorError,
    NonFiniteValueError,
    Vector2,
    Vector3,
    add,
    as_vector3,
    cross,
    dot,
    length,
    normalize,
    polygon_normal,
    require_finite,
    scale,
    signed_area,
    subtract,
)
from tests.constants import NON_FINITE_VALUES


def test_add() -> None:
    assert (5.0, 7.0, 9.0) == add((1.0, 2.0, 3.0), (4.0, 5.0, 6.0))


def test_subtract() -> None:
    assert (-3.0, -3.0, -3.0) == subtract((1.0, 2.0, 3.0), (4.0, 5.0, 6.0))


def test_scale() -> None:
    assert (2.0, -4.0, 6.0) == scale((1.0, -2.0, 3.0), 2.0)


def test_dot() -> None:
    assert 32.0 == dot((1.0, 2.0, 3.0), (4.0, 5.0, 6.0))


def test_cross() -> None:
    assert (0.0, 0.0, 1.0) == cross((1.0, 0.0, 0.0), (0.0, 1.0, 0.0))


def test_length() -> None:
    assert 13.0 == length((3.0, 4.0, 12.0))


def test_normalize() -> None:
    assert pytest.approx((0.6, 0.0, 0.8)) == normalize((3.0, 0.0, 4.0))


def test_normalize_rejects_a_zero_vector() -> None:
    with pytest.raises(DegenerateVectorError, match="zero-length"):
        normalize((0.0, 0.0, 0.0))


@pytest.mark.parametrize(
    ("points", "expected"),
    [
        (((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (1.0, 1.0, 0.0), (0.0, 1.0, 0.0)), (0.0, 0.0, 1.0)),
        (((0.0, 0.0, 0.0), (0.0, 1.0, 0.0), (1.0, 1.0, 0.0), (1.0, 0.0, 0.0)), (0.0, 0.0, -1.0)),
        (((0.0, 0.0, 2.0), (0.0, 3.0, 2.0), (0.0, 3.0, 5.0)), (1.0, 0.0, 0.0)),
    ],
)
def test_polygon_normal(points: tuple[Vector3, ...], expected: Vector3) -> None:
    assert pytest.approx(expected) == polygon_normal(points)


def test_polygon_normal_rejects_collinear_points() -> None:
    with pytest.raises(DegenerateVectorError):
        polygon_normal(((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (2.0, 0.0, 0.0)))


@pytest.mark.parametrize(
    ("points", "expected"),
    [
        (((0.0, 0.0), (2.0, 0.0), (2.0, 1.0), (0.0, 1.0)), 2.0),
        (((0.0, 0.0), (0.0, 1.0), (2.0, 1.0), (2.0, 0.0)), -2.0),
        (((0.0, 0.0), (1.0, 0.0), (2.0, 0.0)), 0.0),
    ],
)
def test_signed_area(points: tuple[Vector2, ...], expected: float) -> None:
    assert math.isclose(expected, signed_area(points))


def test_as_vector3() -> None:
    assert (1.0, 2.0, 3.0) == as_vector3((1.0, 2.0, 3.0))


@pytest.mark.parametrize("value", NON_FINITE_VALUES)
def test_require_finite_names_the_values_it_rejects(value: float) -> None:
    with pytest.raises(NonFiniteValueError, match="offsets must be finite"):
        require_finite("offsets", 0.0, value)
