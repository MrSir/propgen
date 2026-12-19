from typing import Any

import pytest

from propgen.services.builders.boulder_parameter_reader import BoulderParameterReader
from propgen.services.builders.boulder_parameters import BoulderParameters
from propgen.services.params.field_reader import FieldReader, PropParameterError
from tests.constants import BOULDER_BAD_FIELDS
from tests.helpers import boulder_fields, boulder_parameters


def read(**overrides: Any) -> BoulderParameters:
    return BoulderParameterReader().read(FieldReader(boulder_fields(**overrides), "builder"))


def test_read_gives_every_field() -> None:
    result = read()

    assert boulder_parameters() == result
    assert [int] * 4 == [type(value) for value in (result.seed, result.points, result.cuts, result.subdivisions)]


@pytest.mark.parametrize(("key", "value"), BOULDER_BAD_FIELDS)
def test_read_rejects_a_value_out_of_range(key: str, value: float) -> None:
    with pytest.raises(PropParameterError, match=f"builder.{key}"):
        read(**{key: value})


def test_read_rejects_an_unknown_field() -> None:
    with pytest.raises(PropParameterError, match="colour"):
        read(colour="red")


@pytest.mark.parametrize("key", ["seed", "size", "subdivisions"])
def test_read_rejects_a_missing_field(key: str) -> None:
    fields = boulder_fields()
    del fields[key]

    with pytest.raises(PropParameterError, match=f"builder.{key}: missing"):
        BoulderParameterReader().read(FieldReader(fields, "builder"))
