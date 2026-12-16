import math
import random

from propgen.constants import (
    CUT_FACE_BASE_RELIEF_RATIO,
    CUT_FACE_BED_STEP_RATIO,
    CUT_FACE_BED_STREAM,
    CUT_FACE_DRILL_DEPTH,
    CUT_FACE_DRILL_POSITION_RANGE,
    CUT_FACE_DRILL_PROBABILITY,
    CUT_FACE_DRILL_PROFILE_STEPS,
    CUT_FACE_DRILL_STREAM,
    CUT_FACE_DRILL_WIDTH_RATIO,
    CUT_FACE_NOISE_CELL,
    CUT_FACE_NOISE_RATIO,
    CUT_FACE_NOISE_STREAM,
)
from propgen.services.builders.cut_face_parameters import CutFaceParameters


class CutFaceRelief:
    def __init__(self, parameters: CutFaceParameters, bed_count: int) -> None:
        self._parameters = parameters
        self._bed_height = parameters.height / bed_count
        self._columns = math.ceil(parameters.width / CUT_FACE_NOISE_CELL) + 2
        self._rows = math.ceil(parameters.height / CUT_FACE_NOISE_CELL) + 2
        self._noise = self._lattice(CUT_FACE_NOISE_STREAM, self._columns * self._rows)
        self._beds = self._lattice(CUT_FACE_BED_STREAM, bed_count)
        self._drill_lines = self._drill_positions()

    def at(self, along: float, z: float, bed: int, bed_fraction: float) -> float:
        parameters = self._parameters
        base = CUT_FACE_BASE_RELIEF_RATIO + parameters.fracture * (
            CUT_FACE_BED_STEP_RATIO * self._beds[bed] + CUT_FACE_NOISE_RATIO * self._noise_at(along, z)
        )
        relief = parameters.depth * base - parameters.lean * bed_fraction * self._bed_height - self._drill(along)
        return min(max(relief, 0.0), parameters.depth)

    def _lattice(self, stream: str, count: int) -> tuple[float, ...]:
        generator = random.Random(f"{self._parameters.seed}:{stream}")
        return tuple(generator.uniform(-1.0, 1.0) for _ in range(count))

    def _noise_at(self, along: float, z: float) -> float:
        column, column_fraction = self._cell(along + self._parameters.width / 2.0, self._columns)
        row, row_fraction = self._cell(z, self._rows)
        lower = self._mix(self._corner(column, row), self._corner(column + 1, row), column_fraction)
        upper = self._mix(self._corner(column, row + 1), self._corner(column + 1, row + 1), column_fraction)
        return self._mix(lower, upper, row_fraction)

    @staticmethod
    def _cell(value: float, count: int) -> tuple[int, float]:
        scaled = min(max(value / CUT_FACE_NOISE_CELL, 0.0), count - 2.0)
        index = int(scaled)
        return index, scaled - index

    def _corner(self, column: int, row: int) -> float:
        return self._noise[row * self._columns + column]

    @staticmethod
    def _mix(first: float, second: float, fraction: float) -> float:
        smooth = fraction * fraction * (3.0 - 2.0 * fraction)
        return first + (second - first) * smooth

    @property
    def drill_vertices(self) -> tuple[float, ...]:
        half_width = self._parameters.drill_spacing * CUT_FACE_DRILL_WIDTH_RATIO
        return tuple(line + step * half_width for line in self._drill_lines for step in CUT_FACE_DRILL_PROFILE_STEPS)

    def _drill_positions(self) -> tuple[float, ...]:
        parameters = self._parameters
        generator = random.Random(f"{parameters.seed}:{CUT_FACE_DRILL_STREAM}")
        count = int(parameters.width / parameters.drill_spacing)
        lines = (
            (index + generator.uniform(*CUT_FACE_DRILL_POSITION_RANGE)) * parameters.drill_spacing
            - parameters.width / 2.0
            for index in range(count)
        )
        return tuple(line for line in lines if generator.random() < CUT_FACE_DRILL_PROBABILITY)

    def _drill(self, along: float) -> float:
        half_width = self._parameters.drill_spacing * CUT_FACE_DRILL_WIDTH_RATIO
        depth = 0.0
        for line in self._drill_lines:
            ratio = (along - line) / half_width
            if abs(ratio) < 1.0:
                depth = max(depth, CUT_FACE_DRILL_DEPTH * (1.0 - ratio * ratio))
        return depth
