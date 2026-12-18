import math
import random

from propgen.constants import (
    CUT_FACE_BED_ROW_FRACTIONS,
    CUT_FACE_COLLISION_MIN_THICKNESS,
    CUT_FACE_COLUMN_MERGE_DISTANCE,
    CUT_FACE_COLUMN_SPACING,
    CUT_FACE_EDGE_JITTER_RATIO,
    CUT_FACE_EDGE_STREAM,
    CUT_FACE_IN_CORNER,
    CUT_FACE_OUT_CORNER,
    CUT_FACE_SLOT,
    CUT_FACE_STRAIGHT,
    CUT_FACE_TOE_THICKNESS,
)
from propgen.services.builders.cut_face_parameters import CutFaceParameters
from propgen.services.builders.cut_face_relief import CutFaceRelief
from propgen.services.geometry.placement import Placement
from propgen.services.geometry.vector_math import Vector3
from propgen.services.params.prop_parameters import BoxSpec, CollisionParameters, MeshSpec, PartParameters, PropShapes


class CutFaceBuilder:
    def __init__(self, parameters: CutFaceParameters) -> None:
        self._parameters = parameters
        self._bed_count = max(1, round(parameters.height / parameters.bedding_spacing))
        self._relief = CutFaceRelief(parameters, self._bed_count)
        self._half_angle = (
            0.0 if parameters.piece == CUT_FACE_STRAIGHT else math.radians(parameters.corner_degrees / 2.0)
        )
        self._rows = self._row_levels()
        self._shared = self._shared_columns()
        self._columns = len(self._shared) + 2
        self._edges = self._edge_extents()
        self._reliefs = self._relief_grid()

    def build(self) -> PropShapes:
        part = PartParameters(
            primitive=MeshSpec(positions=self._positions(), faces=self._faces()),
            placement=Placement(),
            slot=CUT_FACE_SLOT,
        )
        return PropShapes(parts=(part,), collision=self._collision())

    def _row_levels(self) -> tuple[tuple[float, int, float], ...]:
        bed_height = self._parameters.height / self._bed_count
        return tuple(
            ((bed + fraction) * bed_height, bed, fraction)
            for bed in range(self._bed_count)
            for fraction in CUT_FACE_BED_ROW_FRACTIONS
        )

    def _shared_columns(self) -> tuple[float, ...]:
        half = self._parameters.width / 2.0
        count = max(2, round(self._parameters.width / CUT_FACE_COLUMN_SPACING))
        uniform = [-half + self._parameters.width * index / count for index in range(count + 1)]
        merged = sorted(uniform + [x for x in self._relief.drill_vertices if -half < x < half])
        columns = [merged[0]]
        for value in merged[1:]:
            if value - columns[-1] >= CUT_FACE_COLUMN_MERGE_DISTANCE:
                columns.append(value)
        return tuple(columns)

    def _edge_extents(self) -> tuple[float, ...]:
        parameters = self._parameters
        generator = random.Random(f"{parameters.seed}:{CUT_FACE_EDGE_STREAM}")
        reach = parameters.width / 2.0 + parameters.edge_margin
        return tuple(
            reach + parameters.edge_margin * CUT_FACE_EDGE_JITTER_RATIO * generator.random()
            for _ in range(2 * len(self._rows))
        )

    def _along(self, column: int, row: int) -> float:
        if column == 0:
            return -self._edges[2 * row]
        if column == self._columns - 1:
            return self._edges[2 * row + 1]
        return self._shared[column - 1]

    def _relief_grid(self) -> tuple[tuple[float, ...], ...]:
        return tuple(
            tuple(self._relief.at(self._along(column, row), z, bed, fraction) for column in range(self._columns))
            for row, (z, bed, fraction) in enumerate(self._rows)
        )

    def _plan(self, along: float) -> Vector3:
        sign = {CUT_FACE_IN_CORNER: -1.0, CUT_FACE_OUT_CORNER: 1.0}.get(self._parameters.piece, 0.0)
        return (along * math.cos(self._half_angle), sign * abs(along) * math.sin(self._half_angle), 0.0)

    def _positions(self) -> tuple[Vector3, ...]:
        positions = []
        for row, (z, _bed, _fraction) in enumerate(self._rows):
            for column in range(self._columns):
                x, y, _ = self._plan(self._along(column, row))
                positions.append((x, y - self._reliefs[row][column], z))
        return (*positions, *(self._back_position(column, row) for column, row in self._rim()))

    def _rim(self) -> tuple[tuple[int, int], ...]:
        rows, columns = len(self._rows), self._columns
        return (
            *((0, row) for row in range(rows - 1)),
            *((columns - 1, row) for row in range(rows - 1)),
            *((column, rows - 1) for column in range(columns)),
            *((column, 0) for column in range(1, columns - 1)),
        )

    def _back_position(self, column: int, row: int) -> Vector3:
        x, y, _ = self._plan(self._along(column, row))
        return (x, y + self._parameters.skirt_depth, self._rows[row][0])

    def _faces(self) -> tuple[tuple[int, ...], ...]:
        return (*self._front_faces(), *self._side_faces(), *self._cap_faces(), *self._base_faces())

    def _back_indices(self) -> dict[tuple[int, int], int]:
        first = len(self._rows) * self._columns
        indices = {point: first + index for index, point in enumerate(self._rim())}
        return indices

    def _side_faces(self) -> tuple[tuple[int, ...], ...]:
        columns, last = self._columns, len(self._rows) - 1
        back = self._back_indices()
        return (
            *((back[0, row], row * columns, (row + 1) * columns, back[0, row + 1]) for row in range(last)),
            *(
                (
                    row * columns + columns - 1,
                    back[columns - 1, row],
                    back[columns - 1, row + 1],
                    (row + 1) * columns + columns - 1,
                )
                for row in range(last)
            ),
        )

    def _cap_faces(self) -> tuple[tuple[int, ...], ...]:
        columns, last = self._columns, len(self._rows) - 1
        back = self._back_indices()
        return tuple(
            (last * columns + column, last * columns + column + 1, back[column + 1, last], back[column, last])
            for column in range(columns - 1)
        )

    def _base_faces(self) -> tuple[tuple[int, ...], ...]:
        back = self._back_indices()
        return tuple((column, back[column, 0], back[column + 1, 0], column + 1) for column in range(self._columns - 1))

    def _front_faces(self) -> tuple[tuple[int, ...], ...]:
        columns = self._columns
        return tuple(
            (
                row * columns + column,
                row * columns + column + 1,
                (row + 1) * columns + column + 1,
                (row + 1) * columns + column,
            )
            for row in range(len(self._rows) - 1)
            for column in range(columns - 1)
        )

    def _collision(self) -> tuple[CollisionParameters, ...]:
        parameters = self._parameters
        reach = parameters.width / 2.0
        cuts = sorted({-reach, 0.0, reach, *self._segment_cuts(reach)})
        segments = tuple(
            (start, end)
            for start, end in zip(cuts, cuts[1:], strict=False)
            if end - start > CUT_FACE_COLLISION_MIN_THICKNESS
        )
        boxes = tuple(self._box(start, end) for start, end in segments)
        if not parameters.toe_height:
            return boxes
        return (*boxes, *(self._toe_box(start, end) for start, end in segments))

    def _segment_cuts(self, reach: float) -> tuple[float, ...]:
        count = int(reach / self._parameters.collision_width)
        steps = tuple(index * self._parameters.collision_width for index in range(1, count + 1))
        return tuple(value for step in steps for value in (step, -step) if abs(value) < reach)

    def _toe_box(self, start: float, end: float) -> CollisionParameters:
        parameters = self._parameters
        centre = (start + end) / 2.0
        angle = self._arm_angle(centre)
        lean = math.radians(parameters.toe_lean_degrees)
        buried = parameters.toe_ground / math.cos(lean)
        middle = (parameters.toe_height - buried) / 2.0
        inset = CUT_FACE_TOE_THICKNESS / 2.0
        front = -self._thickness(start, end) - middle * math.sin(lean) + inset * math.cos(lean)
        level = parameters.toe_ground + middle * math.cos(lean) + inset * math.sin(lean)
        plan_x, plan_y, _ = self._plan(centre)
        return CollisionParameters(
            primitive=BoxSpec(size=(end - start, CUT_FACE_TOE_THICKNESS, parameters.toe_height + buried)),
            placement=Placement(
                origin=(plan_x - front * math.sin(angle), plan_y + front * math.cos(angle), level),
                rotation_degrees=(parameters.toe_lean_degrees, 0.0, math.degrees(angle)),
            ),
        )

    def _thickness(self, start: float, end: float) -> float:
        return max(self._mean_relief(start, end), CUT_FACE_COLLISION_MIN_THICKNESS)

    def _box(self, start: float, end: float) -> CollisionParameters:
        parameters = self._parameters
        centre = (start + end) / 2.0
        angle = self._arm_angle(centre)
        thickness = self._thickness(start, end)
        plan_x, plan_y, _ = self._plan(centre)
        offset = (thickness / 2.0 * math.sin(angle), -thickness / 2.0 * math.cos(angle))
        return CollisionParameters(
            primitive=BoxSpec(size=(end - start, thickness, parameters.height)),
            placement=Placement(
                origin=(plan_x + offset[0], plan_y + offset[1], parameters.height / 2.0),
                rotation_degrees=(0.0, 0.0, math.degrees(angle)),
            ),
        )

    def _arm_angle(self, along: float) -> float:
        if self._parameters.piece == CUT_FACE_IN_CORNER:
            return -self._half_angle if along > 0.0 else self._half_angle
        if self._parameters.piece == CUT_FACE_OUT_CORNER:
            return self._half_angle if along > 0.0 else -self._half_angle
        return 0.0

    def _mean_relief(self, start: float, end: float) -> float:
        values = [
            self._reliefs[row][column]
            for row in range(len(self._rows))
            for column in range(self._columns)
            if start <= self._along(column, row) <= end
        ]
        return sum(values) / len(values) if values else 0.0
