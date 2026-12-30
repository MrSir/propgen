import json
from pathlib import Path
from typing import Any

import pytest_mock
from typer.testing import CliRunner

from propgen.cli.app import app
from propgen.constants import BLENDER_BACKGROUND_ARGUMENTS, ERROR_EXIT_CODE
from tests.constants import CLI_BLENDER_EXECUTABLE, EXAMPLE_CRATE_NAME, OUTPUT_FOLDER, PARAMETER_FILE_NAME
from tests.helpers import prop_data


def write(tmp_path: Path, data: Any) -> Path:
    path = tmp_path / PARAMETER_FILE_NAME
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def test_report_prints_the_example_crate(example_crate_path: Path) -> None:
    result = CliRunner().invoke(app, ["report", str(example_crate_path)])

    assert 0 == result.exit_code
    assert result.output.startswith(f"{EXAMPLE_CRATE_NAME}: 78 vertices, 84 triangles\n") is True


def test_report_names_the_bad_field(tmp_path: Path) -> None:
    params = write(tmp_path, prop_data(name=""))

    result = CliRunner().invoke(app, ["report", str(params)])

    assert ERROR_EXIT_CODE == result.exit_code
    assert f"error: {params}: name: must not be empty" in result.output


def test_report_rejects_a_tube_that_turns_back(tmp_path: Path) -> None:
    part = {"primitive": "tube", "slot": "a", "path": [[0, 0, 0], [1, 0, 0], [0, 0, 0]], "radius": 0.1}
    params = write(tmp_path, prop_data(parts=[part]))

    result = CliRunner().invoke(app, ["report", str(params)])

    assert ERROR_EXIT_CODE == result.exit_code
    assert f"error: {params}: parts[0].path[1]: turns back too sharply for a tube" in result.output


def test_build_launches_blender_with_the_resolved_paths(tmp_path: Path, mocker: pytest_mock.MockerFixture) -> None:
    run = mocker.patch("propgen.services.build.blender_launcher.subprocess.run")
    run.return_value.returncode = 0
    params = write(tmp_path, prop_data())

    result = CliRunner().invoke(
        app,
        ["build", "--params", str(params), "--out", str(tmp_path / OUTPUT_FOLDER), "--blender", CLI_BLENDER_EXECUTABLE],
    )

    assert 0 == result.exit_code
    command = run.call_args.args[0]
    assert [str(Path(CLI_BLENDER_EXECUTABLE)), *BLENDER_BACKGROUND_ARGUMENTS] == command[
        : len(BLENDER_BACKGROUND_ARGUMENTS) + 1
    ]
    assert ["--", "--params", str(params.resolve()), "--out", str((tmp_path / OUTPUT_FOLDER).resolve())] == command[-5:]


def test_build_stops_before_blender_on_a_bad_file(tmp_path: Path, mocker: pytest_mock.MockerFixture) -> None:
    run = mocker.patch("propgen.services.build.blender_launcher.subprocess.run")

    params = write(tmp_path, prop_data(format_version=2))

    result = CliRunner().invoke(
        app,
        [
            "build",
            "--params",
            str(params),
            "--out",
            str(tmp_path),
            "--blender",
            CLI_BLENDER_EXECUTABLE,
        ],
    )

    assert ERROR_EXIT_CODE == result.exit_code
    assert f"error: {params}: format_version" in result.output
    run.assert_not_called()


def test_build_reports_a_missing_parameter_file(tmp_path: Path, mocker: pytest_mock.MockerFixture) -> None:
    run = mocker.patch("propgen.services.build.blender_launcher.subprocess.run")

    result = CliRunner().invoke(
        app,
        [
            "build",
            "--params",
            str(tmp_path / "missing.json"),
            "--out",
            str(tmp_path),
            "--blender",
            CLI_BLENDER_EXECUTABLE,
        ],
    )

    assert ERROR_EXIT_CODE == result.exit_code
    assert "error: prop parameter file not found" in result.output
    run.assert_not_called()
