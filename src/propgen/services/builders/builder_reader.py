from propgen.constants import BOOM_GATE_BUILDER, BUILDER_TYPE_KEY, BUILDER_TYPES, SIGN_BUILDER
from propgen.services.builders.boom_gate_builder import BoomGateBuilder
from propgen.services.builders.boom_gate_parameter_reader import BoomGateParameterReader
from propgen.services.builders.sign_builder import SignBuilder
from propgen.services.builders.sign_parameter_reader import SignParameterReader
from propgen.services.params.field_reader import FieldReader, PropParameterError
from propgen.services.params.prop_parameters import PropShapes


class BuilderReader:
    def __init__(self, boom_gates: BoomGateParameterReader, signs: SignParameterReader) -> None:
        self._boom_gates = boom_gates
        self._signs = signs

    def read(self, fields: FieldReader) -> PropShapes:
        kind = fields.text(BUILDER_TYPE_KEY)
        if kind == SIGN_BUILDER:
            return SignBuilder(self._signs.read(fields)).build()
        if kind != BOOM_GATE_BUILDER:
            raise PropParameterError(
                fields.child_path(BUILDER_TYPE_KEY), f"must be one of {list(BUILDER_TYPES)}, is {kind}"
            )
        return BoomGateBuilder(self._boom_gates.read(fields)).build()


def create_builder_reader() -> BuilderReader:
    return BuilderReader(BoomGateParameterReader(), SignParameterReader())
