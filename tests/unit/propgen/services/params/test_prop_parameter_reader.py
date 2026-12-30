import json
import math
import random
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock

import pytest
import pytest_mock

from propgen.constants import DEFAULT_SEGMENTS
from propgen.services.builders.builder_reader import BuilderReader
from propgen.services.geometry.placement import Placement
from propgen.services.geometry.vector_math import Vector3
from propgen.services.params.field_reader import PropParameterError
from propgen.services.params.prop_parameter_reader import PropParameterReader
from propgen.services.params.prop_parameters import (
    BoxSpec,
    CollisionParameters,
    CylinderSpec,
    ExtrusionSpec,
    PartParameters,
    PropParameters,
    PropShapes,
    TubeSpec,
)
from tests.constants import (
    ACCEPTED_TUBE_IDS,
    ACCEPTED_TUBES,
    DOUBLED_BACK_PATHS,
    FAR_SMALLEST_PROFILE,
    FLAT_PROFILE_CORNER,
    FLAT_PROFILE_LENGTHS,
    FLAT_PROFILE_POINTS,
    FLAT_PROFILE_SEEDS,
    FOLDED_TUBES,
    HUGE_NUMBER_FIELDS,
    HUGE_NUMBER_PLACEHOLDER,
    HUGE_WHOLE_NUMBER_DIGITS,
    HUGE_WHOLE_NUMBERS,
    NEARLY_CLOSED_CORNER_PROFILE,
    PARAMETER_FILE_NAME,
    PROP_NAME,
    REJECTED_TURN_DEGREES,
    REPEATED_POINT_PROFILES,
    SLOT_NAME,
    SMALLEST_TUBE_RADIUS,
)
from tests.helpers import prop_data, tube_part, turned_path

BOX_PART = {"primitive": "box", "slot": SLOT_NAME, "size": [1.0, 1.0, 1.0]}


@pytest.fixture
def builders(mocker: pytest_mock.MockerFixture) -> MagicMock:
    return mocker.MagicMock(spec=BuilderReader)


@pytest.fixture
def reader(builders: MagicMock) -> PropParameterReader:
    return PropParameterReader(builders)


def read(reader: PropParameterReader, **overrides: Any) -> PropParameters:
    return reader.read(prop_data(**overrides))


def rejects(reader: PropParameterReader, problem: str, **overrides: Any) -> None:
    with pytest.raises(PropParameterError, match=problem):
        read(reader, **overrides)


def test_read_file(tmp_path: Path, reader: PropParameterReader) -> None:
    path = tmp_path / PARAMETER_FILE_NAME
    path.write_text(json.dumps(prop_data()), encoding="utf-8")

    assert read(reader) == reader.read_file(path)


def test_read_minimal_prop(reader: PropParameterReader) -> None:
    assert PropParameters(
        name=PROP_NAME,
        lod_ratios=(1.0,),
        parts=(PartParameters(BoxSpec((1.0, 1.0, 1.0)), Placement(), SLOT_NAME),),
        collision=(),
    ) == read(reader)


def test_read_ignores_the_game_section(reader: PropParameterReader) -> None:
    assert read(reader) == read(reader, game={"anything": [1, 2]})


def test_read_every_primitive_with_placement(reader: PropParameterReader) -> None:
    parts = [
        {"primitive": "box", "slot": "a", "size": [1, 2, 3], "origin": [1, 0, 0], "rotation_degrees": [0, 0, 90]},
        {"primitive": "cylinder", "slot": "b", "radius": 0.5, "height": 2, "segments": 8},
        {"primitive": "tube", "slot": "b", "path": [[0, 0, 0], [0, 0, 1]], "radius": 0.1, "capped": False},
        {"primitive": "extrusion", "slot": "a", "profile": [[0, 0], [1, 0], [0, 1]], "depth": 0.2},
    ]

    assert (
        PartParameters(BoxSpec((1.0, 2.0, 3.0)), Placement((1.0, 0.0, 0.0), (0.0, 0.0, 90.0)), "a"),
        PartParameters(CylinderSpec(0.5, 2.0, 8), Placement(), "b"),
        PartParameters(TubeSpec(((0.0, 0.0, 0.0), (0.0, 0.0, 1.0)), 0.1, DEFAULT_SEGMENTS, False), Placement(), "b"),
        PartParameters(ExtrusionSpec(((0.0, 0.0), (1.0, 0.0), (0.0, 1.0)), 0.2), Placement(), "a"),
    ) == read(reader, parts=parts).parts


def test_read_part_fit_uv_defaults_to_off_and_can_be_switched_on(reader: PropParameterReader) -> None:
    parts = [{**BOX_PART}, {**BOX_PART, "fit_uv": True}]

    assert (False, True) == tuple(part.fit_uv for part in read(reader, parts=parts).parts)


def test_read_rejects_a_fit_uv_that_is_not_a_flag(reader: PropParameterReader) -> None:
    rejects(reader, r"parts\[0\].fit_uv: must be true or false", parts=[{**BOX_PART, "fit_uv": 1}])


def test_read_part_rejects_turn_uv_because_only_builders_set_it(reader: PropParameterReader) -> None:
    rejects(reader, r"parts\[0\]: unknown fields \['turn_uv'\]", parts=[{**BOX_PART, "turn_uv": True}])


def test_read_collision_rejects_fit_uv(reader: PropParameterReader) -> None:
    collision = [{"primitive": "box", "size": [1, 1, 1], "fit_uv": True}]

    rejects(reader, r"collision\[0\]: unknown fields \['fit_uv'\]", collision=collision)


def test_read_tube_caps_by_default(reader: PropParameterReader) -> None:
    parts = [{"primitive": "tube", "slot": "a", "path": [[0, 0, 0], [1, 0, 0]], "radius": 0.1}]
    assert read(reader, parts=parts).parts[0].primitive == TubeSpec(
        ((0.0, 0.0, 0.0), (1.0, 0.0, 0.0)), 0.1, DEFAULT_SEGMENTS, True
    )


def test_read_collision(reader: PropParameterReader) -> None:
    collision = [
        {"primitive": "box", "size": [1, 1, 1], "origin": [0, 0, 0.5]},
        {"primitive": "cylinder", "radius": 0.2, "height": 1},
    ]

    assert (
        CollisionParameters(BoxSpec((1.0, 1.0, 1.0)), Placement((0.0, 0.0, 0.5))),
        CollisionParameters(CylinderSpec(0.2, 1.0, DEFAULT_SEGMENTS), Placement()),
    ) == read(reader, collision=collision).collision


def test_read_lod_ratios(reader: PropParameterReader) -> None:
    assert (1.0, 0.5, 0.25) == read(reader, lod_ratios=[1.0, 0.5, 0.25]).lod_ratios


@pytest.mark.parametrize(
    ("overrides", "problem"),
    [
        ({"format_version": 2}, "format_version: 2 is outside"),
        ({"extra": 1}, r"prop: unknown fields \['extra'\]"),
        ({"name": "1Crate"}, "name: 1Crate must be letters and digits"),
        ({"name": "Crate-A"}, "name: Crate-A must be letters and digits"),
        ({"parts": []}, "parts: needs 1 to 256 entries, has 0"),
        ({"lod_ratios": [0.5]}, r"lod_ratios\[0\]: must be 1.0"),
        ({"lod_ratios": [1.0, 0.5, 0.5]}, "lod_ratios: must decrease"),
        ({"lod_ratios": [1.0, 0.5, 0.25, 0.1, 0.05]}, "lod_ratios: needs 1 to 4 entries"),
        ({"lod_ratios": [1.0, 0.0]}, r"lod_ratios\[1\]: 0.0 is outside"),
        ({"parts": [{**BOX_PART, "primitive": "sphere"}]}, r"parts\[0\].primitive: must be one of"),
        ({"parts": [{**BOX_PART, "colour": "red"}]}, r"parts\[0\]: unknown fields \['colour'\]"),
        ({"parts": [{**BOX_PART, "radius": 1.0}]}, r"parts\[0\]: unknown fields \['radius'\]"),
        ({"parts": [{"primitive": "box", "size": [1, 1, 1]}]}, r"parts\[0\].slot: missing"),
        ({"parts": [{**BOX_PART, "size": [1, 0, 1]}]}, r"parts\[0\].size\[1\]: 0 is outside"),
        ({"parts": [{**BOX_PART, "size": [1, 1]}]}, r"parts\[0\].size: must be a list of 3 numbers"),
        ({"parts": [{**BOX_PART, "origin": [1, 1, float("nan")]}]}, r"parts\[0\].origin\[2\]: must be finite"),
        ({"parts": [{**BOX_PART, "rotation_degrees": [0, 400, 0]}]}, r"parts\[0\].rotation_degrees\[1\]"),
        (
            {"parts": [{"primitive": "cylinder", "slot": "a", "radius": 1, "height": 1, "segments": 2}]},
            r"parts\[0\].segments: 2 is outside",
        ),
        (
            {"parts": [{"primitive": "tube", "slot": "a", "path": [[0, 0, 0]], "radius": 0.1}]},
            r"parts\[0\].path: needs 2 to 256 entries",
        ),
        (
            {"parts": [{"primitive": "tube", "slot": "a", "path": [[0, 0, 0], [0, 0, 0]], "radius": 0.1}]},
            r"parts\[0\].path\[1\]: repeats the point before it",
        ),
        (
            {"parts": [{"primitive": "extrusion", "slot": "a", "profile": [[0, 0], [0, 1], [1, 0]], "depth": 1}]},
            r"parts\[0\].profile: must run counter-clockwise",
        ),
        (
            {"parts": [{"primitive": "extrusion", "slot": "a", "profile": [[0, 0], [1, 0], [2, 0]], "depth": 1}]},
            r"parts\[0\].profile: has no area",
        ),
        (
            {"collision": [{"primitive": "tube", "path": [[0, 0, 0], [1, 0, 0]], "radius": 1}]},
            r"collision\[0\].primitive: must be one of",
        ),
        ({"collision": [{**BOX_PART}]}, r"collision\[0\]: unknown fields \['slot'\]"),
    ],
)
def test_read_rejects(overrides: dict[str, Any], problem: str, reader: PropParameterReader) -> None:
    rejects(reader, problem, **overrides)


@pytest.mark.parametrize("missing", ["format_version", "name", "parts"])
def test_read_rejects_a_missing_field(missing: str, reader: PropParameterReader) -> None:
    data = prop_data()
    del data[missing]
    with pytest.raises(PropParameterError, match=f"{missing}: missing"):
        reader.read(data)


BUILDER = {"type": "boom_gate"}


def test_read_takes_parts_and_collision_from_the_builder(reader: PropParameterReader, builders: MagicMock) -> None:
    part = PartParameters(BoxSpec((1.0, 1.0, 1.0)), Placement(), SLOT_NAME)
    collision = CollisionParameters(BoxSpec((1.0, 1.0, 1.0)), Placement())
    builders.read.return_value = PropShapes(parts=(part,), collision=(collision,))
    data = prop_data(builder=BUILDER)
    del data["parts"]

    parameters = reader.read(data)

    assert (part,) == parameters.parts
    assert (collision,) == parameters.collision
    assert "builder" == builders.read.call_args.args[0].path


def test_read_does_not_call_the_builder_reader_without_a_builder(
    reader: PropParameterReader, builders: MagicMock
) -> None:
    read(reader)

    builders.read.assert_not_called()


def test_read_rejects_a_builder_with_parts(reader: PropParameterReader) -> None:
    rejects(reader, r"builder: cannot be combined with \['parts'\]", builder=BUILDER)


@pytest.mark.parametrize(
    ("overrides", "problem"),
    [
        ({"builder": BUILDER, "collision": []}, r"builder: cannot be combined with \['collision'\]"),
        ({"builder": 5}, "builder: must be an object"),
    ],
)
def test_read_rejects_a_bad_builder_without_parts(
    overrides: dict[str, Any], problem: str, reader: PropParameterReader
) -> None:
    data = prop_data(**overrides)
    del data["parts"]

    with pytest.raises(PropParameterError, match=problem):
        reader.read(data)


def test_read_file_names_the_file_in_its_errors(tmp_path: Path, reader: PropParameterReader) -> None:
    path = tmp_path / PARAMETER_FILE_NAME
    path.write_text(json.dumps(prop_data(name="")), encoding="utf-8")

    with pytest.raises(PropParameterError) as raised:
        reader.read_file(path)

    assert f"{path}: name: must not be empty" == str(raised.value)
    assert isinstance(raised.value.__cause__, PropParameterError)


@pytest.mark.parametrize("value", HUGE_WHOLE_NUMBERS, ids=["huge", "huge_negative", "just_over_a_float"])
@pytest.mark.parametrize(("field", "overrides"), HUGE_NUMBER_FIELDS)
def test_read_rejects_a_whole_number_too_big_for_a_float(
    field: str, overrides: dict[str, Any], value: int, reader: PropParameterReader
) -> None:
    text = json.dumps(overrides).replace(HUGE_NUMBER_PLACEHOLDER, str(value))

    with pytest.raises(PropParameterError) as raised:
        read(reader, **json.loads(text))

    assert field == raised.value.field_path


@pytest.mark.parametrize("sign", ["", "-"], ids=["positive", "negative"])
@pytest.mark.parametrize("digits", HUGE_WHOLE_NUMBER_DIGITS)
@pytest.mark.parametrize(("field", "overrides"), HUGE_NUMBER_FIELDS)
def test_read_file_rejects_a_huge_whole_number_by_file_and_field(
    field: str, overrides: dict[str, Any], digits: int, sign: str, tmp_path: Path, reader: PropParameterReader
) -> None:
    path = tmp_path / PARAMETER_FILE_NAME
    text = json.dumps(prop_data(**overrides)).replace(HUGE_NUMBER_PLACEHOLDER, sign + "9" * digits)
    path.write_text(text, encoding="utf-8")

    with pytest.raises(PropParameterError) as raised:
        reader.read_file(path)

    assert f"{path}: {field}" == raised.value.field_path


@pytest.mark.parametrize("length", FLAT_PROFILE_LENGTHS)
@pytest.mark.parametrize("seed", FLAT_PROFILE_SEEDS)
def test_read_calls_a_flat_profile_far_from_the_origin_flat(
    seed: int, length: float, reader: PropParameterReader
) -> None:
    chance = random.Random(seed)
    angle = chance.uniform(0.0, math.tau)
    distances = [length * chance.random() for _ in range(FLAT_PROFILE_POINTS)]
    profile = [
        [FLAT_PROFILE_CORNER + along * math.cos(angle), FLAT_PROFILE_CORNER + along * math.sin(angle)]
        for along in distances
    ]
    part = {"primitive": "extrusion", "slot": SLOT_NAME, "profile": profile, "depth": 1.0}

    rejects(reader, r"parts\[0\].profile: has no area", parts=[part])


@pytest.mark.parametrize("profile", REPEATED_POINT_PROFILES, ids=["middle", "closing", "nearly", "far"])
def test_read_rejects_a_profile_that_repeats_a_point(profile: list[list[float]], reader: PropParameterReader) -> None:
    part = {"primitive": "extrusion", "slot": SLOT_NAME, "profile": profile, "depth": 1.0}

    rejects(reader, r"^parts\[0\].profile", parts=[part])


@pytest.mark.parametrize("path", DOUBLED_BACK_PATHS, ids=["exactly", "nearly", "at_the_end"])
def test_read_rejects_a_tube_path_that_doubles_back(path: list[list[float]], reader: PropParameterReader) -> None:
    part = {"primitive": "tube", "slot": SLOT_NAME, "path": path, "radius": 0.05}

    rejects(reader, r"^parts\[0\].path", parts=[part])


@pytest.mark.parametrize("degrees", REJECTED_TURN_DEGREES)
def test_read_names_the_path_point_that_turns_back(degrees: float, reader: PropParameterReader) -> None:
    part = tube_part(turned_path(degrees), SMALLEST_TUBE_RADIUS, DEFAULT_SEGMENTS)

    rejects(reader, r"^parts\[0\].path\[1\]: turns back too sharply for a tube$", parts=[part])


@pytest.mark.parametrize(("path", "radius", "segments"), FOLDED_TUBES, ids=["short_edge", "inward_side"])
def test_read_rejects_a_radius_that_folds_the_tube(
    path: tuple[Vector3, ...], radius: float, segments: int, reader: PropParameterReader
) -> None:
    part = tube_part(path, radius, segments)

    rejects(reader, r"^parts\[0\].radius: is too large for the bends of the path$", parts=[part])


@pytest.mark.parametrize(("path", "radius", "segments"), ACCEPTED_TUBES, ids=ACCEPTED_TUBE_IDS)
def test_read_accepts_a_bent_tube(
    path: tuple[Vector3, ...], radius: float, segments: int, reader: PropParameterReader
) -> None:
    part = tube_part(path, radius, segments)

    assert TubeSpec(path, radius, segments, True) == read(reader, parts=[part]).parts[0].primitive


@pytest.mark.parametrize(
    ("profile", "problem"),
    [
        (NEARLY_CLOSED_CORNER_PROFILE, r"\[2\]: repeats the point before it"),
        (((0.0, 0.0), (1.0, 0.0), (1.0, 0.0009), (0.0, 1.0)), r"\[2\]: repeats the point before it"),
        (((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 0.0009)), r"\[3\]: repeats the first point"),
    ],
)
def test_read_names_the_profile_point_that_repeats(
    profile: tuple[tuple[float, float], ...], problem: str, reader: PropParameterReader
) -> None:
    part = {"primitive": "extrusion", "slot": SLOT_NAME, "profile": [list(point) for point in profile], "depth": 1.0}

    rejects(reader, r"^parts\[0\].profile" + problem, parts=[part])


def test_read_accepts_the_smallest_square_profile_at_the_position_limit(reader: PropParameterReader) -> None:
    profile = [list(point) for point in FAR_SMALLEST_PROFILE]
    part = {"primitive": "extrusion", "slot": SLOT_NAME, "profile": profile, "depth": 1.0}

    assert ExtrusionSpec(FAR_SMALLEST_PROFILE, 1.0) == read(reader, parts=[part]).parts[0].primitive
