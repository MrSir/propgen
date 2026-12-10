from pathlib import Path
from unittest.mock import MagicMock

import pytest
import pytest_mock

from propgen.blender.build_prop_command import BuildPropCommand, create_build_prop_command
from propgen.blender.fbx_exporter import FbxExporter
from propgen.blender.lod_maker import LodMaker
from propgen.blender.mesh_object_builder import MeshObjectBuilder
from propgen.blender.scene_reset import SceneReset
from propgen.services.assembly.prop_assembler import PropAssembler
from propgen.services.build.build_request import BuildRequest
from propgen.services.geometry.placement import Placement
from propgen.services.params.prop_parameter_reader import PropParameterReader
from propgen.services.params.prop_parameters import BoxSpec, PartParameters, PropParameters
from tests.constants import OUTPUT_FOLDER, PARAMETER_FILE_NAME, PROP_NAME, SLOT_NAME

COMMAND = "propgen.blender.build_prop_command"


def parameters(lod_ratios: tuple[float, ...]) -> PropParameters:
    return PropParameters(
        name=PROP_NAME,
        lod_ratios=lod_ratios,
        parts=(PartParameters(BoxSpec((1.0, 1.0, 1.0)), Placement(), SLOT_NAME),),
        collision=(),
    )


@pytest.fixture
def collaborators(mocker: pytest_mock.MockerFixture) -> dict[str, MagicMock]:
    return {
        "scene": mocker.MagicMock(spec=SceneReset),
        "reader": mocker.MagicMock(spec=PropParameterReader),
        "assembler": mocker.MagicMock(spec=PropAssembler),
        "builder": mocker.MagicMock(spec=MeshObjectBuilder),
        "lods": mocker.MagicMock(spec=LodMaker),
        "exporter": mocker.MagicMock(spec=FbxExporter),
    }


def command(collaborators: dict[str, MagicMock]) -> BuildPropCommand:
    return BuildPropCommand(**collaborators)


def test_run_exports_lod0_with_its_collision(
    collaborators: dict[str, MagicMock], tmp_path: Path, mocker: pytest_mock.MockerFixture
) -> None:
    request = BuildRequest(tmp_path / PARAMETER_FILE_NAME, tmp_path / OUTPUT_FOLDER)
    collaborators["reader"].read_file.return_value = parameters((1.0,))
    collaborators["assembler"].collision.return_value = ("shape a", "shape b")
    collaborators["builder"].build_collision.side_effect = ["ucx 0", "ucx 1"]
    collaborators["exporter"].export.side_effect = lambda _objects, path: path
    collection = collaborators["scene"].reset.return_value

    assert [request.lod_path(PROP_NAME, 0)] == command(collaborators).run(request)

    collaborators["reader"].read_file.assert_called_once_with(request.params_path)
    collaborators["builder"].build.assert_called_once_with(
        PROP_NAME, collection, collaborators["assembler"].mesh.return_value
    )
    assert [
        mocker.call(f"UCX_{PROP_NAME}_00", collection, "shape a"),
        mocker.call(f"UCX_{PROP_NAME}_01", collection, "shape b"),
    ] == collaborators["builder"].build_collision.call_args_list
    collaborators["exporter"].export.assert_called_once_with(
        [collaborators["builder"].build.return_value, "ucx 0", "ucx 1"],
        request.lod_path(PROP_NAME, 0),
    )
    collaborators["lods"].make.assert_not_called()


def test_run_resets_the_scene_after_reading(
    collaborators: dict[str, MagicMock], tmp_path: Path, mocker: pytest_mock.MockerFixture
) -> None:
    order = mocker.MagicMock()
    order.attach_mock(collaborators["reader"].read_file, "read_file")
    order.attach_mock(collaborators["scene"].reset, "reset")
    collaborators["reader"].read_file.return_value = parameters((1.0,))
    collaborators["assembler"].collision.return_value = ()

    command(collaborators).run(BuildRequest(tmp_path / PARAMETER_FILE_NAME, tmp_path))

    assert ["read_file", "reset"] == [call[0] for call in order.mock_calls]


def test_run_exports_each_further_lod_alone(
    collaborators: dict[str, MagicMock], tmp_path: Path, mocker: pytest_mock.MockerFixture
) -> None:
    request = BuildRequest(tmp_path / PARAMETER_FILE_NAME, tmp_path)
    collaborators["reader"].read_file.return_value = parameters((1.0, 0.5, 0.25))
    collaborators["assembler"].collision.return_value = ()
    collaborators["lods"].make.side_effect = ["lod 1", "lod 2"]
    collaborators["exporter"].export.side_effect = lambda _objects, path: path
    base = collaborators["builder"].build.return_value
    collection = collaborators["scene"].reset.return_value

    written = command(collaborators).run(request)

    assert [request.lod_path(PROP_NAME, lod) for lod in range(3)] == written
    assert [
        mocker.call(base, f"{PROP_NAME}_LOD1", 0.5, collection),
        mocker.call(base, f"{PROP_NAME}_LOD2", 0.25, collection),
    ] == collaborators["lods"].make.call_args_list
    assert [
        mocker.call([base], request.lod_path(PROP_NAME, 0)),
        mocker.call(["lod 1"], request.lod_path(PROP_NAME, 1)),
        mocker.call(["lod 2"], request.lod_path(PROP_NAME, 2)),
    ] == collaborators["exporter"].export.call_args_list


def test_create_build_prop_command(mocker: pytest_mock.MockerFixture) -> None:
    command_class = mocker.patch(f"{COMMAND}.BuildPropCommand")
    factories = {
        name: mocker.patch(f"{COMMAND}.{name}")
        for name in (
            "create_scene_reset",
            "create_prop_assembler",
            "create_mesh_object_builder",
            "create_lod_maker",
            "create_fbx_exporter",
        )
    }
    create_reader = mocker.patch(f"{COMMAND}.create_prop_parameter_reader")

    assert command_class.return_value == create_build_prop_command()

    command_class.assert_called_once_with(
        factories["create_scene_reset"].return_value,
        create_reader.return_value,
        factories["create_prop_assembler"].return_value,
        factories["create_mesh_object_builder"].return_value,
        factories["create_lod_maker"].return_value,
        factories["create_fbx_exporter"].return_value,
    )
