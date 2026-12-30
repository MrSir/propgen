from pathlib import Path

import pytest

from propgen.services.assembly.prop_assembler import create_prop_assembler
from propgen.services.geometry.vector_math import Vector3, dot, polygon_normal
from propgen.services.mesh.mesh import Mesh
from propgen.services.params.prop_parameter_reader import create_prop_parameter_reader
from tests.constants import (
    ACCEPTED_TUBE_IDS,
    ACCEPTED_TUBES,
    BOULDER_FEW_POINT_FIELDS,
    BOULDER_FEW_POINT_SEEDS,
    BOULDER_SMALL_SIZES,
    EXAMPLE_CRATE_BOUNDS,
    EXAMPLE_CRATE_SLOTS,
    EXAMPLE_CRATE_TRIANGLES,
    EXAMPLE_CRATE_VERTICES,
    FAR_PLACEMENT,
    FAR_SMALLEST_PROFILE,
    RANDOM_TUBE_RADII,
    RANDOM_TUBE_SEEDS,
    RANDOM_TUBE_SEGMENTS,
    SLOT_NAME,
    SMALLEST_PRIMITIVE_ORIGINS,
    SMALLEST_PRIMITIVES,
    TOLERANCE,
    TWO_METRE_FACE_UV_SPAN,
)
from tests.helpers import (
    boulder_fields,
    closed_edge_counts,
    halfway_directions,
    outward_tube_sides,
    prop_data,
    random_tube_path,
    tube_part,
)


def welded_edge_counts(mesh: Mesh) -> set[int]:
    welded = {point: index for index, point in enumerate(dict.fromkeys(mesh.vertices))}
    return closed_edge_counts(tuple(tuple(welded[mesh.vertices[corner]] for corner in face) for face in mesh.faces))


def check_tube(path: tuple[Vector3, ...], radius: float, segments: int) -> None:
    data = prop_data(parts=[tube_part(path, radius, segments)])
    mesh = create_prop_assembler().mesh(create_prop_parameter_reader().read(data))
    side_count = (len(path) - 1) * segments
    sides = [tuple(mesh.vertices[corner] for corner in face) for face in mesh.faces[:side_count]]
    rings = [mesh.vertices[index * segments : (index + 1) * segments] for index in range(len(path))]

    assert {1} == welded_edge_counts(mesh)
    assert [True] * side_count == outward_tube_sides(sides, path, segments)
    assert [pytest.approx(direction, abs=TOLERANCE) for direction in halfway_directions(path)] == [
        polygon_normal(ring) for ring in rings
    ]


def test_mesh_of_the_example_crate(example_crate_path: Path) -> None:
    mesh = create_prop_assembler().mesh(create_prop_parameter_reader().read_file(example_crate_path))

    assert EXAMPLE_CRATE_VERTICES == len(mesh.vertices)
    assert EXAMPLE_CRATE_TRIANGLES == mesh.triangle_count
    assert EXAMPLE_CRATE_SLOTS == mesh.slots
    assert [len(face) for face in mesh.faces] == [len(corners) for corners in mesh.face_uvs]
    assert pytest.approx(EXAMPLE_CRATE_BOUNDS) == tuple(
        max(vertex[axis] for vertex in mesh.vertices) - min(vertex[axis] for vertex in mesh.vertices)
        for axis in range(3)
    )


def test_mesh_projects_uvs_after_placement() -> None:
    data = prop_data(parts=[{"primitive": "box", "slot": "a", "size": [2, 1, 1], "rotation_degrees": [0, 0, 90]}])
    mesh = create_prop_assembler().mesh(create_prop_parameter_reader().read(data))
    top = next(
        index
        for index, face in enumerate(mesh.faces)
        if dot(polygon_normal(tuple(mesh.vertices[corner] for corner in face)), (0.0, 0.0, 1.0)) > 0.5
    )
    us = [uv[0] for uv in mesh.face_uvs[top]]
    vs = [uv[1] for uv in mesh.face_uvs[top]]

    assert pytest.approx((1.0, TWO_METRE_FACE_UV_SPAN)) == (max(us) - min(us), max(vs) - min(vs))


def test_collision_of_the_example_crate(example_crate_path: Path) -> None:
    shapes = create_prop_assembler().collision(create_prop_parameter_reader().read_file(example_crate_path))

    assert 1 == len(shapes)
    assert pytest.approx((1.2, 0.8, 0.9)) == tuple(
        max(point[axis] for point in shapes[0].positions) - min(point[axis] for point in shapes[0].positions)
        for axis in range(3)
    )


@pytest.mark.parametrize("seed", BOULDER_FEW_POINT_SEEDS)
@pytest.mark.parametrize("size", BOULDER_SMALL_SIZES)
def test_mesh_of_a_small_boulder_with_few_points(size: float, seed: int) -> None:
    builder = boulder_fields(**{**BOULDER_FEW_POINT_FIELDS, "size": size, "seed": seed})
    data = {"format_version": 1, "name": "SmallRock", "builder": builder}
    mesh = create_prop_assembler().mesh(create_prop_parameter_reader().read(data))

    assert {1} == closed_edge_counts(mesh.faces)
    assert [len(face) for face in mesh.faces] == [len(corners) for corners in mesh.face_uvs]


@pytest.mark.parametrize("origin", SMALLEST_PRIMITIVE_ORIGINS)
@pytest.mark.parametrize("primitive", SMALLEST_PRIMITIVES, ids=lambda primitive: str(primitive["primitive"]))
def test_mesh_of_the_smallest_primitive(primitive: dict[str, object], origin: tuple[float, float, float]) -> None:
    data = prop_data(parts=[{**primitive, "slot": SLOT_NAME, "origin": list(origin)}])
    mesh = create_prop_assembler().mesh(create_prop_parameter_reader().read(data))

    assert mesh.triangle_count > 0
    assert {1} == welded_edge_counts(mesh)


@pytest.mark.parametrize(("path", "radius", "segments"), ACCEPTED_TUBES, ids=ACCEPTED_TUBE_IDS)
def test_mesh_of_a_bent_tube_is_closed_and_faces_out(path: tuple[Vector3, ...], radius: float, segments: int) -> None:
    check_tube(path, radius, segments)


@pytest.mark.parametrize("radius", RANDOM_TUBE_RADII)
@pytest.mark.parametrize("seed", RANDOM_TUBE_SEEDS)
def test_mesh_of_a_random_tube_is_closed_and_faces_out(seed: int, radius: float) -> None:
    check_tube(random_tube_path(seed, radius), radius, RANDOM_TUBE_SEGMENTS[seed % len(RANDOM_TUBE_SEGMENTS)])


@pytest.mark.parametrize("placement", [{}, FAR_PLACEMENT], ids=["at_the_origin", "far_and_turned"])
def test_mesh_of_the_smallest_square_profile_at_the_position_limit(placement: dict[str, list[float]]) -> None:
    profile = [list(point) for point in FAR_SMALLEST_PROFILE]
    data = prop_data(
        parts=[{"primitive": "extrusion", "slot": SLOT_NAME, "profile": profile, "depth": 0.001, **placement}]
    )
    mesh = create_prop_assembler().mesh(create_prop_parameter_reader().read(data))

    assert {1} == welded_edge_counts(mesh)
    assert [4] * 6 == [len(face) for face in mesh.faces]
