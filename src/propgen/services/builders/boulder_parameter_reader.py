from propgen.constants import (
    BOULDER_BEVEL_LIMITS,
    BOULDER_CUT_LIMITS,
    BOULDER_FLATNESS_LIMITS,
    BOULDER_KEYS,
    BOULDER_NOISE_LIMITS,
    BOULDER_POINT_LIMITS,
    BOULDER_SEED_LIMITS,
    BOULDER_SUBDIVISION_LIMITS,
    SIZE_LIMITS,
)
from propgen.services.builders.boulder_parameters import BoulderParameters
from propgen.services.params.field_reader import FieldReader, PropParameterError


class BoulderParameterReader:
    def read(self, fields: FieldReader) -> BoulderParameters:
        fields.reject_unknown(BOULDER_KEYS)
        return BoulderParameters(
            seed=self._whole(fields, "seed", BOULDER_SEED_LIMITS),
            size=fields.number("size", SIZE_LIMITS),
            flatness=fields.number("flatness", BOULDER_FLATNESS_LIMITS),
            points=self._whole(fields, "points", BOULDER_POINT_LIMITS),
            cuts=self._whole(fields, "cuts", BOULDER_CUT_LIMITS),
            bevel=fields.number("bevel", BOULDER_BEVEL_LIMITS),
            noise=fields.number("noise", BOULDER_NOISE_LIMITS),
            subdivisions=self._whole(fields, "subdivisions", BOULDER_SUBDIVISION_LIMITS),
        )

    @staticmethod
    def _whole(fields: FieldReader, key: str, limits: tuple[int, int]) -> int:
        value = fields.number(key, (float(limits[0]), float(limits[1])))
        if not value.is_integer():
            raise PropParameterError(fields.child_path(key), f"must be a whole number, is {value}")
        return int(value)
