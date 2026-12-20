from propgen.constants import (
    BOOM_GATE_BUILDER,
    BOULDER_BUILDER,
    BUILDER_TYPE_KEY,
    BUILDER_TYPES,
    CUT_FACE_BUILDER,
    FENCE_BUILDER,
    SIGN_BUILDER,
)
from propgen.services.builders.boom_gate_builder import BoomGateBuilder
from propgen.services.builders.boom_gate_parameter_reader import BoomGateParameterReader
from propgen.services.builders.boulder_builder import BoulderBuilder
from propgen.services.builders.boulder_parameter_reader import BoulderParameterReader
from propgen.services.builders.cut_face_builder import CutFaceBuilder
from propgen.services.builders.cut_face_parameter_reader import CutFaceParameterReader
from propgen.services.builders.fence_builder import FenceBuilder
from propgen.services.builders.fence_parameter_reader import FenceParameterReader
from propgen.services.builders.sign_builder import SignBuilder
from propgen.services.builders.sign_parameter_reader import SignParameterReader
from propgen.services.params.field_reader import FieldReader, PropParameterError
from propgen.services.params.prop_parameters import PropShapes


class BuilderReader:
    def __init__(
        self,
        boom_gates: BoomGateParameterReader,
        signs: SignParameterReader,
        cut_faces: CutFaceParameterReader,
        fences: FenceParameterReader,
        boulders: BoulderParameterReader,
    ) -> None:
        self._boom_gates = boom_gates
        self._signs = signs
        self._cut_faces = cut_faces
        self._fences = fences
        self._boulders = boulders

    def read(self, fields: FieldReader) -> PropShapes:
        kind = fields.text(BUILDER_TYPE_KEY)
        if kind == BOULDER_BUILDER:
            return BoulderBuilder(self._boulders.read(fields)).build()
        if kind == SIGN_BUILDER:
            return SignBuilder(self._signs.read(fields)).build()
        if kind == CUT_FACE_BUILDER:
            return CutFaceBuilder(self._cut_faces.read(fields)).build()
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
        CutFaceParameterReader(),
        FenceParameterReader(),
        BoulderParameterReader(),
    )
