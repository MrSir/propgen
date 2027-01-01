import pytest
import pytest_mock

from propgen.services.builders.assembly_parameter_reader import AssemblyParameterReader
from propgen.services.builders.boom_gate_parameter_reader import BoomGateParameterReader
from propgen.services.builders.boulder_parameter_reader import BoulderParameterReader
from propgen.services.builders.builder_reader import BuilderReader, create_builder_reader
from propgen.services.builders.fence_parameter_reader import FenceParameterReader
from propgen.services.builders.kicker_parameter_reader import KickerParameterReader
from propgen.services.builders.quarry_block_parameter_reader import QuarryBlockParameterReader
from propgen.services.builders.sign_parameter_reader import SignParameterReader
from propgen.services.params.field_reader import FieldReader, PropParameterError
from tests.helpers import (
    assembly_fields,
    boom_gate_fields,
    boulder_fields,
    box_piece,
    fence_fields,
    kicker_fields,
    quarry_block_fields,
    sign_fields,
)

MODULE = "propgen.services.builders.builder_reader"


def test_read_builds_a_boom_gate(mocker: pytest_mock.MockerFixture) -> None:
    boom_gates = mocker.MagicMock(spec=BoomGateParameterReader)
    builder_class = mocker.patch(f"{MODULE}.BoomGateBuilder")
    fields = FieldReader(boom_gate_fields(), "builder")

    shapes = BuilderReader(
        boom_gates,
        mocker.MagicMock(spec=SignParameterReader),
        mocker.MagicMock(spec=FenceParameterReader),
        mocker.MagicMock(spec=BoulderParameterReader),
        mocker.MagicMock(spec=AssemblyParameterReader),
        mocker.MagicMock(spec=KickerParameterReader),
        mocker.MagicMock(spec=QuarryBlockParameterReader),
    ).read(fields)

    boom_gates.read.assert_called_once_with(fields)
    builder_class.assert_called_once_with(boom_gates.read.return_value)
    assert builder_class.return_value.build.return_value == shapes


def test_read_builds_a_sign(mocker: pytest_mock.MockerFixture) -> None:
    boom_gates = mocker.MagicMock(spec=BoomGateParameterReader)
    signs = mocker.MagicMock(spec=SignParameterReader)
    builder_class = mocker.patch(f"{MODULE}.SignBuilder")
    fields = FieldReader(sign_fields(), "builder")

    shapes = BuilderReader(
        boom_gates,
        signs,
        mocker.MagicMock(spec=FenceParameterReader),
        mocker.MagicMock(spec=BoulderParameterReader),
        mocker.MagicMock(spec=AssemblyParameterReader),
        mocker.MagicMock(spec=KickerParameterReader),
        mocker.MagicMock(spec=QuarryBlockParameterReader),
    ).read(fields)

    signs.read.assert_called_once_with(fields)
    builder_class.assert_called_once_with(signs.read.return_value)
    assert builder_class.return_value.build.return_value == shapes
    boom_gates.read.assert_not_called()


def test_read_builds_a_fence(mocker: pytest_mock.MockerFixture) -> None:
    boom_gates = mocker.MagicMock(spec=BoomGateParameterReader)
    signs = mocker.MagicMock(spec=SignParameterReader)
    fences = mocker.MagicMock(spec=FenceParameterReader)
    builder_class = mocker.patch(f"{MODULE}.FenceBuilder")
    fields = FieldReader(fence_fields(), "builder")

    shapes = BuilderReader(
        boom_gates,
        signs,
        fences,
        mocker.MagicMock(spec=BoulderParameterReader),
        mocker.MagicMock(spec=AssemblyParameterReader),
        mocker.MagicMock(spec=KickerParameterReader),
        mocker.MagicMock(spec=QuarryBlockParameterReader),
    ).read(fields)

    fences.read.assert_called_once_with(fields)
    builder_class.assert_called_once_with(fences.read.return_value)
    assert builder_class.return_value.build.return_value == shapes
    boom_gates.read.assert_not_called()
    signs.read.assert_not_called()


def test_read_builds_a_boulder(mocker: pytest_mock.MockerFixture) -> None:
    boom_gates = mocker.MagicMock(spec=BoomGateParameterReader)
    fences = mocker.MagicMock(spec=FenceParameterReader)
    boulders = mocker.MagicMock(spec=BoulderParameterReader)
    builder_class = mocker.patch(f"{MODULE}.BoulderBuilder")
    fields = FieldReader(boulder_fields(), "builder")

    shapes = BuilderReader(
        boom_gates,
        mocker.MagicMock(spec=SignParameterReader),
        fences,
        boulders,
        mocker.MagicMock(spec=AssemblyParameterReader),
        mocker.MagicMock(spec=KickerParameterReader),
        mocker.MagicMock(spec=QuarryBlockParameterReader),
    ).read(fields)

    boulders.read.assert_called_once_with(fields)
    builder_class.assert_called_once_with(boulders.read.return_value)
    assert builder_class.return_value.build.return_value == shapes
    boom_gates.read.assert_not_called()
    fences.read.assert_not_called()


def test_read_rejects_an_unknown_type(mocker: pytest_mock.MockerFixture) -> None:
    boom_gates = mocker.MagicMock(spec=BoomGateParameterReader)

    with pytest.raises(
        PropParameterError,
        match=r"builder.type: must be one of \['boom_gate', 'sign', 'fence', 'boulder', 'assembly', "
        r"'kicker', 'quarry_block'\], is hedge",
    ):
        BuilderReader(
            boom_gates,
            mocker.MagicMock(spec=SignParameterReader),
            mocker.MagicMock(spec=FenceParameterReader),
            mocker.MagicMock(spec=BoulderParameterReader),
            mocker.MagicMock(spec=AssemblyParameterReader),
            mocker.MagicMock(spec=KickerParameterReader),
            mocker.MagicMock(spec=QuarryBlockParameterReader),
        ).read(FieldReader(boom_gate_fields(type="hedge"), "builder"))

    boom_gates.read.assert_not_called()


def test_read_rejects_a_missing_type(mocker: pytest_mock.MockerFixture) -> None:
    fields = boom_gate_fields()
    del fields["type"]

    with pytest.raises(PropParameterError, match="builder.type: missing"):
        BuilderReader(
            mocker.MagicMock(spec=BoomGateParameterReader),
            mocker.MagicMock(spec=SignParameterReader),
            mocker.MagicMock(spec=FenceParameterReader),
            mocker.MagicMock(spec=BoulderParameterReader),
            mocker.MagicMock(spec=AssemblyParameterReader),
            mocker.MagicMock(spec=KickerParameterReader),
            mocker.MagicMock(spec=QuarryBlockParameterReader),
        ).read(FieldReader(fields, "builder"))


def test_create_builder_reader(mocker: pytest_mock.MockerFixture) -> None:
    reader_class = mocker.patch(f"{MODULE}.BuilderReader")
    boom_gate_reader_class = mocker.patch(f"{MODULE}.BoomGateParameterReader")
    sign_reader_class = mocker.patch(f"{MODULE}.SignParameterReader")

    fence_reader_class = mocker.patch(f"{MODULE}.FenceParameterReader")
    boulder_reader_class = mocker.patch(f"{MODULE}.BoulderParameterReader")
    assembly_reader_class = mocker.patch(f"{MODULE}.AssemblyParameterReader")
    kicker_reader_class = mocker.patch(f"{MODULE}.KickerParameterReader")
    quarry_block_reader_class = mocker.patch(f"{MODULE}.QuarryBlockParameterReader")

    assert reader_class.return_value == create_builder_reader()

    reader_class.assert_called_once_with(
        boom_gate_reader_class.return_value,
        sign_reader_class.return_value,
        fence_reader_class.return_value,
        boulder_reader_class.return_value,
        assembly_reader_class.return_value,
        kicker_reader_class.return_value,
        quarry_block_reader_class.return_value,
    )


def test_read_builds_an_assembly(mocker: pytest_mock.MockerFixture) -> None:
    others = [
        mocker.MagicMock(spec=reader)
        for reader in (
            BoomGateParameterReader,
            SignParameterReader,
            FenceParameterReader,
            BoulderParameterReader,
            KickerParameterReader,
            QuarryBlockParameterReader,
        )
    ]
    assemblies = mocker.MagicMock(spec=AssemblyParameterReader)
    builder_class = mocker.patch(f"{MODULE}.AssemblyBuilder")
    fields = FieldReader(assembly_fields(box_piece()), "builder")

    shapes = BuilderReader(
        others[0],
        others[1],
        others[2],
        others[3],
        assemblies,
        others[4],
        others[5],
    ).read(fields)

    assemblies.read.assert_called_once_with(fields)
    builder_class.assert_called_once_with(assemblies.read.return_value)
    assert builder_class.return_value.build.return_value == shapes
    for other in others:
        other.read.assert_not_called()


@pytest.mark.parametrize(
    ("data", "builder_name", "position"),
    [(kicker_fields(), "KickerBuilder", 5), (quarry_block_fields(), "QuarryBlockBuilder", 6)],
)
def test_read_builds_an_obstacle(
    data: dict, builder_name: str, position: int, mocker: pytest_mock.MockerFixture
) -> None:
    readers = [
        mocker.MagicMock(spec=reader)
        for reader in (
            BoomGateParameterReader,
            SignParameterReader,
            FenceParameterReader,
            BoulderParameterReader,
            AssemblyParameterReader,
            KickerParameterReader,
            QuarryBlockParameterReader,
        )
    ]
    builder_class = mocker.patch(f"{MODULE}.{builder_name}")
    fields = FieldReader(data, "builder")

    shapes = BuilderReader(*readers).read(fields)

    readers[position].read.assert_called_once_with(fields)
    builder_class.assert_called_once_with(readers[position].read.return_value)
    assert builder_class.return_value.build.return_value == shapes
    for index, reader in enumerate(readers):
        if index != position:
            reader.read.assert_not_called()
