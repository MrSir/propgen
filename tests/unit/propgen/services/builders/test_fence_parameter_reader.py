from typing import Any

import pytest

from propgen.services.builders.fence_parameter_reader import FenceParameterReader
from propgen.services.params.field_reader import FieldReader, PropParameterError
from tests.constants import FOLDED_RAIL_FIELDS
from tests.helpers import fence_fields, fence_parameters


def read(**overrides: Any) -> Any:
    return FenceParameterReader().read(FieldReader(fence_fields(**overrides), "builder"))


def test_read() -> None:
    assert fence_parameters() == read()


@pytest.mark.parametrize("piece", ["post", "span"])
def test_read_every_piece(piece: str) -> None:
    assert piece == read(piece=piece).piece


@pytest.mark.parametrize(
    "overrides",
    [
        {"sag": 0.2},
        {"lean": 0.2},
        {"lean": -0.2},
        {"end_overlap": 0.0},
        {"end_overlap": 0.5},
        {"post_embed": 0.0},
        {"rail_heights": [1.0]},
        {"rail_heights": [0.3, 0.5, 0.7, 0.9]},
        {"post_height": 1.04},
    ],
)
def test_read_accepts_the_limits(overrides: dict[str, Any]) -> None:
    assert fence_parameters(**overrides) == read(**overrides)


@pytest.mark.parametrize("key", ["post_segments", "rail_segments"])
def test_read_defaults_the_segments(key: str) -> None:
    fields = fence_fields()
    del fields[key]

    assert 12 == getattr(FenceParameterReader().read(FieldReader(fields, "builder")), key)


@pytest.mark.parametrize(
    ("overrides", "problem"),
    [
        ({"colour": "red"}, r"builder: unknown fields \['colour'\]"),
        ({"piece": "gate"}, r"builder.piece: must be one of \['post', 'span'\]"),
        ({"span_length": 0.0}, "builder.span_length"),
        ({"post_height": float("nan")}, "builder.post_height: must be finite"),
        ({"post_radius": float("inf")}, "builder.post_radius: must be finite"),
        ({"rail_radius": -0.1}, "builder.rail_radius"),
        ({"rail_heights": []}, "builder.rail_heights: needs 1 to 4 entries"),
        ({"rail_heights": [0.2, 0.4, 0.6, 0.8, 1.0]}, "builder.rail_heights: needs 1 to 4 entries"),
        ({"sag": -0.01}, "builder.sag"),
        ({"sag": 0.21}, "builder.sag: must be at most 0.1 of span_length"),
        ({"lean": 0.21}, "builder.lean: must be at most 0.1 of span_length"),
        ({"lean": -0.21}, "builder.lean: must be at most 0.1 of span_length"),
        ({"end_overlap": -0.01}, "builder.end_overlap"),
        ({"end_overlap": 0.51}, "builder.end_overlap: must be at most 0.25 of span_length"),
        ({"post_embed": -0.1}, "builder.post_embed"),
        ({"rail_heights": [0.5, 0.57]}, "builder.rail_heights: must rise by at least twice rail_radius"),
        ({"rail_heights": [1.0, 0.5]}, "builder.rail_heights: must rise by at least twice rail_radius"),
        ({"rail_heights": [0.06, 1.0]}, "builder.rail_heights: the lowest rail must stay above the ground"),
        ({"rail_heights": [0.5, 1.17]}, "builder.rail_heights: the top rail must not reach above post_height"),
        (FOLDED_RAIL_FIELDS, "builder.rail_radius: is too large for the bend of the rails"),
    ],
)
def test_read_rejects(overrides: dict[str, Any], problem: str) -> None:
    with pytest.raises(PropParameterError, match=problem):
        read(**overrides)


def test_read_rejects_a_missing_field() -> None:
    fields = fence_fields()
    del fields["post_embed"]

    with pytest.raises(PropParameterError, match="builder.post_embed: missing"):
        FenceParameterReader().read(FieldReader(fields, "builder"))


def test_read_accepts_a_straight_rail_of_any_radius() -> None:
    overrides = {**FOLDED_RAIL_FIELDS, "sag": 0.0}

    assert fence_parameters(**overrides) == read(**overrides)
