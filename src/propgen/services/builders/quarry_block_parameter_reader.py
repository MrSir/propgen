from propgen.constants import (
    QUARRY_BLOCK_KEYS,
    QUARRY_BLOCK_MAX_EDGE_RADIUS_RATIO,
    QUARRY_BLOCK_MAX_UNEVENNESS_RATIO,
    QUARRY_BLOCK_SIZE_KEYS,
    QUARRY_BLOCK_SIZE_LIMITS,
    SEED_LIMITS,
)
from propgen.services.builders.quarry_block_parameters import QuarryBlockParameters
from propgen.services.params.field_reader import FieldReader


class QuarryBlockParameterReader:
    def read(self, fields: FieldReader) -> QuarryBlockParameters:
        fields.reject_unknown(QUARRY_BLOCK_KEYS)
        length, width, height, depth = (fields.number(key, QUARRY_BLOCK_SIZE_LIMITS) for key in QUARRY_BLOCK_SIZE_KEYS)
        smallest = min(length, width, height + depth)
        return QuarryBlockParameters(
            seed=fields.whole("seed", SEED_LIMITS),
            length=length,
            width=width,
            height=height,
            depth=depth,
            edge_radius=fields.number("edge_radius", (0.0, smallest * QUARRY_BLOCK_MAX_EDGE_RADIUS_RATIO)),
            unevenness=fields.number("unevenness", (0.0, height * QUARRY_BLOCK_MAX_UNEVENNESS_RATIO)),
        )
