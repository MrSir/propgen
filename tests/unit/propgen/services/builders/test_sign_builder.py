import pytest

from propgen.services.assembly.prop_assembler import create_prop_assembler
from propgen.services.builders.sign_builder import SignBuilder
from propgen.services.geometry.vector_math import polygon_normal
from propgen.services.mesh.mesh import Mesh
from propgen.services.params.prop_parameters import (
    BoxSpec,
    CylinderSpec,
    ExtrusionSpec,
    PropParameters,
    PropShapes,
)
from tests.constants import SIGN_BEND_SEGMENTS_EXPECTED, SIGN_POST_SEGMENTS_EXPECTED, TOLERANCE
from tests.helpers import sign_parameters

WIDTH = 1.2
HEIGHT = 0.8
THICKNESS = 0.02
BEND = 0.03
POST_HEIGHT = 2.2
POST_RADIUS = 0.04
POST_SPACING = 1.0


def build(piece: str, **overrides: float) -> PropShapes:
    return SignBuilder(sign_parameters(piece=piece, **overrides)).build()


def mesh_of(shapes: PropShapes) -> Mesh:
    return create_prop_assembler().mesh(PropParameters("Sign", (1.0,), shapes.parts, shapes.collision))


def front_faces(mesh: Mesh) -> list[int]:
    return [
        index
        for index, face in enumerate(mesh.faces)
        if polygon_normal(tuple(mesh.vertices[corner] for corner in face))[1] < -TOLERANCE
    ]


def extent(mesh: Mesh, axis: int) -> tuple[float, float]:
    values = [vertex[axis] for vertex in mesh.vertices]
    return min(values), max(values)


@pytest.mark.parametrize("piece", ["board_rectangle", "board_triangle"])
def test_a_board_is_one_face_part_with_fitted_uvs(piece: str) -> None:
    shapes = build(piece)

    assert [("Face", True)] == [(part.slot, part.fit_uv) for part in shapes.parts]
    assert isinstance(shapes.parts[0].primitive, ExtrusionSpec)


def test_the_rectangle_board_is_bottom_centred_and_stands_on_the_ground() -> None:
    mesh = mesh_of(build("board_rectangle"))

    assert pytest.approx((-WIDTH / 2.0, WIDTH / 2.0)) == extent(mesh, 0)
    assert pytest.approx((0.0, HEIGHT)) == extent(mesh, 2)


def test_the_rectangle_board_bends_its_front_towards_minus_y() -> None:
    mesh = mesh_of(build("board_rectangle"))

    assert pytest.approx((-BEND, THICKNESS)) == extent(mesh, 1)


def test_the_rectangle_board_bend_follows_the_profile_segments() -> None:
    profile = build("board_rectangle").parts[0].primitive
    assert isinstance(profile, ExtrusionSpec)

    assert 2 * (SIGN_BEND_SEGMENTS_EXPECTED + 1) == len(profile.profile)
    assert HEIGHT == profile.depth


def test_a_flat_rectangle_board_has_no_bend() -> None:
    mesh = mesh_of(build("board_rectangle", board_bend=0.0))

    assert pytest.approx((0.0, THICKNESS)) == extent(mesh, 1)


def test_the_triangle_board_is_flat_upright_and_bottom_centred() -> None:
    mesh = mesh_of(build("board_triangle"))

    assert pytest.approx((-WIDTH / 2.0, WIDTH / 2.0)) == extent(mesh, 0)
    assert pytest.approx((0.0, HEIGHT)) == extent(mesh, 2)
    assert pytest.approx(THICKNESS) == extent(mesh, 1)[1] - extent(mesh, 1)[0]


@pytest.mark.parametrize("piece", ["board_rectangle", "board_triangle"])
def test_the_front_face_uvs_span_zero_to_one_exactly(piece: str) -> None:
    mesh = mesh_of(build(piece))
    uvs = [corner for index in front_faces(mesh) for corner in mesh.face_uvs[index]]

    assert [] != front_faces(mesh)
    assert pytest.approx((0.0, 1.0), abs=TOLERANCE) == (min(u for u, _ in uvs), max(u for u, _ in uvs))
    assert pytest.approx((0.0, 1.0), abs=TOLERANCE) == (min(v for _, v in uvs), max(v for _, v in uvs))


def test_the_triangle_front_has_its_apex_at_the_top_middle() -> None:
    mesh = mesh_of(build("board_triangle"))
    uvs = {corner for index in front_faces(mesh) for corner in mesh.face_uvs[index]}

    assert {(0.0, 0.0), (1.0, 0.0), (0.5, 1.0)} == {(round(u, 9), round(v, 9)) for u, v in uvs}


@pytest.mark.parametrize("piece", ["board_rectangle", "board_triangle"])
def test_the_board_collision_is_one_box_around_the_board(piece: str) -> None:
    shapes = build(piece)
    box = shapes.collision[0].primitive
    origin = shapes.collision[0].placement.origin

    assert 1 == len(shapes.collision)
    assert isinstance(box, BoxSpec)
    assert pytest.approx((WIDTH, THICKNESS + BEND, HEIGHT)) == box.size
    assert pytest.approx((-BEND, THICKNESS)) == (origin[1] - box.size[1] / 2.0, origin[1] + box.size[1] / 2.0)
    assert pytest.approx((0.0, HEIGHT / 2.0)) == (origin[0], origin[2])


def test_a_single_post_is_one_cylinder_on_the_origin() -> None:
    shapes = build("post_single")

    assert [("Post", (0.0, 0.0, 0.0))] == [(part.slot, part.placement.origin) for part in shapes.parts]
    assert not shapes.parts[0].fit_uv
    assert CylinderSpec(POST_RADIUS, POST_HEIGHT, SIGN_POST_SEGMENTS_EXPECTED) == shapes.parts[0].primitive


def test_a_double_post_places_two_cylinders_a_spacing_apart() -> None:
    shapes = build("post_double")

    assert [(-POST_SPACING / 2.0, 0.0, 0.0), (POST_SPACING / 2.0, 0.0, 0.0)] == [
        part.placement.origin for part in shapes.parts
    ]
    assert ["Post", "Post"] == [part.slot for part in shapes.parts]


@pytest.mark.parametrize("piece", ["post_single", "post_double"])
def test_post_collision_matches_each_post(piece: str) -> None:
    shapes = build(piece)

    assert [part.placement for part in shapes.parts] == [shape.placement for shape in shapes.collision]
    assert [part.primitive for part in shapes.parts] == [shape.primitive for shape in shapes.collision]


def test_a_post_stands_on_the_ground() -> None:
    assert pytest.approx((0.0, POST_HEIGHT)) == extent(mesh_of(build("post_single")), 2)


def test_the_double_post_spacing_follows_the_parameter() -> None:
    mesh = mesh_of(build("post_double", post_spacing=2.0))

    assert pytest.approx((-1.0 - POST_RADIUS, 1.0 + POST_RADIUS), abs=0.01) == extent(mesh, 0)
