import pytest
import pytest_mock

from propgen.services.builders.boom_gate_parameter_reader import BoomGateParameterReader
from propgen.services.builders.builder_reader import BuilderReader, create_builder_reader
from propgen.services.params.field_reader import FieldReader, PropParameterError
from tests.helpers import boom_gate_fields

MODULE = "propgen.services.builders.builder_reader"


def test_read_builds_a_boom_gate(mocker: pytest_mock.MockerFixture) -> None:
    boom_gates = mocker.MagicMock(spec=BoomGateParameterReader)
    builder_class = mocker.patch(f"{MODULE}.BoomGateBuilder")
    fields = FieldReader(boom_gate_fields(), "builder")

    shapes = BuilderReader(boom_gates).read(fields)

    boom_gates.read.assert_called_once_with(fields)
    builder_class.assert_called_once_with(boom_gates.read.return_value)
    assert builder_class.return_value.build.return_value == shapes


def test_read_rejects_an_unknown_type(mocker: pytest_mock.MockerFixture) -> None:
    boom_gates = mocker.MagicMock(spec=BoomGateParameterReader)

    with pytest.raises(PropParameterError, match=r"builder.type: must be one of \['boom_gate'\], is fence"):
        BuilderReader(boom_gates).read(FieldReader(boom_gate_fields(type="fence"), "builder"))

    boom_gates.read.assert_not_called()


def test_read_rejects_a_missing_type(mocker: pytest_mock.MockerFixture) -> None:
    fields = boom_gate_fields()
    del fields["type"]

    with pytest.raises(PropParameterError, match="builder.type: missing"):
        BuilderReader(mocker.MagicMock(spec=BoomGateParameterReader)).read(FieldReader(fields, "builder"))


def test_create_builder_reader(mocker: pytest_mock.MockerFixture) -> None:
    reader_class = mocker.patch(f"{MODULE}.BuilderReader")
    boom_gate_reader_class = mocker.patch(f"{MODULE}.BoomGateParameterReader")

    assert reader_class.return_value == create_builder_reader()

    reader_class.assert_called_once_with(boom_gate_reader_class.return_value)
