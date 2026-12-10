from collections import Counter
from pathlib import Path

import pytest

from propgen.services.assembly.prop_assembler import create_prop_assembler
from propgen.services.geometry.vector_math import Vector3
from propgen.services.mesh.mesh import Mesh
from propgen.services.mesh.shape import Shape
from propgen.services.params.prop_parameter_reader import create_prop_parameter_reader
from propgen.services.primitives.primitive_factory import PrimitiveFactory
from tests.constants import (
    BOOM_GATE_ARM_LENGTH,
    BOOM_GATE_LENGTH_TOLERANCE,
    BOOM_GATE_PIECE_SUMMARIES,
    EXAMPLE_BOOM_GATE_FILE_PATTERN,
    EXAMPLES_FOLDER,
    WELD_DECIMALS,
)
from tests.helpers import faces_pointing_away

PIECES = sorted(BOOM_GATE_PIECE_SUMMARIES)


def example_path(piece: str) -> Path:
    return Path(__file__).resolve().parents[5] / EXAMPLES_FOLDER / EXAMPLE_BOOM_GATE_FILE_PATTERN.format(piece=piece)


def example_mesh(piece: str) -> Mesh:
    return create_prop_assembler().mesh(create_prop_parameter_reader().read_file(example_path(piece)))


def bounds(vertices: tuple[Vector3, ...]) -> tuple[Vector3, Vector3]:
    low = (min(v[0] for v in vertices), min(v[1] for v in vertices), min(v[2] for v in vertices))
    high = (max(v[0] for v in vertices), max(v[1] for v in vertices), max(v[2] for v in vertices))
    return low, high


def welded(vertex: Vector3) -> tuple[float, ...]:
    return tuple(round(component, WELD_DECIMALS) for component in vertex)


@pytest.mark.parametrize("piece", PIECES)
def test_mesh_of_each_example_piece(piece: str) -> None:
    name, vertices, triangles, size, collision_count, slots = BOOM_GATE_PIECE_SUMMARIES[piece]
    parameters = create_prop_parameter_reader().read_file(example_path(piece))
    mesh = create_prop_assembler().mesh(parameters)
    low, high = bounds(mesh.vertices)

    assert name == parameters.name
    assert vertices == len(mesh.vertices)
    assert triangles == mesh.triangle_count
    assert slots == mesh.slots
    assert pytest.approx(size) == tuple(top - bottom for bottom, top in zip(low, high, strict=True))
    assert collision_count == len(parameters.collision)


def test_mesh_of_a_six_metre_arm_is_six_metres_long_with_its_pivot_at_the_origin() -> None:
    low, high = bounds(example_mesh("arm").vertices)

    assert pytest.approx(BOOM_GATE_ARM_LENGTH, abs=BOOM_GATE_LENGTH_TOLERANCE) == high[0] - low[0]
    assert pytest.approx(0.0, abs=BOOM_GATE_LENGTH_TOLERANCE) == low[0]
    assert pytest.approx(0.0) == low[1] + high[1]
    assert pytest.approx(0.0) == low[2] + high[2]


def open_edges(shape: Shape) -> dict[tuple[tuple[float, ...], ...], int]:
    edges = Counter(
        tuple(sorted((welded(shape.positions[face[index]]), welded(shape.positions[face[(index + 1) % len(face)]]))))
        for face in shape.faces
        for index in range(len(face))
    )
    return {edge: count for edge, count in edges.items() if count != 2}


@pytest.mark.parametrize("piece", PIECES)
def test_every_part_has_no_open_edges(piece: str) -> None:
    parts = create_prop_parameter_reader().read_file(example_path(piece)).parts
    shapes = [PrimitiveFactory().shape(part.primitive).placed(part.placement) for part in parts]

    assert [{}] * len(shapes) == [open_edges(shape) for shape in shapes]


@pytest.mark.parametrize("piece", PIECES)
def test_collision_shapes_are_closed_and_face_outwards(piece: str) -> None:
    shapes = create_prop_assembler().collision(create_prop_parameter_reader().read_file(example_path(piece)))

    for shape in shapes:
        low, high = bounds(shape.positions)
        inside = tuple((a + b) / 2.0 for a, b in zip(low, high, strict=True))
        assert all(faces_pointing_away(shape, (inside[0], inside[1], inside[2]))) is True
