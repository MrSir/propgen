from collections import Counter
from typing import Any

from propgen.services.builders.boom_gate_parameters import BoomGateParameters
from propgen.services.builders.boulder_parameters import BoulderParameters
from propgen.services.builders.cut_face_parameters import CutFaceParameters
from propgen.services.builders.fence_parameters import FenceParameters
from propgen.services.builders.sign_parameters import SignParameters
from propgen.services.geometry.vector_math import Vector3, dot, polygon_normal, subtract
from propgen.services.mesh.shape import Shape
from propgen.services.params.prop_parameters import BoxSpec, CollisionParameters, MeshSpec, PartParameters
from tests.constants import BOOM_GATE_FIELDS, BOULDER_FIELDS, CUT_FACE_FIELDS, FENCE_FIELDS, SIGN_FIELDS


def centre(points: tuple[Vector3, ...]) -> Vector3:
    return (
        sum(point[0] for point in points) / len(points),
        sum(point[1] for point in points) / len(points),
        sum(point[2] for point in points) / len(points),
    )


def faces_pointing_away(shape: Shape, inside: Vector3) -> list[bool]:
    return [
        dot(polygon_normal(shape.face_points(index)), subtract(centre(shape.face_points(index)), inside)) > 0.0
        for index in range(len(shape.faces))
    ]


def flat(pairs: tuple[tuple[float, ...], ...] | list[tuple[float, ...]]) -> list[float]:
    return [value for pair in pairs for value in pair]


def prop_data(**overrides: Any) -> dict[str, Any]:
    data: dict[str, Any] = {
        "format_version": 1,
        "name": "TestProp",
        "parts": [{"primitive": "box", "slot": "Paint", "size": [1.0, 1.0, 1.0]}],
    }
    data.update(overrides)
    return data


def boom_gate_fields(**overrides: Any) -> dict[str, Any]:
    return {**BOOM_GATE_FIELDS, **overrides}


def boom_gate_parameters(**overrides: Any) -> BoomGateParameters:
    fields = boom_gate_fields(**overrides)
    del fields["type"]
    return BoomGateParameters(**fields)


def sign_fields(**overrides: Any) -> dict[str, Any]:
    return {**SIGN_FIELDS, **overrides}


def sign_parameters(**overrides: Any) -> SignParameters:
    fields = sign_fields(**overrides)
    del fields["type"]
    return SignParameters(**fields)


def box_extent(part: PartParameters | CollisionParameters, axis: int) -> tuple[float, float]:
    assert isinstance(part.primitive, BoxSpec)
    half = part.primitive.size[axis] / 2.0
    return part.placement.origin[axis] - half, part.placement.origin[axis] + half


def cut_face_fields(**overrides: Any) -> dict[str, Any]:
    return {**CUT_FACE_FIELDS, **overrides}


def cut_face_parameters(**overrides: Any) -> CutFaceParameters:
    fields = cut_face_fields(**overrides)
    del fields["type"]
    return CutFaceParameters(**fields)


def fence_fields(**overrides: Any) -> dict[str, Any]:
    return {**FENCE_FIELDS, **overrides}


def fence_parameters(**overrides: Any) -> FenceParameters:
    fields = fence_fields(**overrides)
    del fields["type"]
    fields["rail_heights"] = tuple(fields["rail_heights"])
    return FenceParameters(**fields)


def boulder_fields(**overrides: Any) -> dict[str, Any]:
    return {**BOULDER_FIELDS, **overrides}


def boulder_parameters(**overrides: Any) -> BoulderParameters:
    fields = boulder_fields(**overrides)
    del fields["type"]
    return BoulderParameters(**fields)


def closed_edge_counts(faces: tuple[tuple[int, ...], ...]) -> set[int]:
    directed = Counter((start, end) for face in faces for start, end in zip(face, face[1:] + face[:1], strict=True))
    return set(directed.values()) | {0 for start, end in directed if (end, start) not in directed}


def mesh_extent(positions: tuple[Vector3, ...]) -> tuple[float, float, float]:
    spans = [max(point[axis] for point in positions) - min(point[axis] for point in positions) for axis in range(3)]
    return spans[0], spans[1], spans[2]


def folded_faces(smooth: MeshSpec, rough: MeshSpec) -> int:
    assert smooth.faces == rough.faces
    return sum(
        dot(
            polygon_normal(tuple(smooth.positions[index] for index in face)),
            polygon_normal(tuple(rough.positions[index] for index in face)),
        )
        <= 0.0
        for face in smooth.faces
    )
