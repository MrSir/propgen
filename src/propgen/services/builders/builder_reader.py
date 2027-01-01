from propgen.constants import (
    ASSEMBLY_BUILDER,
    BOOM_GATE_BUILDER,
    BOULDER_BUILDER,
    BUILDER_TYPE_KEY,
    BUILDER_TYPES,
    FENCE_BUILDER,
    KICKER_BUILDER,
    QUARRY_BLOCK_BUILDER,
    SIGN_BUILDER,
)
from propgen.services.builders.assembly_builder import AssemblyBuilder
from propgen.services.builders.assembly_parameter_reader import AssemblyParameterReader
from propgen.services.builders.boom_gate_builder import BoomGateBuilder
from propgen.services.builders.boom_gate_parameter_reader import BoomGateParameterReader
from propgen.services.builders.boulder_builder import BoulderBuilder
from propgen.services.builders.boulder_parameter_reader import BoulderParameterReader
from propgen.services.builders.fence_builder import FenceBuilder
from propgen.services.builders.fence_parameter_reader import FenceParameterReader
from propgen.services.builders.kicker_builder import KickerBuilder
from propgen.services.builders.kicker_parameter_reader import KickerParameterReader
from propgen.services.builders.quarry_block_builder import QuarryBlockBuilder
from propgen.services.builders.quarry_block_parameter_reader import QuarryBlockParameterReader
from propgen.services.builders.sign_builder import SignBuilder
from propgen.services.builders.sign_parameter_reader import SignParameterReader
from propgen.services.params.field_reader import FieldReader, PropParameterError
from propgen.services.params.prop_parameters import PropShapes


class BuilderReader:
    def __init__(
        self,
        boom_gates: BoomGateParameterReader,
        signs: SignParameterReader,
        fences: FenceParameterReader,
        boulders: BoulderParameterReader,
        assemblies: AssemblyParameterReader,
        kickers: KickerParameterReader,
        quarry_blocks: QuarryBlockParameterReader,
    ) -> None:
        self._boom_gates = boom_gates
        self._signs = signs
        self._fences = fences
        self._boulders = boulders
        self._assemblies = assemblies
        self._kickers = kickers
        self._quarry_blocks = quarry_blocks

    def read(self, fields: FieldReader) -> PropShapes:
        kind = fields.text(BUILDER_TYPE_KEY)
        if kind == ASSEMBLY_BUILDER:
            return AssemblyBuilder(self._assemblies.read(fields)).build()
        if kind == BOULDER_BUILDER:
            return BoulderBuilder(self._boulders.read(fields)).build()
        if kind == KICKER_BUILDER:
            return KickerBuilder(self._kickers.read(fields)).build()
        if kind == QUARRY_BLOCK_BUILDER:
            return QuarryBlockBuilder(self._quarry_blocks.read(fields)).build()
        if kind == SIGN_BUILDER:
            return SignBuilder(self._signs.read(fields)).build()
        if kind == FENCE_BUILDER:
            return FenceBuilder(self._fences.read(fields)).build()
        if kind != BOOM_GATE_BUILDER:
            raise PropParameterError(
                fields.child_path(BUILDER_TYPE_KEY), f"must be one of {list(BUILDER_TYPES)}, is {kind}"
            )
        return BoomGateBuilder(self._boom_gates.read(fields)).build()


def create_builder_reader() -> BuilderReader:
    return BuilderReader(
        BoomGateParameterReader(),
        SignParameterReader(),
        FenceParameterReader(),
        BoulderParameterReader(),
        AssemblyParameterReader(),
        KickerParameterReader(),
        QuarryBlockParameterReader(),
    )
