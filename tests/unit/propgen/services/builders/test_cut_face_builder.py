from collections import Counter
from typing import Any

import pytest

from propgen.constants import CUT_FACE_COLUMN_MERGE_DISTANCE
from propgen.services.builders.cut_face_builder import CutFaceBuilder
from propgen.services.builders.cut_face_relief import CutFaceRelief
from propgen.services.geometry.vector_math import Vector3
from propgen.services.params.prop_parameters import BoxSpec, MeshSpec, PropShapes
from tests.constants import CUT_FACE_CORNER_HALF_ANGLE, CUT_FACE_STRAIGHT_COLLISION_COUNT
from tests.helpers import cut_face_parameters

EDGE_TOLERANCE = 1e-6
HEIGHT_TOLERANCE = 0.5
MIN_CORNER_BEND = 2.0


def build(**overrides: Any) -> PropShapes:
    return CutFaceBuilder(cut_face_parameters(**overrides)).build()


def positions(shapes: PropShapes) -> tuple[Vector3, ...]:
    primitive = shapes.parts[0].primitive
    assert isinstance(primitive, MeshSpec)
    return primitive.positions


def test_build_makes_one_rock_part_without_fit_uv() -> None:
    shapes = build()

    assert 1 == len(shapes.parts)
    assert "Rock" == shapes.parts[0].slot
    assert not shapes.parts[0].fit_uv


def test_build_is_identical_for_the_same_seed() -> None:
    assert build(seed=9) == build(seed=9)


def test_build_differs_for_another_seed() -> None:
    assert positions(build(seed=9)) != positions(build(seed=10))


def test_build_is_exactly_one_bench_high() -> None:
    heights = [position[2] for position in positions(build(height=15.0, bedding_spacing=3.0))]

    assert min(heights) == 0.0
    assert max(heights) == pytest.approx(15.0, abs=HEIGHT_TOLERANCE)


def test_build_edges_overlap_by_at_least_the_margin() -> None:
    parameters = cut_face_parameters()

    xs = [position[0] for position in positions(build())]

    assert min(xs) <= -(parameters.width / 2.0 + parameters.edge_margin) + EDGE_TOLERANCE
    assert max(xs) >= parameters.width / 2.0 + parameters.edge_margin - EDGE_TOLERANCE


def test_build_edges_are_ragged() -> None:
    rows: dict[float, list[float]] = {}
    for x, _y, z in positions(build(edge_margin=2.0)):
        rows.setdefault(z, []).append(x)

    assert len({round(min(xs), 6) for xs in rows.values()}) > 1


def test_build_relief_stays_between_the_back_plane_and_depth() -> None:
    parameters = cut_face_parameters()

    ys = [position[1] for position in positions(build()) if position[1] != parameters.skirt_depth]

    assert max(ys) <= EDGE_TOLERANCE
    assert min(ys) >= -parameters.depth - EDGE_TOLERANCE
    assert min(ys) < max(ys)


def test_build_closes_every_edge_of_the_front_with_walls_back_to_the_skirt_depth() -> None:
    shapes = build()
    points = positions(shapes)
    primitive = shapes.parts[0].primitive
    assert isinstance(primitive, MeshSpec)
    uses: Counter[frozenset[int]] = Counter(
        frozenset((face[index - 1], face[index])) for face in primitive.faces for index in range(len(face))
    )

    open_edges = [edge for edge, count in uses.items() if count == 1]

    assert open_edges
    assert all(points[index][1] == cut_face_parameters().skirt_depth for edge in open_edges for index in edge)
    assert max(uses.values()) == 2


@pytest.mark.parametrize(("level", "sign"), [(0.0, -1.0), (9.0, 1.0)])
def test_build_caps_face_down_at_the_bottom_and_up_at_the_top(level: float, sign: float) -> None:
    shapes = build()
    points = positions(shapes)
    primitive = shapes.parts[0].primitive
    assert isinstance(primitive, MeshSpec)

    caps = [face for face in primitive.faces if all(points[index][2] == level for index in face)]

    assert caps
    for face in caps:
        first, second, last = (points[index] for index in (face[0], face[1], face[-1]))
        u = tuple(b - a for a, b in zip(first, second, strict=True))
        v = tuple(b - a for a, b in zip(first, last, strict=True))
        assert sign * (u[0] * v[1] - u[1] * v[0]) > 0.0


def test_build_puts_a_column_at_every_drill_vertex_in_every_row() -> None:
    parameters = cut_face_parameters()
    drill = CutFaceRelief(parameters, 3).drill_vertices
    rows: dict[float, set[float]] = {}
    for x, _y, z in positions(build()):
        rows.setdefault(z, set()).add(round(x, 6))

    inside = [x for x in drill if abs(x) < parameters.width / 2.0]

    assert inside
    for xs in rows.values():
        assert all(min(abs(x - column) for column in xs) < CUT_FACE_COLUMN_MERGE_DISTANCE for x in inside)


def test_build_faces_look_toward_negative_y() -> None:
    shapes = build()
    points = positions(shapes)
    primitive = shapes.parts[0].primitive
    assert isinstance(primitive, MeshSpec)
    total = 0.0
    for face in primitive.faces:
        first, second, last = (points[index] for index in (face[0], face[1], face[-1]))
        u = tuple(b - a for a, b in zip(first, second, strict=True))
        v = tuple(b - a for a, b in zip(first, last, strict=True))
        total += u[2] * v[0] - u[0] * v[2]

    assert total < 0.0


def test_build_faces_index_existing_vertices() -> None:
    shapes = build()
    primitive = shapes.parts[0].primitive
    assert isinstance(primitive, MeshSpec)

    assert all(0 <= index < len(primitive.positions) for face in primitive.faces for index in face)
    assert all(len(face) == 4 for face in primitive.faces)


def test_straight_collision_is_boxes_along_the_wall() -> None:
    parameters = cut_face_parameters()

    boxes = build().collision

    assert CUT_FACE_STRAIGHT_COLLISION_COUNT == len(boxes)
    for box in boxes:
        assert isinstance(box.primitive, BoxSpec)
        assert box.primitive.size[2] == parameters.height
        assert box.placement.origin[2] == parameters.height / 2.0
        assert (0.0, 0.0, 0.0) == box.placement.rotation_degrees
        assert box.primitive.size[1] > 0.0
        assert box.placement.origin[1] < 0.0


def test_straight_collision_covers_the_width_without_gaps() -> None:
    parameters = cut_face_parameters()
    spans = sorted(
        (box.placement.origin[0] - box.primitive.size[0] / 2.0, box.placement.origin[0] + box.primitive.size[0] / 2.0)
        for box in build().collision
        if isinstance(box.primitive, BoxSpec)
    )

    assert spans[0][0] == pytest.approx(-parameters.width / 2.0)
    assert spans[-1][1] == pytest.approx(parameters.width / 2.0)
    assert [first[1] for first in spans[:-1]] == pytest.approx([second[0] for second in spans[1:]])


@pytest.mark.parametrize(("piece", "sign"), [("in_corner", -1.0), ("out_corner", 1.0)])
def test_corner_collision_follows_each_arm(piece: str, sign: float) -> None:
    boxes = build(piece=piece).collision

    for box in boxes:
        expected = sign * CUT_FACE_CORNER_HALF_ANGLE
        assert box.placement.rotation_degrees[2] == pytest.approx(
            expected if box.placement.origin[0] > 0 else -expected
        )


@pytest.mark.parametrize(("piece", "sign"), [("in_corner", -1.0), ("out_corner", 1.0)])
def test_corner_bends_toward_or_away_from_the_viewer(piece: str, sign: float) -> None:
    points = positions(build(piece=piece, fracture=0.0, lean=0.0, drill_spacing=1000.0))
    centre = [y for x, y, _z in points if abs(x) < 0.5]
    edge = [y for x, y, _z in points if abs(x) > 3.0]

    assert sign * (sum(edge) / len(edge) - sum(centre) / len(centre)) > MIN_CORNER_BEND


def test_straight_ignores_the_corner_angle() -> None:
    assert build(corner_degrees=90.0) == build(corner_degrees=30.0)
