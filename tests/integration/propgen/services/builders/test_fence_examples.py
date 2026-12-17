from pathlib import Path

import pytest

from propgen.services.assembly.prop_assembler import create_prop_assembler
from propgen.services.params.prop_parameter_reader import create_prop_parameter_reader
from tests.constants import (
    BLENDER_SIZE_TOLERANCE,
    EXAMPLE_FENCE_FILE_PATTERN,
    EXAMPLES_FOLDER,
    FENCE_PIECE_SUMMARIES,
)


@pytest.mark.parametrize("piece", sorted(FENCE_PIECE_SUMMARIES))
def test_each_example_fence_piece_builds(piece: str) -> None:
    name, triangles, size, collision_count, slots = FENCE_PIECE_SUMMARIES[piece]
    path = Path(__file__).resolve().parents[5] / EXAMPLES_FOLDER / EXAMPLE_FENCE_FILE_PATTERN.format(piece=piece)
    parameters = create_prop_parameter_reader().read_file(path)
    mesh = create_prop_assembler().mesh(parameters)

    assert name == parameters.name
    assert triangles == mesh.triangle_count
    assert slots == mesh.slots
    assert collision_count == len(create_prop_assembler().collision(parameters))
    assert pytest.approx(size, abs=BLENDER_SIZE_TOLERANCE) == tuple(
        max(vertex[axis] for vertex in mesh.vertices) - min(vertex[axis] for vertex in mesh.vertices)
        for axis in range(3)
    )
