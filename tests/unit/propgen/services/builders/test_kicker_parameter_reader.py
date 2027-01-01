from typing import Any

import pytest

from propgen.services.builders.kicker_parameter_reader import KickerParameterReader
from propgen.services.builders.kicker_parameters import KickerParameters
from propgen.services.params.field_reader import FieldReader, PropParameterError
from tests.constants import KICKER_BAD_FIELDS
from tests.helpers import kicker_fields


def read(**overrides: Any) -> KickerParameters:
    return KickerParameterReader().read(FieldReader(kicker_fields(**overrides), "builder"))


def test_read_gives_every_field() -> None:
    assert KickerParameters(height=1.4, lip_angle=40.0, width=3.0) == read()


@pytest.mark.parametrize(("height", "lip_angle", "width"), [(0.1, 5.0, 0.1), (10.0, 80.0, 10.0)])
def test_read_accepts_both_ends_of_every_range(height: float, lip_angle: float, width: float) -> None:
    assert KickerParameters(height, lip_angle, width) == read(height=height, lip_angle=lip_angle, width=width)


@pytest.mark.parametrize(("key", "value"), KICKER_BAD_FIELDS)
def test_read_rejects_a_bad_value(key: str, value: Any) -> None:
    with pytest.raises(PropParameterError, match=f"builder.{key}"):
        read(**{key: value})


@pytest.mark.parametrize("key", ["height", "lip_angle", "width"])
def test_read_rejects_a_missing_field(key: str) -> None:
    fields = kicker_fields()
    del fields[key]

    with pytest.raises(PropParameterError, match=f"builder.{key}: missing"):
        KickerParameterReader().read(FieldReader(fields, "builder"))


def test_read_rejects_an_unknown_field() -> None:
    with pytest.raises(PropParameterError, match="colour"):
        read(colour="red")
