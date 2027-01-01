from propgen.constants import (
    BOULDER_BEVEL_LIMITS,
    BOULDER_CUT_LIMITS,
    BOULDER_FLATNESS_LIMITS,
    BOULDER_KEYS,
    BOULDER_NOISE_LIMITS,
    BOULDER_POINT_LIMITS,
    BOULDER_SUBDIVISION_LIMITS,
    SEED_LIMITS,
    SIZE_LIMITS,
)
from propgen.services.builders.boulder_parameters import BoulderParameters
from propgen.services.params.field_reader import FieldReader


class BoulderParameterReader:
    def read(self, fields: FieldReader) -> BoulderParameters:
        fields.reject_unknown(BOULDER_KEYS)
        return BoulderParameters(
            seed=fields.whole("seed", SEED_LIMITS),
            size=fields.number("size", SIZE_LIMITS),
            flatness=fields.number("flatness", BOULDER_FLATNESS_LIMITS),
            points=fields.whole("points", BOULDER_POINT_LIMITS),
            cuts=fields.whole("cuts", BOULDER_CUT_LIMITS),
            bevel=fields.number("bevel", BOULDER_BEVEL_LIMITS),
            noise=fields.number("noise", BOULDER_NOISE_LIMITS),
            subdivisions=fields.whole("subdivisions", BOULDER_SUBDIVISION_LIMITS),
        )
