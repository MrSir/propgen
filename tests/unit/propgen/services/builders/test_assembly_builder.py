import random
from typing import Any

import pytest

from propgen.services.assembly.prop_assembler import create_prop_assembler
from propgen.services.mesh.mesh import Mesh
from propgen.services.params.prop_parameter_reader import create_prop_parameter_reader
from tests.constants import (
    ASSEMBLY_BEVEL_RATIOS,
    ASSEMBLY_BOUNDS_TOLERANCE,
    ASSEMBLY_BOX_TRIANGLES,
    ASSEMBLY_CHAMFERED_BOX_TRIANGLES,
    ASSEMBLY_CHAMFERED_BOX_VERTICES,
    ASSEMBLY_RANDOM_SEEDS,
    ASSEMBLY_SEGMENTS,
    ASSEMBLY_SIZES,
    BOX_CORNERS,
)
from tests.helpers import assembly_data, box_piece, cylinder_piece, mesh_bounds, mesh_problems

BOX_SIZES = [(x, y, z) for x in ASSEMBLY_SIZES for y in ASSEMBLY_SIZES for z in ASSEMBLY_SIZES]
CYLINDER_SIZES = [(diameter, height) for diameter in ASSEMBLY_SIZES for height in ASSEMBLY_SIZES]


def mesh_of(*pieces: dict[str, Any]) -> Mesh:
    return create_prop_assembler().mesh(create_prop_parameter_reader().read(assembly_data(*pieces)))


def extent(mesh: Mesh) -> list[float]:
    low, high = mesh_bounds(mesh)
    return [high[axis] - low[axis] for axis in range(3)]


@pytest.mark.parametrize("ratio", ASSEMBLY_BEVEL_RATIOS)
@pytest.mark.parametrize("size", BOX_SIZES, ids=str)
def test_a_box_is_closed_outward_and_keeps_its_size(size: tuple[float, float, float], ratio: float) -> None:
    mesh = mesh_of(box_piece(size=list(size), bevel=ratio * min(size) / 2.0))

    assert [] == mesh_problems(mesh, (0.0, 0.0, 0.0))
    assert pytest.approx(size, abs=ASSEMBLY_BOUNDS_TOLERANCE) == extent(mesh)


@pytest.mark.parametrize("ratio", ASSEMBLY_BEVEL_RATIOS)
@pytest.mark.parametrize("segments", ASSEMBLY_SEGMENTS)
@pytest.mark.parametrize(("diameter", "height"), CYLINDER_SIZES)
def test_a_cylinder_is_closed_outward_and_keeps_its_height(
    diameter: float, height: float, segments: int, ratio: float
) -> None:
    bevel = ratio * min(diameter, height) / 2.0
    mesh = mesh_of(cylinder_piece(size=[diameter, diameter, height], segments=segments, bevel=bevel))
    width, depth, tall = extent(mesh)

    assert [] == mesh_problems(mesh, (0.0, 0.0, 0.0))
    assert pytest.approx(height, abs=ASSEMBLY_BOUNDS_TOLERANCE) == tall
    assert width <= diameter + ASSEMBLY_BOUNDS_TOLERANCE
    assert depth <= diameter + ASSEMBLY_BOUNDS_TOLERANCE


@pytest.mark.parametrize("seed", ASSEMBLY_RANDOM_SEEDS)
def test_a_random_placed_piece_is_closed_outward_and_the_same_every_time(seed: int) -> None:
    chance = random.Random(seed)
    size = [chance.uniform(0.002, 5.0) for _ in range(3)]
    position = [chance.uniform(-1000.0, 1000.0) for _ in range(3)]
    extra: dict[str, Any] = {
        "position": position,
        "rotation_degrees": [chance.uniform(-360.0, 360.0) for _ in range(3)],
        "bevel": chance.uniform(0.0, min(size) / 2.0),
    }
    if seed % 2:
        piece = cylinder_piece(size=[size[0], size[0], size[2]], segments=chance.randint(3, 64))
        extra["bevel"] = chance.uniform(0.0, min(size[0], size[2]) / 2.0)
    else:
        piece = box_piece(size=size)

    mesh = mesh_of({**piece, **extra})

    assert [] == mesh_problems(mesh, (position[0], position[1], position[2]))
    assert mesh == mesh_of({**piece, **extra})


def test_a_box_without_a_bevel_has_eight_corners_and_twelve_triangles() -> None:
    mesh = mesh_of(box_piece())

    assert (BOX_CORNERS, ASSEMBLY_BOX_TRIANGLES) == (len(mesh.vertices), mesh.triangle_count)
    assert not any(mesh.smooth)


def test_a_bevel_chamfers_every_edge_of_a_box() -> None:
    mesh = mesh_of(box_piece(bevel=0.01))

    assert (ASSEMBLY_CHAMFERED_BOX_VERTICES, ASSEMBLY_CHAMFERED_BOX_TRIANGLES) == (
        len(mesh.vertices),
        mesh.triangle_count,
    )
    assert pytest.approx(0.19) == max(x for x, _, z in mesh.vertices if z == pytest.approx(0.05))


@pytest.mark.parametrize(("bevel", "bands"), [(0.0, 1), (0.02, 3)])
def test_a_cylinder_is_smooth_round_its_side_only(bevel: float, bands: int) -> None:
    segments = 8
    mesh = mesh_of(cylinder_piece(segments=segments, bevel=bevel))

    assert bands * segments + 2 == len(mesh.faces)
    assert segments == sum(mesh.smooth)
    smooth = [face for face, is_smooth in zip(mesh.faces, mesh.smooth, strict=True) if is_smooth]
    assert all(len({mesh.vertices[corner][2] for corner in face}) == 2 for face in smooth)


def test_each_piece_keeps_its_slot() -> None:
    mesh = mesh_of(box_piece(), cylinder_piece(), box_piece())

    assert ("Paint", "Rust") == mesh.slots
    assert {0, 1} == set(mesh.face_slots)


def test_an_assembly_has_no_collision() -> None:
    parameters = create_prop_parameter_reader().read(assembly_data(box_piece()))

    assert () == create_prop_assembler().collision(parameters)


def test_the_largest_assembly_builds() -> None:
    mesh = mesh_of(*[box_piece(bevel=0.01)] * 200)

    assert 200 * ASSEMBLY_CHAMFERED_BOX_TRIANGLES == mesh.triangle_count
