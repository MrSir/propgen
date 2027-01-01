from typing import Any

import pytest

from propgen.services.builders.quarry_block_parameter_reader import QuarryBlockParameterReader
from propgen.services.builders.quarry_block_parameters import QuarryBlockParameters
from propgen.services.params.field_reader import FieldReader, PropParameterError
from tests.constants import QUARRY_BLOCK_BAD_FIELDS
from tests.helpers import quarry_block_fields


def read(**overrides: Any) -> QuarryBlockParameters:
    return QuarryBlockParameterReader().read(FieldReader(quarry_block_fields(**overrides), "builder"))


def test_read_gives_every_field() -> None:
    result = read()

    assert QuarryBlockParameters(2203, 5.0, 3.0, 1.5, 0.3, 0.06, 0.05) == result
    assert int is type(result.seed)


@pytest.mark.parametrize(
    "overrides",
    [
        {"seed": 0, "length": 0.2, "width": 0.2, "height": 0.2, "depth": 0.2, "edge_radius": 0.0, "unevenness": 0.0},
        {
            "seed": 2147483647,
            "length": 20.0,
            "width": 20.0,
            "height": 20.0,
            "depth": 20.0,
            "edge_radius": 5.0,
            "unevenness": 5.0,
        },
        {"length": 5.0, "width": 3.0, "height": 1.5, "depth": 0.3, "edge_radius": 0.45, "unevenness": 0.375},
    ],
)
def test_read_accepts_both_ends_of_every_range(overrides: dict[str, Any]) -> None:
    result = read(**overrides)

    assert overrides == {key: getattr(result, key) for key in overrides}


@pytest.mark.parametrize(("key", "value"), QUARRY_BLOCK_BAD_FIELDS)
def test_read_rejects_a_bad_value(key: str, value: Any) -> None:
    with pytest.raises(PropParameterError, match=f"builder.{key}"):
        read(**{key: value})


@pytest.mark.parametrize("key", ["seed", "length", "width", "height", "depth", "edge_radius", "unevenness"])
def test_read_rejects_a_missing_field(key: str) -> None:
    fields = quarry_block_fields()
    del fields[key]

    with pytest.raises(PropParameterError, match=f"builder.{key}: missing"):
        QuarryBlockParameterReader().read(FieldReader(fields, "builder"))


def test_read_rejects_an_unknown_field() -> None:
    with pytest.raises(PropParameterError, match="colour"):
        read(colour="red")
