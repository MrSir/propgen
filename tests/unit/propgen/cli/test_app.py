from pathlib import Path

import pytest
import pytest_mock
import typer
from typer.testing import CliRunner

from propgen.cli.app import app, fail
from propgen.constants import BLENDER_PATH_ENVIRONMENT_VARIABLE, ERROR_EXIT_CODE
from propgen.services.build.blender_launcher import BlenderLaunchError
from propgen.services.build.build_request import BuildRequestError
from propgen.services.geometry.vector_math import DegenerateVectorError
from propgen.services.params.field_reader import PropParameterError
from tests.constants import CLI_BLENDER_EXECUTABLE, OUTPUT_FOLDER, PARAMETER_FILE_NAME

APP = "propgen.cli.app"


@pytest.fixture
def runner() -> CliRunner:
    return CliRunner()


def test_fail(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(typer.Exit) as exit_info:
        fail(ValueError("broken"))
    assert ERROR_EXIT_CODE == exit_info.value.exit_code
    assert "error: broken\n" == capsys.readouterr().err


def test_build(runner: CliRunner, tmp_path: Path, mocker: pytest_mock.MockerFixture) -> None:
    validator_class = mocker.patch(f"{APP}.BuildRequestValidator")
    create_reader = mocker.patch(f"{APP}.create_prop_parameter_reader")
    create_launcher = mocker.patch(f"{APP}.create_blender_launcher")
    create_launcher.return_value.launch.return_value = 3
    params, out = tmp_path / PARAMETER_FILE_NAME, tmp_path / OUTPUT_FOLDER

    result = runner.invoke(
        app, ["build", "--params", str(params), "--out", str(out), "--blender", CLI_BLENDER_EXECUTABLE]
    )

    assert 3 == result.exit_code
    request = validator_class.return_value.validate.return_value
    validator_class.return_value.validate.assert_called_once_with(params, out)
    create_reader.return_value.read_file.assert_called_once_with(request.params_path)
    create_launcher.return_value.launch.assert_called_once_with(Path(CLI_BLENDER_EXECUTABLE), request)


def test_build_reads_blender_from_environment(
    runner: CliRunner, tmp_path: Path, mocker: pytest_mock.MockerFixture
) -> None:
    validator_class = mocker.patch(f"{APP}.BuildRequestValidator")
    create_reader = mocker.patch(f"{APP}.create_prop_parameter_reader")
    create_launcher = mocker.patch(f"{APP}.create_blender_launcher")
    create_launcher.return_value.launch.return_value = 0

    result = runner.invoke(
        app,
        ["build", "--params", str(tmp_path), "--out", str(tmp_path)],
        env={BLENDER_PATH_ENVIRONMENT_VARIABLE: CLI_BLENDER_EXECUTABLE},
    )

    assert 0 == result.exit_code
    create_reader.return_value.read_file.assert_called_once()
    create_launcher.return_value.launch.assert_called_once_with(
        Path(CLI_BLENDER_EXECUTABLE),
        validator_class.return_value.validate.return_value,
    )


def test_build_passes_none_without_a_blender(
    runner: CliRunner, tmp_path: Path, mocker: pytest_mock.MockerFixture
) -> None:
    validator_class = mocker.patch(f"{APP}.BuildRequestValidator")
    mocker.patch(f"{APP}.create_prop_parameter_reader")
    create_launcher = mocker.patch(f"{APP}.create_blender_launcher")
    create_launcher.return_value.launch.return_value = 0

    runner.invoke(
        app, ["build", "--params", str(tmp_path), "--out", str(tmp_path)], env={BLENDER_PATH_ENVIRONMENT_VARIABLE: ""}
    )

    create_launcher.return_value.launch.assert_called_once_with(
        None, validator_class.return_value.validate.return_value
    )


@pytest.mark.parametrize(
    ("target", "error"),
    [
        ("BuildRequestValidator", BuildRequestError("prop parameter file not found: x")),
        ("create_prop_parameter_reader", PropParameterError("name", "missing")),
        ("create_prop_parameter_reader", OSError("unreadable")),
        ("create_prop_parameter_reader", ValueError("Expecting value")),
        ("create_blender_launcher", BlenderLaunchError("Blender executable not set")),
    ],
)
def test_build_reports_errors(
    target: str,
    error: Exception,
    runner: CliRunner,
    tmp_path: Path,
    mocker: pytest_mock.MockerFixture,
) -> None:
    mocks = {
        name: mocker.patch(f"{APP}.{name}")
        for name in ("BuildRequestValidator", "create_prop_parameter_reader", "create_blender_launcher")
    }
    failing = {
        "BuildRequestValidator": mocks["BuildRequestValidator"].return_value.validate,
        "create_prop_parameter_reader": mocks["create_prop_parameter_reader"].return_value.read_file,
        "create_blender_launcher": mocks["create_blender_launcher"].return_value.launch,
    }[target]
    failing.side_effect = error

    result = runner.invoke(app, ["build", "--params", str(tmp_path), "--out", str(tmp_path)])

    assert ERROR_EXIT_CODE == result.exit_code
    assert f"error: {error}" in result.output


def test_report(runner: CliRunner, tmp_path: Path, mocker: pytest_mock.MockerFixture) -> None:
    create_reader = mocker.patch(f"{APP}.create_prop_parameter_reader")
    create_report = mocker.patch(f"{APP}.create_prop_report")
    create_report.return_value.format.return_value = "Crate: 8 vertices"
    params = tmp_path / PARAMETER_FILE_NAME

    result = runner.invoke(app, ["report", str(params)])

    assert 0 == result.exit_code
    assert "Crate: 8 vertices\n" == result.output
    create_reader.return_value.read_file.assert_called_once_with(params)
    create_report.return_value.format.assert_called_once_with(create_reader.return_value.read_file.return_value)


@pytest.mark.parametrize(
    "error",
    [PropParameterError("name", "missing"), DegenerateVectorError("zero"), OSError("gone"), ValueError("bad json")],
)
def test_report_reports_errors(
    error: Exception, runner: CliRunner, tmp_path: Path, mocker: pytest_mock.MockerFixture
) -> None:
    create_reader = mocker.patch(f"{APP}.create_prop_parameter_reader")
    create_reader.return_value.read_file.side_effect = error

    result = runner.invoke(app, ["report", str(tmp_path)])

    assert ERROR_EXIT_CODE == result.exit_code
    assert f"error: {error}" in result.output
