from pathlib import Path

import pytest

from propgen.services.build.build_request import BuildRequest, BuildRequestError, BuildRequestValidator
from tests.constants import OUTPUT_FOLDER, PARAMETER_FILE_NAME, PROP_NAME


def test_lod_path(tmp_path: Path) -> None:
    request = BuildRequest(params_path=tmp_path / PARAMETER_FILE_NAME, out_dir=tmp_path)
    assert tmp_path / f"{PROP_NAME}_LOD2.fbx" == request.lod_path(PROP_NAME, 2)


def test_validate_resolves_both_paths(tmp_path: Path) -> None:
    params = tmp_path / PARAMETER_FILE_NAME
    params.write_text("{}", encoding="utf-8")

    request = BuildRequestValidator().validate(params, tmp_path / OUTPUT_FOLDER)

    assert BuildRequest(params_path=params.resolve(), out_dir=(tmp_path / OUTPUT_FOLDER).resolve()) == request


def test_validate_accepts_an_existing_output_folder(tmp_path: Path) -> None:
    params = tmp_path / PARAMETER_FILE_NAME
    params.write_text("{}", encoding="utf-8")
    assert tmp_path.resolve() == BuildRequestValidator().validate(params, tmp_path).out_dir


def test_validate_rejects_a_missing_parameter_file(tmp_path: Path) -> None:
    with pytest.raises(BuildRequestError, match="prop parameter file not found"):
        BuildRequestValidator().validate(tmp_path / PARAMETER_FILE_NAME, tmp_path)


def test_validate_rejects_a_folder_as_parameter_file(tmp_path: Path) -> None:
    with pytest.raises(BuildRequestError, match="prop parameter file not found"):
        BuildRequestValidator().validate(tmp_path, tmp_path / OUTPUT_FOLDER)


def test_validate_rejects_a_file_as_output_folder(tmp_path: Path) -> None:
    params = tmp_path / PARAMETER_FILE_NAME
    params.write_text("{}", encoding="utf-8")
    with pytest.raises(BuildRequestError, match="output path is not a folder"):
        BuildRequestValidator().validate(params, params)
