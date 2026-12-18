from propgen.constants import (
    CUT_FACE_CORNER_LIMITS,
    CUT_FACE_EDGE_MARGIN_LIMITS,
    CUT_FACE_FRACTURE_LIMITS,
    CUT_FACE_KEYS,
    CUT_FACE_LEAN_LIMITS,
    CUT_FACE_PIECE_KEY,
    CUT_FACE_PIECES,
    CUT_FACE_SEED_LIMITS,
    CUT_FACE_TOE_LEAN_LIMITS,
    SIZE_LIMITS,
)
from propgen.services.builders.cut_face_parameters import CutFaceParameters
from propgen.services.params.field_reader import FieldReader, Limits, PropParameterError


class CutFaceParameterReader:
    def read(self, fields: FieldReader) -> CutFaceParameters:
        fields.reject_unknown(CUT_FACE_KEYS)
        parameters = CutFaceParameters(
            piece=self._piece(fields),
            seed=int(fields.number("seed", (float(CUT_FACE_SEED_LIMITS[0]), float(CUT_FACE_SEED_LIMITS[1])))),
            width=fields.number("width", SIZE_LIMITS),
            height=fields.number("height", SIZE_LIMITS),
            depth=fields.number("depth", SIZE_LIMITS),
            edge_margin=fields.number("edge_margin", CUT_FACE_EDGE_MARGIN_LIMITS),
            lean=fields.number("lean", CUT_FACE_LEAN_LIMITS),
            bedding_spacing=fields.number("bedding_spacing", SIZE_LIMITS),
            drill_spacing=fields.number("drill_spacing", SIZE_LIMITS),
            fracture=fields.number("fracture", CUT_FACE_FRACTURE_LIMITS),
            corner_degrees=fields.number("corner_degrees", CUT_FACE_CORNER_LIMITS),
            collision_width=fields.number("collision_width", SIZE_LIMITS),
            skirt_depth=fields.number("skirt_depth", SIZE_LIMITS),
            toe_height=self._optional(fields, "toe_height", SIZE_LIMITS),
            toe_ground=self._optional(fields, "toe_ground", SIZE_LIMITS),
            toe_lean_degrees=self._optional(fields, "toe_lean_degrees", CUT_FACE_TOE_LEAN_LIMITS),
        )
        self._check_bedding(fields, parameters)
        return parameters

    @staticmethod
    def _optional(fields: FieldReader, key: str, limits: Limits) -> float:
        return fields.number(key, limits) if fields.has(key) else 0.0

    @staticmethod
    def _piece(fields: FieldReader) -> str:
        piece = fields.text(CUT_FACE_PIECE_KEY)
        if piece not in CUT_FACE_PIECES:
            raise PropParameterError(fields.child_path(CUT_FACE_PIECE_KEY), f"must be one of {list(CUT_FACE_PIECES)}")
        return piece

    @staticmethod
    def _check_bedding(fields: FieldReader, parameters: CutFaceParameters) -> None:
        if parameters.bedding_spacing > parameters.height:
            raise PropParameterError(fields.child_path("bedding_spacing"), "must be at most height")
