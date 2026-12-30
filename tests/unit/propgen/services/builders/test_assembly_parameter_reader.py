from typing import Any

import pytest

from propgen.constants import DEFAULT_SEGMENTS
from propgen.services.builders.assembly_parameter_reader import AssemblyParameterReader
from propgen.services.builders.assembly_parameters import AssemblyParameters, AssemblyPiece
from propgen.services.geometry.placement import Placement
from propgen.services.params.field_reader import FieldReader, PropParameterError
from tests.constants import ASSEMBLY_BAD_PIECE_FIELDS, ASSEMBLY_BAD_SEGMENTS, ASSEMBLY_PIECE_NAME
from tests.helpers import assembly_fields, box_piece, cylinder_piece, short_id


def read(*pieces: dict[str, Any]) -> AssemblyParameters:
    return AssemblyParameterReader().read(FieldReader(assembly_fields(*pieces), "builder"))


def rejected(*pieces: dict[str, Any]) -> str:
    with pytest.raises(PropParameterError) as raised:
        read(*pieces)
    return raised.value.field_path


def test_read_takes_the_defaults_of_a_piece() -> None:
    expected = AssemblyPiece("box", (0.4, 0.2, 0.1), Placement(), 0.0, DEFAULT_SEGMENTS, "Paint")

    assert (expected,) == read(box_piece()).pieces


def test_read_takes_every_field_of_a_cylinder() -> None:
    piece = cylinder_piece(position=[1, 2, 3], rotation_degrees=[90, -45, 360], bevel=0.05, segments=8)
    expected = AssemblyPiece(
        "cylinder", (0.2, 0.2, 0.4), Placement((1.0, 2.0, 3.0), (90.0, -45.0, 360.0)), 0.05, 8, "Rust"
    )

    assert (expected,) == read(piece).pieces


def test_read_keeps_the_pieces_in_order() -> None:
    assert ["box", "cylinder"] == [piece.shape for piece in read(box_piece(), cylinder_piece()).pieces]


@pytest.mark.parametrize("count", [1, 200])
def test_read_accepts_the_piece_count_limits(count: int) -> None:
    assert count == len(read(*[box_piece()] * count).pieces)


@pytest.mark.parametrize("count", [0, 201])
def test_read_rejects_a_piece_count_outside_the_limits(count: int) -> None:
    assert ASSEMBLY_PIECE_NAME == rejected(*[box_piece()] * count)


@pytest.mark.parametrize("size", [0.002, 5.0])
def test_read_accepts_the_size_limits(size: float) -> None:
    assert (size, size, size) == read(box_piece(size=[size, size, size])).pieces[0].size


@pytest.mark.parametrize("bevel", [0.0, 0.05])
def test_read_accepts_a_bevel_from_zero_to_half_the_smallest_side(bevel: float) -> None:
    assert bevel == read(box_piece(bevel=bevel)).pieces[0].bevel


@pytest.mark.parametrize(("field", "value", "named"), ASSEMBLY_BAD_PIECE_FIELDS, ids=short_id)
def test_read_rejects_an_invalid_value_and_names_the_piece(field: str, value: Any, named: str) -> None:
    assert f"{ASSEMBLY_PIECE_NAME}[1].{named}" == rejected(box_piece(), box_piece(**{field: value}))


@pytest.mark.parametrize("segments", ASSEMBLY_BAD_SEGMENTS, ids=short_id)
def test_read_rejects_invalid_segments_of_a_cylinder(segments: Any) -> None:
    assert f"{ASSEMBLY_PIECE_NAME}[0].segments" == rejected(cylinder_piece(segments=segments))


@pytest.mark.parametrize("field", ["shape", "size", "slot"])
def test_read_rejects_a_missing_required_field(field: str) -> None:
    piece = box_piece()
    del piece[field]

    assert f"{ASSEMBLY_PIECE_NAME}[0].{field}" == rejected(piece)


@pytest.mark.parametrize("piece", [box_piece(segments=8), box_piece(colour="red"), cylinder_piece(radius=1)])
def test_read_rejects_an_unknown_field_of_a_piece(piece: dict[str, Any]) -> None:
    assert f"{ASSEMBLY_PIECE_NAME}[0]" == rejected(piece)


def test_read_rejects_a_cylinder_that_is_not_round() -> None:
    assert f"{ASSEMBLY_PIECE_NAME}[0].size" == rejected(cylinder_piece(size=[0.2, 0.3, 0.4]))


@pytest.mark.parametrize("piece", [None, 1, "box", []])
def test_read_rejects_a_piece_that_is_not_an_object(piece: Any) -> None:
    assert f"{ASSEMBLY_PIECE_NAME}[0]" == rejected(piece)


@pytest.mark.parametrize("pieces", [None, {}, "box"])
def test_read_rejects_pieces_that_are_not_a_list(pieces: Any) -> None:
    with pytest.raises(PropParameterError, match=f"{ASSEMBLY_PIECE_NAME}: must be a list"):
        AssemblyParameterReader().read(FieldReader({"type": "assembly", "pieces": pieces}, "builder"))


def test_read_rejects_an_unknown_field_of_the_builder() -> None:
    with pytest.raises(PropParameterError, match="builder: unknown fields"):
        AssemblyParameterReader().read(FieldReader({**assembly_fields(box_piece()), "seed": 1}, "builder"))
