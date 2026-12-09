import math

import pytest

from propgen.services.geometry.vector_math import Vector3, dot, polygon_normal, subtract
from propgen.services.primitives.tube import TubePrimitive
from tests.constants import TUBE_PATH, TUBE_RADIUS, TUBE_SEGMENTS
from tests.helpers import centre


def tube(path: tuple[Vector3, ...] = TUBE_PATH, capped: bool = True) -> TubePrimitive:
    return TubePrimitive(path, TUBE_RADIUS, TUBE_SEGMENTS, capped)


def test_shape_has_a_closed_ring_at_each_path_point() -> None:
    shape = tube(capped=False).shape()

    for index, point in enumerate(TUBE_PATH):
        ring = shape.positions[index * TUBE_SEGMENTS : (index + 1) * TUBE_SEGMENTS]
        assert [pytest.approx(TUBE_RADIUS)] * TUBE_SEGMENTS == [math.dist(vertex, point) for vertex in ring]
    assert len(TUBE_PATH) * TUBE_SEGMENTS == len(shape.positions)


def test_shape_side_faces_point_away_from_the_path() -> None:
    shape = tube(capped=False).shape()
    outward = []
    for index in range(len(shape.faces)):
        segment = index // TUBE_SEGMENTS
        axis_point = centre((TUBE_PATH[segment], TUBE_PATH[segment + 1]))
        points = shape.face_points(index)
        outward.append(dot(polygon_normal(points), subtract(centre(points), axis_point)) > 0.0)

    assert [True] * ((len(TUBE_PATH) - 1) * TUBE_SEGMENTS) == outward


def test_shape_side_faces_wrap_round_each_ring() -> None:
    shape = tube(capped=False).shape()
    assert (TUBE_SEGMENTS - 1, 0, TUBE_SEGMENTS, 2 * TUBE_SEGMENTS - 1) == shape.faces[TUBE_SEGMENTS - 1]


def test_shape_caps_face_back_at_the_start_and_forward_at_the_end() -> None:
    shape = tube().shape()

    assert pytest.approx((-1.0, 0.0, 0.0)) == polygon_normal(shape.face_points(len(shape.faces) - 2))
    assert dot(polygon_normal(shape.face_points(len(shape.faces) - 1)), (0.0, 1.0, 1.0)) > 0.0


def test_shape_smooths_sides_only() -> None:
    sides = (len(TUBE_PATH) - 1) * TUBE_SEGMENTS
    assert (True,) * sides + (False, False) == tube().shape().smooth


def test_shape_without_caps_has_only_sides() -> None:
    shape = tube(capped=False).shape()
    assert (len(TUBE_PATH) - 1) * TUBE_SEGMENTS == len(shape.faces)
    assert all(shape.smooth) is True


def test_shape_follows_a_vertical_path() -> None:
    shape = tube(((0.0, 0.0, 0.0), (0.0, 0.0, 2.0))).shape()
    assert [pytest.approx(TUBE_RADIUS)] * TUBE_SEGMENTS == [
        math.hypot(point[0], point[1]) for point in shape.positions[:TUBE_SEGMENTS]
    ]
