from propgen.constants import (
    ASSEMBLY_CYLINDER,
    ASSEMBLY_CYLINDER_KEYS,
    ASSEMBLY_KEYS,
    ASSEMBLY_PIECE_COUNT_LIMITS,
    ASSEMBLY_PIECE_KEYS,
    ASSEMBLY_PIECES_KEY,
    ASSEMBLY_SHAPE_KEY,
    ASSEMBLY_SHAPES,
    ASSEMBLY_SIZE_LIMITS,
    DEFAULT_SEGMENTS,
    POSITION_LIMITS,
    ROTATION_LIMITS,
    SEGMENT_LIMITS,
    VECTOR_COMPONENTS,
    ZERO_VECTOR,
)
from propgen.services.builders.assembly_parameters import AssemblyParameters, AssemblyPiece
from propgen.services.geometry.placement import Placement
from propgen.services.geometry.vector_math import Vector3, as_vector3
from propgen.services.params.field_reader import FieldReader, PropParameterError


class AssemblyParameterReader:
    def read(self, fields: FieldReader) -> AssemblyParameters:
        fields.reject_unknown(ASSEMBLY_KEYS)
        return AssemblyParameters(
            tuple(self._piece(piece) for piece in fields.items(ASSEMBLY_PIECES_KEY, ASSEMBLY_PIECE_COUNT_LIMITS))
        )

    def _piece(self, fields: FieldReader) -> AssemblyPiece:
        shape = self._shape(fields)
        fields.reject_unknown(ASSEMBLY_CYLINDER_KEYS if shape == ASSEMBLY_CYLINDER else ASSEMBLY_PIECE_KEYS)
        size = self._size(fields, shape)
        return AssemblyPiece(
            shape=shape,
            size=size,
            placement=Placement(
                origin=as_vector3(fields.vector("position", VECTOR_COMPONENTS, POSITION_LIMITS, ZERO_VECTOR)),
                rotation_degrees=as_vector3(
                    fields.vector("rotation_degrees", VECTOR_COMPONENTS, ROTATION_LIMITS, ZERO_VECTOR)
                ),
            ),
            bevel=fields.number("bevel", (0.0, min(size) / 2.0)) if fields.has("bevel") else 0.0,
            segments=fields.integer("segments", SEGMENT_LIMITS, DEFAULT_SEGMENTS),
            slot=fields.text("slot"),
        )

    @staticmethod
    def _shape(fields: FieldReader) -> str:
        shape = fields.text(ASSEMBLY_SHAPE_KEY)
        if shape not in ASSEMBLY_SHAPES:
            raise PropParameterError(
                fields.child_path(ASSEMBLY_SHAPE_KEY), f"must be one of {list(ASSEMBLY_SHAPES)}, is {shape}"
            )
        return shape

    @staticmethod
    def _size(fields: FieldReader, shape: str) -> Vector3:
        size = as_vector3(fields.vector("size", VECTOR_COMPONENTS, ASSEMBLY_SIZE_LIMITS))
        if shape == ASSEMBLY_CYLINDER and size[0] != size[1]:
            raise PropParameterError(fields.child_path("size"), "a cylinder is round: the first two entries must match")
        return size
