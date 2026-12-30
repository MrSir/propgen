import json
import math
import re
import sys
from pathlib import Path
from typing import Any

from propgen.constants import (
    BOX_PRIMITIVE,
    BUILDER_KEY,
    COLLISION_COUNT_LIMITS,
    COLLISION_PRIMITIVES,
    CYLINDER_PRIMITIVE,
    DEFAULT_SEGMENTS,
    FULL_DETAIL_RATIO,
    GEOMETRY_EPSILON,
    LOD_COUNT_LIMITS,
    LOD_RATIO_LIMITS,
    PARAMETER_FORMAT_VERSION,
    PART_COUNT_LIMITS,
    PART_KEYS,
    PART_PRIMITIVES,
    PATH_POINT_LIMITS,
    PLACED_POSITION_LIMIT,
    PLACEMENT_KEYS,
    POSITION_LIMITS,
    PRIMITIVE_KEYS,
    PROFILE_COMPONENTS,
    PROFILE_POINT_LIMITS,
    PROP_NAME_PATTERN,
    ROTATION_LIMITS,
    SEGMENT_LIMITS,
    SHAPE_LIST_KEYS,
    SIZE_LIMITS,
    TOP_LEVEL_KEYS,
    TUBE_PRIMITIVE,
    VECTOR_COMPONENTS,
    ZERO_VECTOR,
)
from propgen.services.builders.builder_reader import BuilderReader, create_builder_reader
from propgen.services.geometry.placement import Placement
from propgen.services.geometry.vector_math import (
    Vector2,
    Vector3,
    area_noise_within,
    as_vector3,
    signed_area,
)
from propgen.services.params.field_reader import FieldReader, PropParameterError
from propgen.services.params.prop_parameters import (
    BoxSpec,
    CollisionParameters,
    CylinderSpec,
    ExtrusionSpec,
    PartParameters,
    PrimitiveSpec,
    PropParameters,
    PropShapes,
    TubeSpec,
)
from propgen.services.primitives.tube_path import TubePath


class PropParameterReader:
    def __init__(self, builders: BuilderReader) -> None:
        self._builders = builders

    def read_file(self, path: str | Path) -> PropParameters:
        with open(path, encoding="utf-8") as prop_file:
            data = json.load(prop_file, parse_int=self._whole_number)
        try:
            return self.read(data)
        except PropParameterError as error:
            raise error.in_file(str(path)) from error

    @staticmethod
    def _whole_number(text: str) -> int | float:
        return int(text) if len(text) <= sys.float_info.max_10_exp + 1 else float(text)

    def read(self, data: Any) -> PropParameters:
        fields = FieldReader(data, "")
        fields.reject_unknown(TOP_LEVEL_KEYS)
        self._check_version(fields)
        name = self._name(fields)
        lod_ratios = self._lod_ratios(fields)
        shapes = self._shapes(fields)
        return PropParameters(name=name, lod_ratios=lod_ratios, parts=shapes.parts, collision=shapes.collision)

    def _shapes(self, fields: FieldReader) -> PropShapes:
        if not fields.has(BUILDER_KEY):
            return PropShapes(
                parts=tuple(self._part(part) for part in fields.items("parts", PART_COUNT_LIMITS)),
                collision=self._collision(fields),
            )
        clashing = [key for key in SHAPE_LIST_KEYS if fields.has(key)]
        if clashing:
            raise PropParameterError(BUILDER_KEY, f"cannot be combined with {clashing}")
        return self._builders.read(fields.child(BUILDER_KEY))

    @staticmethod
    def _check_version(fields: FieldReader) -> None:
        fields.number("format_version", (PARAMETER_FORMAT_VERSION, PARAMETER_FORMAT_VERSION))

    @staticmethod
    def _name(fields: FieldReader) -> str:
        name = fields.text("name")
        if not re.fullmatch(PROP_NAME_PATTERN, name):
            raise PropParameterError("name", f"{name} must be letters and digits, starting with a letter")
        return name

    @staticmethod
    def _lod_ratios(fields: FieldReader) -> tuple[float, ...]:
        if not fields.has("lod_ratios"):
            return (FULL_DETAIL_RATIO,)
        ratios = fields.numbers("lod_ratios", (int(LOD_COUNT_LIMITS[0]), int(LOD_COUNT_LIMITS[1])), LOD_RATIO_LIMITS)
        if ratios[0] != FULL_DETAIL_RATIO:
            raise PropParameterError("lod_ratios[0]", f"must be {FULL_DETAIL_RATIO}, the full-detail LOD0")
        if any(following >= current for current, following in zip(ratios, ratios[1:], strict=False)):
            raise PropParameterError("lod_ratios", "must decrease from each LOD to the next")
        return ratios

    def _part(self, fields: FieldReader) -> PartParameters:
        primitive = self._primitive(fields, PART_PRIMITIVES)
        fields.reject_unknown((*PLACEMENT_KEYS, *self._keys(fields), *PART_KEYS))
        return PartParameters(
            primitive=primitive,
            placement=self._placement(fields),
            slot=fields.text("slot"),
            fit_uv=fields.flag("fit_uv", False),
        )

    def _collision(self, fields: FieldReader) -> tuple[CollisionParameters, ...]:
        if not fields.has("collision"):
            return ()
        return tuple(self._collision_shape(shape) for shape in fields.items("collision", COLLISION_COUNT_LIMITS))

    def _collision_shape(self, fields: FieldReader) -> CollisionParameters:
        primitive = self._primitive(fields, COLLISION_PRIMITIVES)
        fields.reject_unknown((*PLACEMENT_KEYS, *self._keys(fields)))
        if not isinstance(primitive, (BoxSpec, CylinderSpec)):
            raise PropParameterError(f"{fields.path}.primitive", f"must be one of {list(COLLISION_PRIMITIVES)}")
        return CollisionParameters(primitive=primitive, placement=self._placement(fields))

    @staticmethod
    def _keys(fields: FieldReader) -> tuple[str, ...]:
        return PRIMITIVE_KEYS[fields.text("primitive")]

    def _primitive(self, fields: FieldReader, allowed: tuple[str, ...]) -> PrimitiveSpec:
        kind = fields.text("primitive")
        if kind not in allowed:
            raise PropParameterError(fields.child_path("primitive"), f"must be one of {list(allowed)}, is {kind}")
        if kind == BOX_PRIMITIVE:
            return BoxSpec(size=as_vector3(fields.vector("size", VECTOR_COMPONENTS, SIZE_LIMITS)))
        if kind == CYLINDER_PRIMITIVE:
            return CylinderSpec(
                radius=fields.number("radius", SIZE_LIMITS),
                height=fields.number("height", SIZE_LIMITS),
                segments=self._segments(fields),
            )
        if kind == TUBE_PRIMITIVE:
            return self._tube(fields)
        return ExtrusionSpec(profile=self._profile(fields), depth=fields.number("depth", SIZE_LIMITS))

    def _tube(self, fields: FieldReader) -> TubeSpec:
        tube = TubeSpec(
            path=self._path(fields),
            radius=fields.number("radius", SIZE_LIMITS),
            segments=self._segments(fields),
            capped=fields.flag("capped", True),
        )
        if TubePath(tube.path).folds(tube.radius, tube.segments):
            raise PropParameterError(fields.child_path("radius"), "is too large for the bends of the path")
        return tube

    @staticmethod
    def _segments(fields: FieldReader) -> int:
        return fields.integer("segments", SEGMENT_LIMITS, DEFAULT_SEGMENTS)

    def _path(self, fields: FieldReader) -> tuple[Vector3, ...]:
        points = tuple(
            as_vector3(point) for point in fields.vectors("path", PATH_POINT_LIMITS, VECTOR_COMPONENTS, POSITION_LIMITS)
        )
        path = fields.child_path("path")
        self._reject_repeats(points, path)
        turn = TubePath(points).sharp_turn()
        if turn is not None:
            raise PropParameterError(f"{path}[{turn}]", "turns back too sharply for a tube")
        return points

    def _reject_repeats(self, points: tuple[tuple[float, ...], ...], path: str) -> None:
        for index in range(1, len(points)):
            if self._repeats(points[index], points[index - 1]):
                raise PropParameterError(f"{path}[{index}]", "repeats the point before it")

    @staticmethod
    def _repeats(point: tuple[float, ...], other: tuple[float, ...]) -> bool:
        return math.dist(point, other) < SIZE_LIMITS[0] - GEOMETRY_EPSILON

    def _profile(self, fields: FieldReader) -> tuple[Vector2, ...]:
        profile = tuple(
            (point[0], point[1])
            for point in fields.vectors("profile", PROFILE_POINT_LIMITS, PROFILE_COMPONENTS, POSITION_LIMITS)
        )
        area = signed_area(profile)
        if abs(area) < max(GEOMETRY_EPSILON, area_noise_within(profile, PLACED_POSITION_LIMIT)):
            raise PropParameterError(fields.child_path("profile"), "has no area")
        if area < 0.0:
            raise PropParameterError(fields.child_path("profile"), "must run counter-clockwise")
        self._reject_repeats(profile, fields.child_path("profile"))
        if self._repeats(profile[-1], profile[0]):
            raise PropParameterError(f"{fields.child_path('profile')}[{len(profile) - 1}]", "repeats the first point")
        return profile

    @staticmethod
    def _placement(fields: FieldReader) -> Placement:
        return Placement(
            origin=as_vector3(fields.vector("origin", VECTOR_COMPONENTS, POSITION_LIMITS, ZERO_VECTOR)),
            rotation_degrees=as_vector3(
                fields.vector("rotation_degrees", VECTOR_COMPONENTS, ROTATION_LIMITS, ZERO_VECTOR)
            ),
        )


def create_prop_parameter_reader() -> PropParameterReader:
    return PropParameterReader(create_builder_reader())
