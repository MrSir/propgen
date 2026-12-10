import json
from pathlib import Path

import pytest

from propgen.blender.build_prop_command import create_build_prop_command
from propgen.services.build.build_request import BuildRequest, BuildRequestValidator
from tests.blender.fbx_snapshot import FbxSnapshotTaker
from tests.constants import (
    BLENDER_PROPS_FOLDER,
    BOOM_GATE_PIECE_SUMMARIES,
    EXAMPLE_BOOM_GATE_FILE_PATTERN,
    EXAMPLE_CRATE_FILE_NAME,
    EXAMPLES_FOLDER,
    OUTPUT_FOLDER,
    PARAMETER_FILE_NAME,
)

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


@pytest.fixture
def snapshots() -> FbxSnapshotTaker:
    return FbxSnapshotTaker()
