import math
from typing import Any

import pytest

from propgen.services.params.field_reader import FieldReader, PropParameterError


def test_error_message_names_the_field() -> None:
    error = PropParameterError("parts[0].size", "missing")
    assert "parts[0].size: missing" == str(error)
    assert "parts[0].size" == error.field_path


@pytest.mark.parametrize(("path", "expected"), [("", "name"), ("parts[1]", "parts[1].name")])
def test_child_path(path: str, expected: str) -> None:
    assert expected == FieldReader({}, path).child_path("name")


def test_has() -> None:
    fields = FieldReader({"a": 1}, "")
    assert fields.has("a") is True
    assert fields.has("b") is False


def test_keys() -> None:
    assert ("a", "b") == FieldReader({"a": 1, "b": 2}, "").keys()


def test_reject_unknown_lists_the_unknown_fields() -> None:
    with pytest.raises(PropParameterError, match=r"parts\[0\]: unknown fields \['x', 'y'\]"):
        FieldReader({"y": 1, "a": 2, "x": 3}, "parts[0]").reject_unknown(("a",))


def test_reject_unknown_accepts_allowed_fields() -> None:
    FieldReader({"a": 1}, "").reject_unknown(("a", "b"))


@pytest.mark.parametrize("value", [[], "text", 3])
def test_a_non_object_is_rejected(value: Any) -> None:
    with pytest.raises(PropParameterError, match="prop: must be an object"):
        FieldReader(value, "").has("a")


def test_items_have_indexed_paths() -> None:
    items = FieldReader({"parts": [{}, {}]}, "").items("parts", (1, 3))
    assert ["parts[0]", "parts[1]"] == [item.path for item in items]


@pytest.mark.parametrize("count", [0, 4])
def test_items_reject_a_count_outside_the_limits(count: int) -> None:
    with pytest.raises(PropParameterError, match=f"parts: needs 1 to 3 entries, has {count}"):
        FieldReader({"parts": [{}] * count}, "").items("parts", (1, 3))


def test_text() -> None:
    assert "Crate" == FieldReader({"name": "Crate"}, "").text("name")


@pytest.mark.parametrize(("value", "problem"), [("", "must not be empty"), (3, "must be a string")])
def test_text_rejects(value: Any, problem: str) -> None:
    with pytest.raises(PropParameterError, match=f"name: {problem}"):
        FieldReader({"name": value}, "").text("name")


def test_text_rejects_a_missing_field() -> None:
    with pytest.raises(PropParameterError, match="name: missing"):
        FieldReader({}, "").text("name")


@pytest.mark.parametrize(("data", "expected"), [({}, True), ({"capped": False}, False)])
def test_flag(data: dict[str, Any], expected: bool) -> None:
    assert expected is FieldReader(data, "").flag("capped", True)


def test_flag_rejects_a_number() -> None:
    with pytest.raises(PropParameterError, match="capped: must be true or false"):
        FieldReader({"capped": 1}, "").flag("capped", True)


@pytest.mark.parametrize("value", [2, 2.0])
def test_number(value: float) -> None:
    assert 2.0 == FieldReader({"depth": value}, "").number("depth", (1.0, 3.0))


@pytest.mark.parametrize(
    ("value", "problem"),
    [
        (True, "must be a number"),
        ("2", "must be a number"),
        (math.nan, "must be finite"),
        (math.inf, "must be finite"),
        (0.5, "outside"),
        (3.5, "outside"),
    ],
)
def test_number_rejects(value: Any, problem: str) -> None:
    with pytest.raises(PropParameterError, match=f"depth: .*{problem}"):
        FieldReader({"depth": value}, "").number("depth", (1.0, 3.0))


@pytest.mark.parametrize(("data", "expected"), [({}, 12), ({"segments": 8}, 8), ({"segments": 8.0}, 8)])
def test_integer(data: dict[str, Any], expected: int) -> None:
    assert expected == FieldReader(data, "").integer("segments", (3, 64), 12)


def test_integer_rejects_a_fraction() -> None:
    with pytest.raises(PropParameterError, match="segments: must be a whole number, is 8.5"):
        FieldReader({"segments": 8.5}, "").integer("segments", (3, 64), 12)


def test_numbers() -> None:
    assert (1.0, 0.5) == FieldReader({"ratios": [1, 0.5]}, "").numbers("ratios", (1, 4), (0.0, 1.0))


def test_numbers_name_the_bad_entry() -> None:
    with pytest.raises(PropParameterError, match=r"ratios\[1\]: must be a number"):
        FieldReader({"ratios": [1, "x"]}, "").numbers("ratios", (1, 4), (0.0, 1.0))


def test_vectors() -> None:
    fields = FieldReader({"path": [[0, 0, 0], [1, 2, 3]]}, "")
    assert ((0.0, 0.0, 0.0), (1.0, 2.0, 3.0)) == fields.vectors("path", (2, 4), 3, (-10.0, 10.0))


@pytest.mark.parametrize("value", [[1, 2], [1, 2, 3, 4], "abc"])
def test_components_reject_the_wrong_count(value: Any) -> None:
    with pytest.raises(PropParameterError, match="size: must be a list of 3 numbers"):
        FieldReader(value, "size").components(3, (0.0, 10.0))


def test_components_name_the_bad_entry() -> None:
    with pytest.raises(PropParameterError, match=r"size\[2\]: 20.0 is outside"):
        FieldReader([1.0, 2.0, 20.0], "size").components(3, (0.0, 10.0))


@pytest.mark.parametrize(
    ("data", "expected"),
    [({}, (0.0, 0.0, 0.0)), ({"origin": [1, 2, 3]}, (1.0, 2.0, 3.0))],
)
def test_vector_with_default(data: dict[str, Any], expected: tuple[float, ...]) -> None:
    assert expected == FieldReader(data, "").vector("origin", 3, (-10.0, 10.0), (0.0, 0.0, 0.0))


def test_vector_without_default_is_required() -> None:
    with pytest.raises(PropParameterError, match=r"parts\[0\].size: missing"):
        FieldReader({}, "parts[0]").vector("size", 3, (0.0, 10.0))


def test_an_error_in_a_file_names_the_file_before_the_field() -> None:
    error = PropParameterError("parts[0].size", "missing").in_file("props/Bench.json")

    assert ("props/Bench.json: parts[0].size", "missing") == (error.field_path, error.problem)
    assert "props/Bench.json: parts[0].size: missing" == str(error)


@pytest.mark.parametrize("value", [10**400, -(10**400)], ids=["huge", "huge_negative"])
def test_number_rejects_a_whole_number_too_big_for_a_float(value: int) -> None:
    with pytest.raises(PropParameterError, match="size"):
        FieldReader({"size": value}, "").number("size", (0.0, 10.0))


@pytest.mark.parametrize("value", [3, 3.0, 128])
def test_whole_gives_an_int(value: float) -> None:
    result = FieldReader({"segments": value}, "").whole("segments", (3, 128))

    assert (value, int) == (result, type(result))


@pytest.mark.parametrize(("value", "problem"), [(8.5, "whole number"), (2, "segments"), (129, "segments")])
def test_whole_rejects(value: float, problem: str) -> None:
    with pytest.raises(PropParameterError, match=problem):
        FieldReader({"segments": value}, "").whole("segments", (3, 128))


def test_whole_rejects_a_missing_field() -> None:
    with pytest.raises(PropParameterError, match="segments: missing"):
        FieldReader({}, "").whole("segments", (3, 128))
