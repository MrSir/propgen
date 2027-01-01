import json
from pathlib import Path

import pytest

from propgen.blender.build_prop_command import create_build_prop_command
from propgen.services.build.build_request import BuildRequest, BuildRequestValidator
from tests.blender.fbx_snapshot import FbxSnapshotTaker
from tests.constants import (
    ASSEMBLY_TWO_PIECES,
    BLENDER_PROPS_FOLDER,
    BOOM_GATE_PIECE_SUMMARIES,
    BOULDER_LOD_RATIOS,
    BOULDER_NAME,
    EXAMPLE_BOOM_GATE_FILE_PATTERN,
    EXAMPLE_CRATE_FILE_NAME,
    EXAMPLE_FENCE_FILE_PATTERN,
    EXAMPLES_FOLDER,
    FENCE_PIECE_SUMMARIES,
    OBSTACLE_BLENDER_CASES,
    OUTPUT_FOLDER,
    PARAMETER_FILE_NAME,
    SIGN_PIECE_SUMMARIES,
)
from tests.helpers import assembly_data, boulder_fields, sign_fields

TEST_CUBE = {
    "format_version": 1,
    "name": "TestCube",
    "parts": [{"primitive": "box", "slot": "Surface", "size": [1.0, 1.0, 1.0], "origin": [0.0, 0.0, 0.5]}],
    "collision": [{"primitive": "box", "size": [1.0, 1.0, 1.0], "origin": [0.0, 0.0, 0.5]}],
}


def build(folder: Path, params: Path) -> tuple[BuildRequest, list[Path]]:
    request = BuildRequestValidator().validate(params, folder / OUTPUT_FOLDER)
    return request, create_build_prop_command().run(request)


@pytest.fixture(scope="session")
def built_test_cube(tmp_path_factory: pytest.TempPathFactory) -> tuple[BuildRequest, list[Path]]:
    folder = tmp_path_factory.mktemp(BLENDER_PROPS_FOLDER)
    params = folder / PARAMETER_FILE_NAME
    params.write_text(json.dumps(TEST_CUBE), encoding="utf-8")
    return build(folder, params)


@pytest.fixture(scope="session")
def built_example_crate(tmp_path_factory: pytest.TempPathFactory) -> tuple[BuildRequest, list[Path]]:
    params = Path(__file__).resolve().parents[2] / EXAMPLES_FOLDER / EXAMPLE_CRATE_FILE_NAME
    return build(tmp_path_factory.mktemp(BLENDER_PROPS_FOLDER), params)


@pytest.fixture(scope="session")
def built_example_boom_gate(tmp_path_factory: pytest.TempPathFactory) -> dict[str, list[Path]]:
    examples = Path(__file__).resolve().parents[2] / EXAMPLES_FOLDER
    return {
        piece: build(
            tmp_path_factory.mktemp(BLENDER_PROPS_FOLDER), examples / EXAMPLE_BOOM_GATE_FILE_PATTERN.format(piece=piece)
        )[1]
        for piece in BOOM_GATE_PIECE_SUMMARIES
    }


@pytest.fixture(scope="session")
def built_example_fence(tmp_path_factory: pytest.TempPathFactory) -> dict[str, list[Path]]:
    examples = Path(__file__).resolve().parents[2] / EXAMPLES_FOLDER
    return {
        piece: build(
            tmp_path_factory.mktemp(BLENDER_PROPS_FOLDER), examples / EXAMPLE_FENCE_FILE_PATTERN.format(piece=piece)
        )[1]
        for piece in FENCE_PIECE_SUMMARIES
    }


@pytest.fixture(scope="session")
def built_signs(tmp_path_factory: pytest.TempPathFactory) -> dict[str, list[Path]]:
    built = {}
    for piece, (name, *_) in SIGN_PIECE_SUMMARIES.items():
        folder = tmp_path_factory.mktemp(BLENDER_PROPS_FOLDER)
        params = folder / PARAMETER_FILE_NAME
        params.write_text(json.dumps({"format_version": 1, "name": name, "builder": sign_fields(piece=piece)}))
        built[piece] = build(folder, params)[1]
    return built


@pytest.fixture(scope="session")
def built_boulder(tmp_path_factory: pytest.TempPathFactory) -> tuple[BuildRequest, list[Path]]:
    folder = tmp_path_factory.mktemp(BLENDER_PROPS_FOLDER)
    params = folder / PARAMETER_FILE_NAME
    data = {"format_version": 1, "name": BOULDER_NAME, "lod_ratios": BOULDER_LOD_RATIOS, "builder": boulder_fields()}
    params.write_text(json.dumps(data), encoding="utf-8")
    return build(folder, params)


@pytest.fixture(scope="session")
def built_obstacles(tmp_path_factory: pytest.TempPathFactory) -> dict[str, list[Path]]:
    built = {}
    for name, fields, _ in OBSTACLE_BLENDER_CASES:
        folder = tmp_path_factory.mktemp(BLENDER_PROPS_FOLDER)
        params = folder / PARAMETER_FILE_NAME
        params.write_text(json.dumps({"format_version": 1, "name": name, "builder": fields}), encoding="utf-8")
        built[name] = build(folder, params)[1]
    return built


@pytest.fixture
def snapshots() -> FbxSnapshotTaker:
    return FbxSnapshotTaker()


@pytest.fixture(scope="session")
def built_assembly(tmp_path_factory: pytest.TempPathFactory) -> tuple[BuildRequest, list[Path]]:
    folder = tmp_path_factory.mktemp(BLENDER_PROPS_FOLDER)
    params = folder / PARAMETER_FILE_NAME
    params.write_text(json.dumps(assembly_data(*ASSEMBLY_TWO_PIECES)), encoding="utf-8")
    return build(folder, params)
