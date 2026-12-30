import pytest

from propgen.services.geometry.vector_math import Vector3, cross, dot, length
from propgen.services.primitives.tube_path import TubePath
from tests.constants import (
    ACCEPTED_TUBE_IDS,
    ACCEPTED_TUBES,
    ACCEPTED_TURN_DEGREES,
    BRACKET_PATH,
    FOLDED_TUBES,
    INWARD_SIDE_PATH,
    RANDOM_TUBE_RADII,
    RANDOM_TUBE_SEEDS,
    REJECTED_TURN_DEGREES,
    RIGHT_ANGLE_FOLDING_RADIUS,
    RIGHT_ANGLE_LARGEST_RADIUS,
    RIGHT_ANGLE_PATH,
    SLANTED_STRAIGHT_PATH,
    SQUARE_TUBE_SEGMENTS,
    TOLERANCE,
    UNEVEN_CORNER_PATH,
    WIDE_SHARP_PATH,
)
from tests.helpers import halfway_directions, random_tube_path, turned_path


@pytest.mark.parametrize("degrees", ACCEPTED_TURN_DEGREES)
def test_sharp_turn_accepts(degrees: float) -> None:
    assert TubePath(turned_path(degrees)).sharp_turn() is None


@pytest.mark.parametrize("degrees", REJECTED_TURN_DEGREES)
def test_sharp_turn_finds_the_point_that_turns_back(degrees: float) -> None:
    assert 1 == TubePath(turned_path(degrees)).sharp_turn()


def test_sharp_turn_finds_a_later_point() -> None:
    assert 3 == TubePath((*BRACKET_PATH, BRACKET_PATH[2])).sharp_turn()


def test_sharp_turn_of_a_single_segment() -> None:
    assert TubePath(BRACKET_PATH[:2]).sharp_turn() is None


@pytest.mark.parametrize(("path", "radius", "segments"), ACCEPTED_TUBES, ids=ACCEPTED_TUBE_IDS)
def test_folds_accepts(path: tuple[Vector3, ...], radius: float, segments: int) -> None:
    assert TubePath(path).folds(radius, segments) is False


@pytest.mark.parametrize(("path", "radius", "segments"), FOLDED_TUBES, ids=["short_edge", "inward_side"])
def test_folds_finds(path: tuple[Vector3, ...], radius: float, segments: int) -> None:
    assert TubePath(path).folds(radius, segments) is True


@pytest.mark.parametrize(("radius", "folds"), [(RIGHT_ANGLE_LARGEST_RADIUS, False), (RIGHT_ANGLE_FOLDING_RADIUS, True)])
def test_folds_once_the_inner_edge_of_a_right_angle_is_used_up(radius: float, folds: bool) -> None:
    assert folds is TubePath(RIGHT_ANGLE_PATH).folds(radius, SQUARE_TUBE_SEGMENTS)


@pytest.mark.parametrize(
    "path",
    [
        BRACKET_PATH,
        UNEVEN_CORNER_PATH,
        WIDE_SHARP_PATH,
        INWARD_SIDE_PATH,
        SLANTED_STRAIGHT_PATH,
        *(random_tube_path(seed, RANDOM_TUBE_RADII[1]) for seed in RANDOM_TUBE_SEEDS),
    ],
)
def test_frames_are_square_and_halfway_between_the_segments(path: tuple[Vector3, ...]) -> None:
    frames = TubePath(path).frames()

    assert [pytest.approx(direction, abs=TOLERANCE) for direction in halfway_directions(path)] == [
        cross(frame.first_axis, frame.second_axis) for frame in frames
    ]
    assert [pytest.approx((1.0, 1.0, 0.0), abs=TOLERANCE)] * len(path) == [
        (length(frame.first_axis), length(frame.second_axis), dot(frame.first_axis, frame.second_axis))
        for frame in frames
    ]


def test_frames_do_not_twist_along_a_straight_path() -> None:
    first, *others = TubePath(SLANTED_STRAIGHT_PATH).frames()

    assert [pytest.approx(first.first_axis, abs=TOLERANCE)] * len(others) == [frame.first_axis for frame in others]


def test_frames_keep_the_axis_square_to_a_flat_path() -> None:
    frames = TubePath(RIGHT_ANGLE_PATH).frames()

    assert [pytest.approx((0.0, 0.0, 1.0), abs=TOLERANCE)] * len(frames) == [frame.second_axis for frame in frames]
