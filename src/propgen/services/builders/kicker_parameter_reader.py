from propgen.constants import KICKER_KEYS, KICKER_LIP_ANGLE_LIMITS, KICKER_SIZE_LIMITS
from propgen.services.builders.kicker_parameters import KickerParameters
from propgen.services.params.field_reader import FieldReader


class KickerParameterReader:
    def read(self, fields: FieldReader) -> KickerParameters:
        fields.reject_unknown(KICKER_KEYS)
        return KickerParameters(
            height=fields.number("height", KICKER_SIZE_LIMITS),
            lip_angle=fields.number("lip_angle", KICKER_LIP_ANGLE_LIMITS),
            width=fields.number("width", KICKER_SIZE_LIMITS),
        )
