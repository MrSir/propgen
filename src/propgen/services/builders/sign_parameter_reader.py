from propgen.constants import (
    SIGN_BEND_LIMITS,
    SIGN_KEYS,
    SIGN_MAX_BEND_RATIO,
    SIGN_PIECE_KEY,
    SIGN_PIECES,
    SIGN_POST_DOUBLE,
    SIZE_LIMITS,
)
from propgen.services.builders.sign_parameters import SignParameters
from propgen.services.params.field_reader import FieldReader, PropParameterError


class SignParameterReader:
    def read(self, fields: FieldReader) -> SignParameters:
        fields.reject_unknown(SIGN_KEYS)
        parameters = SignParameters(
            piece=self._piece(fields),
            board_width=fields.number("board_width", SIZE_LIMITS),
            board_height=fields.number("board_height", SIZE_LIMITS),
            board_thickness=fields.number("board_thickness", SIZE_LIMITS),
            board_bend=fields.number("board_bend", SIGN_BEND_LIMITS),
            post_height=fields.number("post_height", SIZE_LIMITS),
            post_radius=fields.number("post_radius", SIZE_LIMITS),
            post_spacing=fields.number("post_spacing", SIZE_LIMITS),
        )
        self._check_bend(fields, parameters)
        self._check_spacing(fields, parameters)
        return parameters

    @staticmethod
    def _piece(fields: FieldReader) -> str:
        piece = fields.text(SIGN_PIECE_KEY)
        if piece not in SIGN_PIECES:
            raise PropParameterError(fields.child_path(SIGN_PIECE_KEY), f"must be one of {list(SIGN_PIECES)}")
        return piece

    @staticmethod
    def _check_bend(fields: FieldReader, parameters: SignParameters) -> None:
        if parameters.board_bend > parameters.board_width * SIGN_MAX_BEND_RATIO:
            raise PropParameterError(
                fields.child_path("board_bend"), f"must be at most {SIGN_MAX_BEND_RATIO} of board_width"
            )

    @staticmethod
    def _check_spacing(fields: FieldReader, parameters: SignParameters) -> None:
        if parameters.piece == SIGN_POST_DOUBLE and parameters.post_spacing < 2.0 * parameters.post_radius:
            raise PropParameterError(fields.child_path("post_spacing"), "must be at least twice post_radius")
