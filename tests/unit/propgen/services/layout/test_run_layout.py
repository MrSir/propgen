import math

import pytest

from propgen.services.geometry.vector_math import Vector2, Vector3
from propgen.services.layout.run_layout import GroundHeight, Run, RunLayout, SpanTransform
from propgen.services.params.field_reader import PropParameterError
from tests.constants import RUN_PIVOT_HEIGHT, RUN_SPAN_LENGTH, RUN_TOLERANCE, RUN_VARIANTS


def flat_ground(_x: float, _y: float) -> float:
    return 0.0


def rising_ground(x: float, _y: float) -> float:
    return x / 10.0


def uneven_ground(x: float, y: float) -> float:
    return math.sin(x) + 0.3 * y


def layout(*polyline: Vector2, ground: GroundHeight = flat_ground) -> Run:
    return RunLayout(RUN_SPAN_LENGTH, RUN_PIVOT_HEIGHT, RUN_VARIANTS, ground).layout(polyline)


def placed(span: SpanTransform, along: float) -> Vector3:
    pitch, yaw = math.radians(span.pitch_degrees), math.radians(span.yaw_degrees)
    x = along * span.length_scale
    forward = x * math.cos(pitch) - RUN_PIVOT_HEIGHT * math.sin(pitch)
    up = x * math.sin(pitch) + RUN_PIVOT_HEIGHT * math.cos(pitch)
    return (
        span.location[0] + forward * math.cos(yaw),
        span.location[1] + forward * math.sin(yaw),
        span.location[2] + up,
    )


def test_layout_of_a_straight_line() -> None:
    run = layout((0.0, 0.0), (10.0, 0.0))

    assert [(x, 0.0, 0.0) for x in (0.0, 2.5, 5.0, 7.5, 10.0)] == [post.location for post in run.posts]
    assert [(x, 0.0, 0.0) for x in (0.0, 2.5, 5.0, 7.5)] == [span.location for span in run.spans]
    assert pytest.approx([1.0] * 4) == [span.length_scale for span in run.spans]
    assert [0.0] * 4 == [span.pitch_degrees for span in run.spans]


def test_layout_scales_the_last_odd_span() -> None:
    run = layout((0.0, 0.0), (11.0, 0.0))

    assert 6 == len(run.posts)
    assert pytest.approx([1.0] * 4 + [0.4]) == [span.length_scale for span in run.spans]
    assert (11.0, 0.0, 0.0) == run.posts[-1].location


def test_layout_joins_a_short_remainder_to_the_span_before() -> None:
    run = layout((0.0, 0.0), (10.4, 0.0))

    assert 5 == len(run.posts)
    assert pytest.approx([1.0] * 3 + [1.16]) == [span.length_scale for span in run.spans]


def test_layout_gives_a_very_short_line_one_span() -> None:
    run = layout((0.0, 0.0), (0.25, 0.0))

    assert 2 == len(run.posts)
    assert pytest.approx([0.1]) == [span.length_scale for span in run.spans]


@pytest.mark.parametrize(("end", "yaw"), [((0.0, 5.0), 90.0), ((-5.0, 0.0), 180.0), ((3.0, -3.0), -45.0)])
def test_layout_heads_along_the_line(end: Vector2, yaw: float) -> None:
    run = layout((0.0, 0.0), end)

    assert pytest.approx([yaw] * len(run.posts)) == [post.yaw_degrees for post in run.posts]
    assert pytest.approx([yaw] * len(run.spans)) == [span.yaw_degrees for span in run.spans]


def test_layout_puts_one_post_on_a_corner() -> None:
    run = layout((0.0, 0.0), (5.0, 0.0), (5.0, 5.0))

    assert [(0.0, 0.0), (2.5, 0.0), (5.0, 0.0), (5.0, 2.5), (5.0, 5.0)] == [post.location[:2] for post in run.posts]
    assert pytest.approx([0.0, 0.0, 90.0, 90.0]) == [span.yaw_degrees for span in run.spans]


def test_layout_cycles_the_variants_across_corners() -> None:
    run = layout((0.0, 0.0), (5.0, 0.0), (5.0, 5.0))

    assert [0, 1, 2, 0] == [span.variant for span in run.spans]


@pytest.mark.parametrize(("end", "sign"), [(10.0, 1.0), (-10.0, -1.0)])
def test_layout_pitches_spans_with_the_slope(end: float, sign: float) -> None:
    run = layout((0.0, 0.0), (end, 0.0), ground=rising_ground)

    assert pytest.approx([sign * math.degrees(math.atan(0.1))] * 4) == [span.pitch_degrees for span in run.spans]
    assert pytest.approx([math.hypot(1.0, 0.1)] * 4) == [span.length_scale for span in run.spans]


def test_layout_stands_every_post_on_the_ground() -> None:
    run = layout((0.0, 0.0), (6.0, 4.0), (6.0, 11.0), ground=uneven_ground)

    assert [uneven_ground(*post.location[:2]) for post in run.posts] == [post.location[2] for post in run.posts]


def test_layout_spans_join_their_posts_on_uneven_ground() -> None:
    run = layout((0.0, 0.0), (6.0, 4.0), (1.0, 11.0), ground=uneven_ground)

    for span, start, end in zip(run.spans, run.posts, run.posts[1:]):
        for along, post in ((0.0, start), (RUN_SPAN_LENGTH, end)):
            expected = (post.location[0], post.location[1], post.location[2] + RUN_PIVOT_HEIGHT)
            assert pytest.approx(expected, abs=RUN_TOLERANCE) == placed(span, along)


@pytest.mark.parametrize(
    ("span_length", "pivot_height", "variants", "problem"),
    [
        (0.0, 0.8, 1, "span_length"),
        (-2.5, 0.8, 1, "span_length"),
        (float("nan"), 0.8, 1, "span_length"),
        (float("inf"), 0.8, 1, "span_length"),
        (2.5, -0.1, 1, "pivot_height"),
        (2.5, float("nan"), 1, "pivot_height"),
        (2.5, float("inf"), 1, "pivot_height"),
        (2.5, 0.8, 0, "variant_count"),
    ],
)
def test_run_layout_rejects(span_length: float, pivot_height: float, variants: int, problem: str) -> None:
    with pytest.raises(PropParameterError, match=problem):
        RunLayout(span_length, pivot_height, variants, flat_ground)


@pytest.mark.parametrize(
    ("polyline", "problem"),
    [
        ((), "polyline: needs at least 2 points"),
        (((0.0, 0.0),), "polyline: needs at least 2 points"),
        (((0.0, 0.0), (float("nan"), 0.0)), "polyline: points must be finite"),
        (((0.0, 0.0), (0.0, float("inf"))), "polyline: points must be finite"),
        (((0.0, 0.0), (1.0, 0.0), (1.0, 0.0)), r"polyline\[2\]: repeats the point before it"),
    ],
)
def test_layout_rejects(polyline: tuple[Vector2, ...], problem: str) -> None:
    with pytest.raises(PropParameterError, match=problem):
        layout(*polyline)


@pytest.mark.parametrize("height", [float("nan"), float("inf"), float("-inf")])
def test_layout_rejects_a_ground_height_that_is_not_finite(height: float) -> None:
    with pytest.raises(PropParameterError, match="ground_height"):
        layout((0.0, 0.0), (5.0, 0.0), ground=lambda _x, _y: height)
