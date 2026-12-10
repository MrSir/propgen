import json
from pathlib import Path

import pytest

from propgen.services.params.field_reader import PropParameterError
from propgen.services.params.prop_parameter_reader import create_prop_parameter_reader
from tests.constants import EXAMPLE_CRATE_NAME, PARAMETER_FILE_NAME


def test_read_file_reads_the_example_crate(example_crate_path: Path) -> None:
    parameters = create_prop_parameter_reader().read_file(example_crate_path)

    assert EXAMPLE_CRATE_NAME == parameters.name
    assert (1.0, 0.5) == parameters.lod_ratios
    assert 4 == len(parameters.parts)
    assert 1 == len(parameters.collision)


def test_read_file_rejects_broken_json(tmp_path: Path) -> None:
    path = tmp_path / PARAMETER_FILE_NAME
    path.write_text("{", encoding="utf-8")
    with pytest.raises(json.JSONDecodeError):
        create_prop_parameter_reader().read_file(path)


def test_read_file_rejects_a_list(tmp_path: Path) -> None:
    path = tmp_path / PARAMETER_FILE_NAME
    path.write_text("[]", encoding="utf-8")
    with pytest.raises(PropParameterError, match="prop: must be an object"):
        create_prop_parameter_reader().read_file(path)
