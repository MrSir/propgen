from typing import Any

import pytest

from propgen.services.builders.sign_parameter_reader import SignParameterReader
from propgen.services.params.field_reader import FieldReader, PropParameterError
from tests.helpers import sign_fields, sign_parameters


def read(**overrides: Any) -> Any:
    return SignParameterReader().read(FieldReader(sign_fields(**overrides), "builder"))


def test_read() -> None:
    assert sign_parameters() == read()


@pytest.mark.parametrize("piece", ["board_rectangle", "board_triangle", "post_single", "post_double"])
def test_read_every_piece(piece: str) -> None:
    assert piece == read(piece=piece).piece


@pytest.mark.parametrize(
    "overrides",
    [
        {"board_bend": 0.0},
        {"board_bend": 0.3},
        {"piece": "post_double", "post_spacing": 0.08},
        {"piece": "post_single", "post_spacing": 0.01},
    ],
)
def test_read_accepts_the_limits(overrides: dict[str, Any]) -> None:
    assert sign_parameters(**overrides) == read(**overrides)


@pytest.mark.parametrize(
    ("overrides", "problem"),
    [
        ({"colour": "red"}, r"builder: unknown fields \['colour'\]"),
        (
            {"piece": "lid"},
            r"builder.piece: must be one of \['board_rectangle', 'board_triangle', 'post_single', 'post_double'\]",
        ),
        ({"piece": ""}, "builder.piece: must not be empty"),
        ({"board_width": 0.0}, r"builder.board_width: 0.0 is outside"),
        ({"board_height": "1"}, "builder.board_height: must be a number"),
        ({"board_thickness": float("inf")}, "builder.board_thickness: must be finite"),
        ({"board_bend": -0.01}, r"builder.board_bend: -0.01 is outside"),
        ({"board_bend": 2000.0}, r"builder.board_bend: 2000.0 is outside"),
        ({"post_radius": -0.04}, r"builder.post_radius: -0.04 is outside"),
        ({"board_bend": 0.31}, "builder.board_bend: must be at most 0.25 of board_width"),
        (
            {"piece": "post_double", "post_spacing": 0.07},
            "builder.post_spacing: must be at least twice post_radius",
        ),
    ],
)
def test_read_rejects(overrides: dict[str, Any], problem: str) -> None:
    with pytest.raises(PropParameterError, match=problem):
        read(**overrides)


@pytest.mark.parametrize(
    "missing",
    [
        "piece",
        "board_width",
        "board_height",
        "board_thickness",
        "board_bend",
        "post_height",
        "post_radius",
        "post_spacing",
    ],
)
def test_read_rejects_a_missing_field(missing: str) -> None:
    fields = sign_fields()
    del fields[missing]

    with pytest.raises(PropParameterError, match=f"builder.{missing}: missing"):
        SignParameterReader().read(FieldReader(fields, "builder"))
