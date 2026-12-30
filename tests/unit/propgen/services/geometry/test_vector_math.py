import math
import random
from fractions import Fraction

import pytest

from propgen.services.geometry.vector_math import (
    DegenerateVectorError,
    NonFiniteValueError,
    Vector2,
    Vector3,
    add,
    area_noise,
    area_noise_within,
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
    AREA_NOISE_POINTS,
    AREA_NOISE_SEEDS,
    COLLINEAR_DIRECTION,
    COLLINEAR_LENGTHS,
    COLLINEAR_ORIGINS,
    COLLINEAR_PARAMETERS,
    EXACT_TOLERANCE,
    FACE_NORMAL_TOLERANCE,
    NON_FINITE_FACES,
    NON_FINITE_VALUES,
    PLACED_REACH,
    SMALLEST_FACE_SIDE,
    TILTED_FACE_DEGREES,
)


def exact_signed_area(points: tuple[Vector2, ...]) -> Fraction:
    exact = [(Fraction(x), Fraction(y)) for x, y in points]
    following = exact[1:] + exact[:1]
    return sum((a[0] * b[1] - b[0] * a[1] for a, b in zip(exact, following, strict=True)), Fraction(0)) / 2


def exact_normal(points: tuple[Vector3, ...]) -> Vector3:
    x, y, z = (
        float(exact_signed_area(tuple((point[u], point[v]) for point in points))) for u, v in ((1, 2), (2, 0), (0, 1))
    )
    size = math.hypot(x, y, z)
    return (x / size, y / size, z / size)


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


@pytest.mark.parametrize("origin", COLLINEAR_ORIGINS)
def test_polygon_normal_of_the_smallest_tilted_face_matches_exact_arithmetic(origin: Vector3) -> None:
    side = SMALLEST_FACE_SIDE
    across = side * math.cos(math.radians(TILTED_FACE_DEGREES))
    down = -side * math.sin(math.radians(TILTED_FACE_DEGREES))
    corners = ((0.0, 0.0, 0.0), (across, 0.0, down), (across, side, down), (0.0, side, 0.0))
    points = tuple(add(origin, corner) for corner in corners)

    assert pytest.approx(exact_normal(points), abs=EXACT_TOLERANCE) == polygon_normal(points)


@pytest.mark.parametrize("points", NON_FINITE_FACES, ids=["nan", "inf", "negative_inf", "overflow"])
def test_polygon_normal_rejects_non_finite_areas(points: tuple[Vector3, ...]) -> None:
    with pytest.raises(NonFiniteValueError, match="polygon area must be finite"):
        polygon_normal(points)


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


@pytest.mark.parametrize("origin", COLLINEAR_ORIGINS)
def test_signed_area_of_the_smallest_square_away_from_the_origin(origin: Vector3) -> None:
    x, y = origin[:2]
    side = SMALLEST_FACE_SIDE
    square = ((x, y), (x + side, y), (x + side, y + side), (x, y + side))

    assert pytest.approx(float(exact_signed_area(square)), rel=EXACT_TOLERANCE) == signed_area(square)


@pytest.mark.parametrize("value", NON_FINITE_VALUES)
def test_require_finite_names_the_values_it_rejects(value: float) -> None:
    with pytest.raises(NonFiniteValueError, match="offsets must be finite"):
        require_finite("offsets", 0.0, value)


def test_area_noise_within_grows_with_the_largest_coordinate() -> None:
    assert pytest.approx(PLACED_REACH * area_noise_within(AREA_NOISE_POINTS, 1.0), rel=EXACT_TOLERANCE) == (
        area_noise_within(AREA_NOISE_POINTS, PLACED_REACH)
    )


def test_area_noise_within_the_points_own_reach_is_their_area_noise() -> None:
    assert area_noise(AREA_NOISE_POINTS) == area_noise_within(AREA_NOISE_POINTS, AREA_NOISE_POINTS[-1][1])


def test_area_noise_within_is_zero_for_one_repeated_point() -> None:
    assert 0.0 == area_noise_within((AREA_NOISE_POINTS[1],) * 3, PLACED_REACH)


@pytest.mark.parametrize("seed", AREA_NOISE_SEEDS)
def test_area_noise_within_covers_the_rounding_of_a_flat_outline_once_placed(seed: int) -> None:
    chance = random.Random(seed)
    corner = (chance.uniform(0.9, 0.99) * PLACED_REACH, chance.uniform(0.9, 0.99) * PLACED_REACH)
    placed = tuple((corner[0] + x, corner[1] + y) for x, y in AREA_NOISE_POINTS)

    assert abs(signed_area(placed)) <= area_noise_within(AREA_NOISE_POINTS, PLACED_REACH)
