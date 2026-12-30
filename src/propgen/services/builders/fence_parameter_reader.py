from propgen.constants import (
    DEFAULT_SEGMENTS,
    FENCE_EMBED_LIMITS,
    FENCE_KEYS,
    FENCE_LEAN_LIMITS,
    FENCE_MAX_BEND_RATIO,
    FENCE_MAX_OVERLAP_RATIO,
    FENCE_OVERLAP_LIMITS,
    FENCE_PIECE_KEY,
    FENCE_PIECES,
    FENCE_POST_EMBED_KEY,
    FENCE_RAIL_COUNT_LIMITS,
    FENCE_RAIL_HEIGHTS_KEY,
    FENCE_SAG_LIMITS,
    SEGMENT_LIMITS,
    SIZE_LIMITS,
)
from propgen.services.builders.fence_parameters import FenceParameters
from propgen.services.params.field_reader import FieldReader, PropParameterError
from propgen.services.primitives.tube_path import TubePath


class FenceParameterReader:
    def read(self, fields: FieldReader) -> FenceParameters:
        fields.reject_unknown(FENCE_KEYS)
        parameters = FenceParameters(
            piece=self._piece(fields),
            span_length=fields.number("span_length", SIZE_LIMITS),
            post_height=fields.number("post_height", SIZE_LIMITS),
            post_radius=fields.number("post_radius", SIZE_LIMITS),
            rail_radius=fields.number("rail_radius", SIZE_LIMITS),
            post_segments=fields.integer("post_segments", SEGMENT_LIMITS, DEFAULT_SEGMENTS),
            rail_segments=fields.integer("rail_segments", SEGMENT_LIMITS, DEFAULT_SEGMENTS),
            rail_heights=fields.numbers(FENCE_RAIL_HEIGHTS_KEY, FENCE_RAIL_COUNT_LIMITS, SIZE_LIMITS),
            end_overlap=fields.number("end_overlap", FENCE_OVERLAP_LIMITS),
            sag=fields.number("sag", FENCE_SAG_LIMITS),
            lean=fields.number("lean", FENCE_LEAN_LIMITS),
            post_embed=fields.number(FENCE_POST_EMBED_KEY, FENCE_EMBED_LIMITS),
        )
        self._check_bend(fields, parameters)
        self._check_overlap(fields, parameters)
        self._check_rails(fields, parameters)
        self._check_rail_radius(fields, parameters)
        return parameters

    @staticmethod
    def _piece(fields: FieldReader) -> str:
        piece = fields.text(FENCE_PIECE_KEY)
        if piece not in FENCE_PIECES:
            raise PropParameterError(fields.child_path(FENCE_PIECE_KEY), f"must be one of {list(FENCE_PIECES)}")
        return piece

    @staticmethod
    def _check_bend(fields: FieldReader, parameters: FenceParameters) -> None:
        limit = parameters.span_length * FENCE_MAX_BEND_RATIO
        for key, value in (("sag", parameters.sag), ("lean", parameters.lean)):
            if abs(value) > limit:
                raise PropParameterError(
                    fields.child_path(key), f"must be at most {FENCE_MAX_BEND_RATIO} of span_length"
                )

    @staticmethod
    def _check_overlap(fields: FieldReader, parameters: FenceParameters) -> None:
        if parameters.end_overlap > parameters.span_length * FENCE_MAX_OVERLAP_RATIO:
            raise PropParameterError(
                fields.child_path("end_overlap"), f"must be at most {FENCE_MAX_OVERLAP_RATIO} of span_length"
            )

    @staticmethod
    def _check_rails(fields: FieldReader, parameters: FenceParameters) -> None:
        heights = parameters.rail_heights
        path = fields.child_path(FENCE_RAIL_HEIGHTS_KEY)
        if any(upper - lower < 2.0 * parameters.rail_radius for lower, upper in zip(heights, heights[1:])):
            raise PropParameterError(path, "must rise by at least twice rail_radius")
        if heights[0] - parameters.sag - parameters.rail_radius <= 0.0:
            raise PropParameterError(path, "the lowest rail must stay above the ground")
        if heights[-1] + parameters.rail_radius > parameters.post_height:
            raise PropParameterError(path, "the top rail must not reach above post_height")

    @staticmethod
    def _check_rail_radius(fields: FieldReader, parameters: FenceParameters) -> None:
        path = TubePath(parameters.rail_path(parameters.rail_heights[0]))
        if path.folds(parameters.rail_radius, parameters.rail_segments):
            raise PropParameterError(fields.child_path("rail_radius"), "is too large for the bend of the rails")
