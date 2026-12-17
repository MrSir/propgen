from typing import Any

import pytest

from propgen.services.builders.cut_face_parameter_reader import CutFaceParameterReader
from propgen.services.params.field_reader import FieldReader, PropParameterError
from tests.helpers import cut_face_fields, cut_face_parameters


def read(**overrides: Any) -> Any:
    return CutFaceParameterReader().read(FieldReader(cut_face_fields(**overrides), "builder"))


def test_read() -> None:
    assert cut_face_parameters() == read()


@pytest.mark.parametrize("piece", ["straight", "in_corner", "out_corner"])
def test_read_every_piece(piece: str) -> None:
    assert piece == read(piece=piece).piece


@pytest.mark.parametrize(
    "overrides",
    [
        {"seed": 0},
        {"seed": 2147483647},
        {"edge_margin": 0.1},
        {"edge_margin": 10.0},
        {"lean": -0.5},
        {"lean": 0.5},
        {"fracture": 0.0},
        {"fracture": 2.0},
        {"corner_degrees": 10.0},
        {"corner_degrees": 120.0},
        {"bedding_spacing": 9.0},
    ],
)
def test_read_accepts_the_limits(overrides: dict[str, Any]) -> None:
    assert cut_face_parameters(**overrides) == read(**overrides)


@pytest.mark.parametrize(
    ("overrides", "problem"),
    [
        ({"colour": "red"}, r"builder: unknown fields \['colour'\]"),
        ({"piece": "wall"}, r"builder.piece: must be one of \['straight', 'in_corner', 'out_corner'\]"),
        ({"seed": -1}, "builder.seed"),
        ({"seed": 2147483648}, "builder.seed"),
        ({"edge_margin": 0.05}, "builder.edge_margin"),
        ({"edge_margin": 11.0}, "builder.edge_margin"),
        ({"lean": 0.6}, "builder.lean"),
        ({"fracture": 2.5}, "builder.fracture"),
        ({"fracture": -0.1}, "builder.fracture"),
        ({"corner_degrees": 5.0}, "builder.corner_degrees"),
        ({"corner_degrees": 150.0}, "builder.corner_degrees"),
        ({"bedding_spacing": 9.5}, "builder.bedding_spacing: must be at most height"),
        ({"width": 0.0}, "builder.width"),
        ({"skirt_depth": 0.0}, "builder.skirt_depth"),
        ({"skirt_depth": float("nan")}, "builder.skirt_depth"),
    ],
)
def test_read_rejects(overrides: dict[str, Any], problem: str) -> None:
    with pytest.raises(PropParameterError, match=problem):
        read(**overrides)


def test_read_rejects_a_missing_field() -> None:
    fields = cut_face_fields()
    del fields["depth"]

    with pytest.raises(PropParameterError, match="builder.depth: missing"):
        CutFaceParameterReader().read(FieldReader(fields, "builder"))
