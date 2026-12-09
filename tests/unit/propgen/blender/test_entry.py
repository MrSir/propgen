import runpy
import sys
from pathlib import Path

import pytest
import pytest_mock

import propgen.blender.entry
from propgen.blender.entry import build, main, parse_request, script_arguments
from propgen.services.build.build_request import BuildRequestError
from propgen.services.geometry.vector_math import DegenerateVectorError
from propgen.services.params.field_reader import PropParameterError
from tests.constants import OUTPUT_FOLDER, PARAMETER_FILE_NAME

ENTRY = "propgen.blender.entry"


@pytest.mark.parametrize(
    ("argv", "expected"),
    [
        (["blender", "-b", "--python", "entry.py"], []),
        (["blender", "--python", "entry.py", "--"], []),
        (["blender", "--python", "entry.py", "--", "--out", "x"], ["--out", "x"]),
    ],
)
def test_script_arguments(argv: list[str], expected: list[str]) -> None:
    assert expected == script_arguments(argv)


def test_parse_request(mocker: pytest_mock.MockerFixture) -> None:
    validator_class = mocker.patch(f"{ENTRY}.BuildRequestValidator")
    argv = ["blender", "--", "--params", PARAMETER_FILE_NAME, "--out", OUTPUT_FOLDER]

    assert validator_class.return_value.validate.return_value == parse_request(argv)

    validator_class.return_value.validate.assert_called_once_with(Path(PARAMETER_FILE_NAME), Path(OUTPUT_FOLDER))


@pytest.mark.parametrize(
    "argv", [["blender", "--", "--params", "p.json"], ["blender", "--", "--out", "x"], ["blender"]]
)
def test_parse_request_rejects_missing_arguments(
    argv: list[str],
    capsys: pytest.CaptureFixture[str],
    mocker: pytest_mock.MockerFixture,
) -> None:
    validator_class = mocker.patch(f"{ENTRY}.BuildRequestValidator")
    with pytest.raises(SystemExit) as exit_info:
        parse_request(argv)
    assert 2 == exit_info.value.code
    assert "usage: propgen.blender.entry" in capsys.readouterr().err
    validator_class.assert_not_called()


def test_build(capsys: pytest.CaptureFixture[str], mocker: pytest_mock.MockerFixture) -> None:
    create_command = mocker.patch("propgen.blender.build_prop_command.create_build_prop_command")
    create_command.return_value.run.return_value = [Path("a.fbx"), Path("b.fbx")]
    request = mocker.MagicMock()

    build(request)

    create_command.return_value.run.assert_called_once_with(request)
    assert f"wrote {Path('a.fbx')}\nwrote {Path('b.fbx')}\n" == capsys.readouterr().out


def test_main(mocker: pytest_mock.MockerFixture) -> None:
    parse = mocker.patch(f"{ENTRY}.parse_request")
    run = mocker.patch(f"{ENTRY}.build")

    assert 0 == main(["blender"])

    parse.assert_called_once_with(["blender"])
    run.assert_called_once_with(parse.return_value)


@pytest.mark.parametrize(
    "error",
    [BuildRequestError("missing"), PropParameterError("name", "missing"), DegenerateVectorError("zero")],
)
def test_main_reports_errors(
    error: Exception, capsys: pytest.CaptureFixture[str], mocker: pytest_mock.MockerFixture
) -> None:
    mocker.patch(f"{ENTRY}.parse_request")
    run = mocker.patch(f"{ENTRY}.build", side_effect=error)

    assert 1 == main(["blender"])

    run.assert_called_once()
    assert f"error: {error}\n" == capsys.readouterr().err


def test_entry_puts_the_source_folder_first_and_exits_with_the_usage_code(mocker: pytest_mock.MockerFixture) -> None:
    path = mocker.patch.object(sys, "path", list(sys.path))
    mocker.patch.object(sys, "argv", ["blender"])

    with pytest.raises(SystemExit) as exit_info:
        runpy.run_path(propgen.blender.entry.__file__, run_name="__main__")

    assert 2 == exit_info.value.code
    assert str(Path(propgen.blender.entry.__file__).resolve().parents[2]) == path[0]
