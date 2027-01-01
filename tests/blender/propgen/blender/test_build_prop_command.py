from pathlib import Path

import bpy
import pytest

from propgen.blender.build_prop_command import create_build_prop_command
from propgen.constants import BOULDER_SLOT
from propgen.services.build.build_request import BuildRequest
from tests.blender.fbx_snapshot import FbxSnapshotTaker
from tests.constants import (
    ASSEMBLY_NAME,
    ASSEMBLY_TWO_PIECE_HIGH,
    ASSEMBLY_TWO_PIECE_LOW,
    BLENDER_SIZE_TOLERANCE,
    BOOM_GATE_PIECE_SUMMARIES,
    BOULDER_FIELDS,
    BOULDER_LOD_RATIOS,
    BOULDER_NAME,
    EXAMPLE_CRATE_NAME,
    EXAMPLE_CRATE_SLOTS,
    EXAMPLE_CRATE_TRIANGLES,
    FENCE_PIECE_SUMMARIES,
    OBSTACLE_BLENDER_CASES,
    SIGN_PIECE_SUMMARIES,
    SIGN_RECTANGLE_FACE_COUNT,
    SIGN_RECTANGLE_FRONT_UV_SPAN,
)


def test_run_writes_the_test_cube_with_collision_and_one_slot(
    built_test_cube: tuple[BuildRequest, list[Path]],
    snapshots: FbxSnapshotTaker,
) -> None:
    request, written = built_test_cube
    assert [request.lod_path("TestCube", 0)] == written
    assert written[0].is_file() is True

    meshes = snapshots.meshes(written[0])

    assert ["TestCube", "UCX_TestCube_00"] == sorted(meshes)
    cube, collision = meshes["TestCube"], meshes["UCX_TestCube_00"]
    assert ("Surface",) == cube.slots
    assert () == collision.slots
    assert 12 == cube.triangle_count
    assert 12 == collision.triangle_count
    assert pytest.approx((1.0, 1.0, 1.0), abs=BLENDER_SIZE_TOLERANCE) == cube.dimensions
    assert pytest.approx((1.0, 1.0, 1.0), abs=BLENDER_SIZE_TOLERANCE) == collision.dimensions


def test_run_keeps_one_uv_unit_per_metre(
    built_test_cube: tuple[BuildRequest, list[Path]],
    snapshots: FbxSnapshotTaker,
) -> None:
    spans = snapshots.meshes(built_test_cube[1][0])["TestCube"].uv_spans

    assert [pytest.approx((1.0, 1.0), abs=BLENDER_SIZE_TOLERANCE)] * 6 == list(spans)


def test_run_writes_a_decimated_lod_per_ratio(
    built_example_crate: tuple[BuildRequest, list[Path]],
    snapshots: FbxSnapshotTaker,
) -> None:
    request, written = built_example_crate
    assert [request.lod_path(EXAMPLE_CRATE_NAME, lod) for lod in range(2)] == written

    lod0 = snapshots.meshes(written[0])
    lod1 = snapshots.meshes(written[1])

    assert [EXAMPLE_CRATE_NAME, f"UCX_{EXAMPLE_CRATE_NAME}_00"] == sorted(lod0)
    assert [f"{EXAMPLE_CRATE_NAME}_LOD1"] == sorted(lod1)
    assert EXAMPLE_CRATE_TRIANGLES == lod0[EXAMPLE_CRATE_NAME].triangle_count
    assert lod1[f"{EXAMPLE_CRATE_NAME}_LOD1"].triangle_count < EXAMPLE_CRATE_TRIANGLES
    assert EXAMPLE_CRATE_SLOTS == lod0[EXAMPLE_CRATE_NAME].slots
    assert EXAMPLE_CRATE_SLOTS == lod1[f"{EXAMPLE_CRATE_NAME}_LOD1"].slots
    assert pytest.approx(lod0[EXAMPLE_CRATE_NAME].dimensions, abs=0.05) == lod1[f"{EXAMPLE_CRATE_NAME}_LOD1"].dimensions


def test_run_leaves_the_source_object_without_the_decimate_modifier(
    built_example_crate: tuple[BuildRequest, list[Path]],
) -> None:
    create_build_prop_command().run(built_example_crate[0])

    assert [] == list(bpy.data.objects[EXAMPLE_CRATE_NAME].modifiers)


@pytest.mark.parametrize("piece", sorted(BOOM_GATE_PIECE_SUMMARIES))
def test_run_writes_each_boom_gate_piece_with_its_collision(
    piece: str,
    built_example_boom_gate: dict[str, list[Path]],
    snapshots: FbxSnapshotTaker,
) -> None:
    name, _, triangles, size, collision_count, slots = BOOM_GATE_PIECE_SUMMARIES[piece]
    written = built_example_boom_gate[piece]

    meshes = snapshots.meshes(written[0])

    assert 1 == len(written)
    assert [name, *(f"UCX_{name}_{index:02d}" for index in range(collision_count))] == sorted(meshes)
    assert slots == meshes[name].slots
    assert triangles == meshes[name].triangle_count
    assert pytest.approx(size, abs=BLENDER_SIZE_TOLERANCE) == meshes[name].dimensions


@pytest.mark.parametrize("piece", sorted(SIGN_PIECE_SUMMARIES))
def test_run_writes_each_sign_piece_with_its_collision(
    piece: str,
    built_signs: dict[str, list[Path]],
    snapshots: FbxSnapshotTaker,
) -> None:
    name, triangles, size, collision_count, slots = SIGN_PIECE_SUMMARIES[piece]
    written = built_signs[piece]

    meshes = snapshots.meshes(written[0])

    assert 1 == len(written)
    assert [name, *(f"UCX_{name}_{index:02d}" for index in range(collision_count))] == sorted(meshes)
    assert slots == meshes[name].slots
    assert triangles == meshes[name].triangle_count
    assert pytest.approx(size, abs=BLENDER_SIZE_TOLERANCE) == meshes[name].dimensions


def test_run_fits_the_triangle_board_face_to_the_unit_square(
    built_signs: dict[str, list[Path]],
    snapshots: FbxSnapshotTaker,
) -> None:
    spans = snapshots.meshes(built_signs["board_triangle"][0])["SignBoardTriangle"].uv_spans

    assert pytest.approx((1.0, 1.0), abs=BLENDER_SIZE_TOLERANCE) in list(spans)


def test_run_splits_the_rectangle_board_face_across_the_bend(
    built_signs: dict[str, list[Path]],
    snapshots: FbxSnapshotTaker,
) -> None:
    spans = snapshots.meshes(built_signs["board_rectangle"][0])["SignBoardRectangle"].uv_spans

    matching = [
        span for span in spans if span == pytest.approx(SIGN_RECTANGLE_FRONT_UV_SPAN, abs=BLENDER_SIZE_TOLERANCE)
    ]
    assert SIGN_RECTANGLE_FACE_COUNT == len(matching)


@pytest.mark.parametrize("piece", sorted(FENCE_PIECE_SUMMARIES))
def test_run_writes_each_fence_piece_with_its_collision(
    piece: str,
    built_example_fence: dict[str, list[Path]],
    snapshots: FbxSnapshotTaker,
) -> None:
    name, triangles, size, collision_count, slots = FENCE_PIECE_SUMMARIES[piece]
    written = built_example_fence[piece]

    meshes = snapshots.meshes(written[0])

    assert 1 == len(written)
    assert [name, *(f"UCX_{name}_{index:02d}" for index in range(collision_count))] == sorted(meshes)
    assert slots == meshes[name].slots
    assert triangles == meshes[name].triangle_count
    assert pytest.approx(size, abs=BLENDER_SIZE_TOLERANCE) == meshes[name].dimensions


def test_run_writes_a_boulder_with_its_lods_and_a_convex_hull(
    built_boulder: tuple[BuildRequest, list[Path]],
    snapshots: FbxSnapshotTaker,
) -> None:
    request, written = built_boulder
    assert [request.lod_path(BOULDER_NAME, lod) for lod in range(len(BOULDER_LOD_RATIOS))] == written

    meshes = [snapshots.meshes(path) for path in written]
    names = [BOULDER_NAME, *(f"{BOULDER_NAME}_LOD{lod}" for lod in range(1, len(BOULDER_LOD_RATIOS)))]

    assert [BOULDER_NAME, f"UCX_{BOULDER_NAME}_00"] == sorted(meshes[0])
    assert [[name] for name in names[1:]] == [sorted(level) for level in meshes[1:]]
    counts = [level[name].triangle_count for level, name in zip(meshes, names, strict=True)]
    assert counts[0] > counts[1] > counts[2] > 0
    assert (BOULDER_SLOT,) == meshes[0][BOULDER_NAME].slots
    assert () == meshes[0][f"UCX_{BOULDER_NAME}_00"].slots
    assert meshes[0][f"UCX_{BOULDER_NAME}_00"].triangle_count > 0
    assert pytest.approx(BOULDER_FIELDS["size"], abs=BLENDER_SIZE_TOLERANCE) == max(meshes[0][BOULDER_NAME].dimensions)


def test_run_writes_an_assembly_with_its_bounds_slots_and_no_collision(
    built_assembly: tuple[BuildRequest, list[Path]],
    snapshots: FbxSnapshotTaker,
) -> None:
    request, written = built_assembly
    assert [request.lod_path(ASSEMBLY_NAME, 0)] == written

    meshes = snapshots.meshes(written[0])

    assert [ASSEMBLY_NAME] == sorted(meshes)
    assert ("Paint", "Rust") == meshes[ASSEMBLY_NAME].slots
    size = tuple(high - low for low, high in zip(ASSEMBLY_TWO_PIECE_LOW, ASSEMBLY_TWO_PIECE_HIGH, strict=True))
    assert pytest.approx(size, abs=BLENDER_SIZE_TOLERANCE) == meshes[ASSEMBLY_NAME].dimensions
    assert all(max(span) <= 1.0 + BLENDER_SIZE_TOLERANCE for span in meshes[ASSEMBLY_NAME].uv_spans)


@pytest.mark.parametrize(
    ("name", "fields", "hulls"), OBSTACLE_BLENDER_CASES, ids=[c[0] for c in OBSTACLE_BLENDER_CASES]
)
def test_run_writes_each_obstacle_with_its_hulls(
    name: str,
    fields: dict,
    hulls: int,
    built_obstacles: dict[str, list[Path]],
    snapshots: FbxSnapshotTaker,
) -> None:
    written = built_obstacles[name]

    meshes = snapshots.meshes(written[0])

    assert 1 == len(written)
    assert [name, *(f"UCX_{name}_{index:02d}" for index in range(hulls))] == sorted(meshes)
    assert fields["width"] == pytest.approx(meshes[name].dimensions[1], abs=BLENDER_SIZE_TOLERANCE)
    assert all(meshes[part].triangle_count > 0 for part in meshes)
