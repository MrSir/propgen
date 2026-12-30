import json
from pathlib import Path
from typing import Any

import pytest
from typer.testing import CliRunner

from propgen.cli.app import app
from propgen.services.assembly.prop_assembler import create_prop_assembler
from propgen.services.params.field_reader import PropParameterError
from propgen.services.params.prop_parameter_reader import create_prop_parameter_reader
from tests.constants import (
    ASSEMBLY_BAD_PIECE_FIELDS,
    ASSEMBLY_BOUNDS_TOLERANCE,
    ASSEMBLY_PIECE_NAME,
    ASSEMBLY_TWO_PIECE_HIGH,
    ASSEMBLY_TWO_PIECE_LOW,
    ASSEMBLY_TWO_PIECES,
    PARAMETER_FILE_NAME,
)
from tests.helpers import assembly_data, box_piece, closed_edge_counts, mesh_bounds, short_id


def write(folder: Path, data: dict[str, Any]) -> Path:
    path = folder / PARAMETER_FILE_NAME
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def test_a_two_piece_assembly_is_closed_with_the_expected_bounds(tmp_path: Path) -> None:
    path = write(tmp_path, assembly_data(*ASSEMBLY_TWO_PIECES))
    mesh = create_prop_assembler().mesh(create_prop_parameter_reader().read_file(path))
    low, high = mesh_bounds(mesh)

    assert {1} == closed_edge_counts(mesh.faces)
    assert pytest.approx(ASSEMBLY_TWO_PIECE_LOW, abs=ASSEMBLY_BOUNDS_TOLERANCE) == low
    assert pytest.approx(ASSEMBLY_TWO_PIECE_HIGH, abs=ASSEMBLY_BOUNDS_TOLERANCE) == high


@pytest.mark.parametrize(("field", "value", "named"), ASSEMBLY_BAD_PIECE_FIELDS, ids=short_id)
def test_an_invalid_value_names_the_file_and_the_piece(field: str, value: Any, named: str, tmp_path: Path) -> None:
    path = write(tmp_path, assembly_data(box_piece(**{field: value})))

    with pytest.raises(PropParameterError) as raised:
        create_prop_parameter_reader().read_file(path)

    assert f"{path}: {ASSEMBLY_PIECE_NAME}[0].{named}" == raised.value.field_path


@pytest.mark.parametrize("count", [0, 201])
def test_a_wrong_piece_count_names_the_file(count: int, tmp_path: Path) -> None:
    path = write(tmp_path, assembly_data(*[box_piece()] * count))

    result = CliRunner().invoke(app, ["report", str(path)])

    assert 1 == result.exit_code
    assert f"error: {path}: {ASSEMBLY_PIECE_NAME}: needs 1 to 200 entries" in result.output
