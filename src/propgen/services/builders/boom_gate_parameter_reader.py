from propgen.constants import (
    BOOM_GATE_KEYS,
    BOOM_GATE_PIECE_KEY,
    BOOM_GATE_PIECES,
    BOOM_GATE_PRONG_THICKNESS,
    PART_COUNT_LIMITS,
    SIZE_LIMITS,
)
from propgen.services.builders.boom_gate_parameters import BoomGateParameters
from propgen.services.params.field_reader import FieldReader, PropParameterError


class BoomGateParameterReader:
    def read(self, fields: FieldReader) -> BoomGateParameters:
        fields.reject_unknown(BOOM_GATE_KEYS)
        parameters = BoomGateParameters(
            piece=self._piece(fields),
            arm_length=fields.number("arm_length", SIZE_LIMITS),
            arm_height=fields.number("arm_height", SIZE_LIMITS),
            arm_thickness=fields.number("arm_thickness", SIZE_LIMITS),
            band_length=fields.number("band_length", SIZE_LIMITS),
            housing_size=fields.number("housing_size", SIZE_LIMITS),
            rest_post_size=fields.number("rest_post_size", SIZE_LIMITS),
            footing_height=fields.number("footing_height", SIZE_LIMITS),
        )
        self._check_bands(fields, parameters)
        self._check_heights(fields, parameters)
        self._check_rest_post(fields, parameters)
        return parameters

    @staticmethod
    def _piece(fields: FieldReader) -> str:
        piece = fields.text(BOOM_GATE_PIECE_KEY)
        if piece not in BOOM_GATE_PIECES:
            raise PropParameterError(fields.child_path(BOOM_GATE_PIECE_KEY), f"must be one of {list(BOOM_GATE_PIECES)}")
        return piece

    @staticmethod
    def _check_bands(fields: FieldReader, parameters: BoomGateParameters) -> None:
        if parameters.band_length > parameters.arm_length:
            raise PropParameterError(fields.child_path("band_length"), "must not be longer than arm_length")
        if parameters.band_count > PART_COUNT_LIMITS[1]:
            raise PropParameterError(
                fields.child_path("band_length"),
                f"gives {parameters.band_count} bands, more than {PART_COUNT_LIMITS[1]}",
            )

    @staticmethod
    def _check_heights(fields: FieldReader, parameters: BoomGateParameters) -> None:
        if parameters.arm_underside <= parameters.footing_height:
            raise PropParameterError(
                fields.child_path("arm_height"),
                "must put the underside of the arm above footing_height",
            )

    @staticmethod
    def _check_rest_post(fields: FieldReader, parameters: BoomGateParameters) -> None:
        if parameters.rest_post_size < parameters.arm_thickness + 2.0 * BOOM_GATE_PRONG_THICKNESS:
            raise PropParameterError(
                fields.child_path("rest_post_size"),
                f"must be at least arm_thickness + {2.0 * BOOM_GATE_PRONG_THICKNESS} to hold the arm",
            )
