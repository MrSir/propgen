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
from tests.constants import (
    COLLINEAR_DIRECTION,
    COLLINEAR_LENGTHS,
    COLLINEAR_ORIGINS,
    COLLINEAR_PARAMETERS,
    FACE_NORMAL_TOLERANCE,
    NON_FINITE_VALUES,
    SMALLEST_FACE_SIDE,
)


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


def test_polygon_normal_rejects_no_points_as_degenerate() -> None:
    with pytest.raises(DegenerateVectorError):
        polygon_normal(())


@pytest.mark.parametrize("span", COLLINEAR_LENGTHS)
@pytest.mark.parametrize("origin", COLLINEAR_ORIGINS)
def test_polygon_normal_rejects_collinear_points_away_from_the_origin(origin: Vector3, span: float) -> None:
    points = tuple(add(origin, scale(COLLINEAR_DIRECTION, span * along)) for along in COLLINEAR_PARAMETERS)

    with pytest.raises(DegenerateVectorError):
        polygon_normal(points)


@pytest.mark.parametrize("origin", COLLINEAR_ORIGINS)
def test_polygon_normal_of_the_smallest_face_away_from_the_origin(origin: Vector3) -> None:
    side = SMALLEST_FACE_SIDE
    corners = ((0.0, 0.0, 0.0), (side, 0.0, 0.0), (side, side, 0.0), (0.0, side, 0.0))

    normal = polygon_normal(tuple(add(origin, corner) for corner in corners))

    assert pytest.approx((0.0, 0.0, 1.0), abs=FACE_NORMAL_TOLERANCE) == normal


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
