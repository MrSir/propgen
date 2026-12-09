from pathlib import Path

import pytest
import pytest_mock

import propgen.blender
from propgen.constants import BLENDER_BACKGROUND_ARGUMENTS
from propgen.services.build.blender_launcher import (
    BlenderLauncher,
    BlenderLaunchError,
    create_blender_launcher,
    run_command,
)
from propgen.services.build.build_request import BuildRequest
from tests.constants import BUILD_BLENDER_EXECUTABLE, BUILD_ENTRY_SCRIPT, OUTPUT_FOLDER, PARAMETER_FILE_NAME

LAUNCHER = "propgen.services.build.blender_launcher.BlenderLauncher"


@pytest.fixture
def build_request(tmp_path: Path) -> BuildRequest:
    return BuildRequest(params_path=tmp_path / PARAMETER_FILE_NAME, out_dir=tmp_path / OUTPUT_FOLDER)


def test_run_command(mocker: pytest_mock.MockerFixture) -> None:
    run = mocker.patch("propgen.services.build.blender_launcher.subprocess.run")
    run.return_value.returncode = 3
    assert 3 == run_command(["blender", "-b"])
    run.assert_called_once_with(["blender", "-b"], check=False)


def test_launch(build_request: BuildRequest, mocker: pytest_mock.MockerFixture) -> None:
    runner = mocker.MagicMock(return_value=5)
    command = mocker.patch(f"{LAUNCHER}.command", return_value=["blender"])
    blender = Path(BUILD_BLENDER_EXECUTABLE)

    assert 5 == BlenderLauncher(Path(BUILD_ENTRY_SCRIPT), runner).launch(blender, build_request)

    command.assert_called_once_with(blender, build_request)
    runner.assert_called_once_with(["blender"])


def test_launch_rejects_a_missing_blender_path(build_request: BuildRequest, mocker: pytest_mock.MockerFixture) -> None:
    runner = mocker.MagicMock()
    with pytest.raises(BlenderLaunchError, match="Blender executable not set: pass --blender or set BLENDER_PATH"):
        BlenderLauncher(Path(BUILD_ENTRY_SCRIPT), runner).launch(None, build_request)
    runner.assert_not_called()


def test_launch_wraps_a_start_failure(build_request: BuildRequest, mocker: pytest_mock.MockerFixture) -> None:
    runner = mocker.MagicMock(side_effect=FileNotFoundError(2, "No such file"))
    with pytest.raises(BlenderLaunchError, match="cannot start Blender blender: No such file"):
        BlenderLauncher(Path(BUILD_ENTRY_SCRIPT), runner).launch(Path(BUILD_BLENDER_EXECUTABLE), build_request)


def test_command(build_request: BuildRequest) -> None:
    launcher = BlenderLauncher(Path(BUILD_ENTRY_SCRIPT), run_command)

    assert [
        BUILD_BLENDER_EXECUTABLE,
        *BLENDER_BACKGROUND_ARGUMENTS,
        BUILD_ENTRY_SCRIPT,
        "--",
        "--params",
        str(build_request.params_path),
        "--out",
        str(build_request.out_dir),
    ] == launcher.command(Path(BUILD_BLENDER_EXECUTABLE), build_request)


def test_create_blender_launcher(mocker: pytest_mock.MockerFixture) -> None:
    launcher_class = mocker.patch(LAUNCHER)

    assert launcher_class.return_value == create_blender_launcher()

    entry = Path(propgen.blender.__file__).resolve().parent / "entry.py"
    launcher_class.assert_called_once_with(entry, run_command)
    assert entry.is_file() is True
