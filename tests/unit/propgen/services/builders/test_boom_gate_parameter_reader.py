from typing import Any

import pytest

from propgen.services.builders.boom_gate_parameter_reader import BoomGateParameterReader
from propgen.services.params.field_reader import FieldReader, PropParameterError
from tests.helpers import boom_gate_fields, boom_gate_parameters


def read(**overrides: Any) -> Any:
    return BoomGateParameterReader().read(FieldReader(boom_gate_fields(**overrides), "builder"))


def test_read() -> None:
    assert boom_gate_parameters() == read()


@pytest.mark.parametrize("piece", ["housing", "arm", "rest_post"])
def test_read_every_piece(piece: str) -> None:
    assert piece == read(piece=piece).piece


@pytest.mark.parametrize(
    "overrides",
    [
        {"band_length": 6.0},
        {"arm_length": 256.0, "band_length": 1.0},
        {"rest_post_size": 0.14},
        {"arm_height": 0.21},
    ],
)
def test_read_accepts_the_limits(overrides: dict[str, Any]) -> None:
    assert boom_gate_parameters(**overrides) == read(**overrides)


@pytest.mark.parametrize(
    ("overrides", "problem"),
    [
        ({"colour": "red"}, r"builder: unknown fields \['colour'\]"),
        ({"piece": "lid"}, r"builder.piece: must be one of \['housing', 'arm', 'rest_post'\]"),
        ({"piece": ""}, "builder.piece: must not be empty"),
        ({"arm_length": 0.0}, r"builder.arm_length: 0.0 is outside"),
        ({"arm_height": "1"}, "builder.arm_height: must be a number"),
        ({"arm_thickness": float("inf")}, "builder.arm_thickness: must be finite"),
        ({"band_length": 2000.0}, r"builder.band_length: 2000.0 is outside"),
        ({"housing_size": -0.4}, r"builder.housing_size: -0.4 is outside"),
        ({"band_length": 6.5}, "builder.band_length: must not be longer than arm_length"),
        ({"arm_length": 257.0, "band_length": 1.0}, "builder.band_length: gives 257 bands, more than 256"),
        ({"arm_height": 0.19}, "builder.arm_height: must put the underside of the arm above footing_height"),
        ({"rest_post_size": 0.13}, r"builder.rest_post_size: must be at least arm_thickness \+ 0.04"),
    ],
)
def test_read_rejects(overrides: dict[str, Any], problem: str) -> None:
    with pytest.raises(PropParameterError, match=problem):
        read(**overrides)


@pytest.mark.parametrize(
    "missing",
    [
        "piece",
        "arm_length",
        "arm_height",
        "arm_thickness",
        "band_length",
        "housing_size",
        "rest_post_size",
        "footing_height",
    ],
)
def test_read_rejects_a_missing_field(missing: str) -> None:
    fields = boom_gate_fields()
    del fields[missing]

    with pytest.raises(PropParameterError, match=f"builder.{missing}: missing"):
        BoomGateParameterReader().read(FieldReader(fields, "builder"))
