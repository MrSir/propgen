import math
import random
import sys
from collections import Counter
from typing import Any

from propgen.services.builders.boom_gate_parameters import BoomGateParameters
from propgen.services.builders.boulder_parameters import BoulderParameters
from propgen.services.builders.fence_parameters import FenceParameters
from propgen.services.builders.sign_parameters import SignParameters
from propgen.services.geometry.vector_math import Vector3, add, dot, normalize, polygon_normal, scale, subtract
from propgen.services.mesh.mesh import Mesh
from propgen.services.mesh.shape import Shape
from propgen.services.params.prop_parameters import BoxSpec, CollisionParameters, MeshSpec, PartParameters
from tests.constants import (
    ASSEMBLY_BOX_PIECE,
    ASSEMBLY_CYLINDER_PIECE,
    ASSEMBLY_NAME,
    ASSEMBLY_PLANE_TOLERANCE,
    BOOM_GATE_FIELDS,
    BOULDER_FIELDS,
    FENCE_FIELDS,
    KICKER_FIELDS,
    QUARRY_BLOCK_FIELDS,
    RANDOM_TUBE_LEG_RATIOS,
    RANDOM_TUBE_POINT_LIMITS,
    SIGN_FIELDS,
)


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


def outward_tube_sides(sides: list[tuple[Vector3, ...]], path: tuple[Vector3, ...], segments: int) -> list[bool]:
    outward = []
    for index, points in enumerate(sides):
        start, end = path[index // segments : index // segments + 2]
        direction = normalize(subtract(end, start))
        offset = subtract(centre(points), start)
        across = subtract(offset, scale(direction, dot(offset, direction)))
        outward.append(dot(polygon_normal(points), across) > 0.0)
    return outward


def halfway_directions(path: tuple[Vector3, ...]) -> list[Vector3]:
    directions = [normalize(subtract(end, start)) for start, end in zip(path, path[1:], strict=False)]
    return [
        normalize(add(before, after))
        for before, after in zip([directions[0], *directions], [*directions, directions[-1]], strict=True)
    ]


def turned_path(degrees: float) -> tuple[Vector3, ...]:
    angle = math.radians(degrees)
    return ((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (1.0 + math.cos(angle), math.sin(angle), 0.0))


def random_tube_path(seed: int, radius: float) -> tuple[Vector3, ...]:
    chance = random.Random(seed)
    points: list[Vector3] = [(0.0, 0.0, 0.0)]
    direction = random_direction(chance)
    for _ in range(chance.randint(*RANDOM_TUBE_POINT_LIMITS) - 1):
        points.append(add(points[-1], scale(direction, radius * chance.uniform(*RANDOM_TUBE_LEG_RATIOS))))
        turned = random_direction(chance)
        direction = turned if dot(turned, direction) > 0.0 else scale(turned, -1.0)
    return tuple(points)


def random_direction(chance: random.Random) -> Vector3:
    return normalize((chance.gauss(0.0, 1.0), chance.gauss(0.0, 1.0), chance.gauss(0.0, 1.0)))


def tube_part(path: Any, radius: float, segments: int, **overrides: Any) -> dict[str, Any]:
    return {
        "primitive": "tube",
        "slot": "Paint",
        "path": [list(point) for point in path],
        "radius": radius,
        "segments": segments,
        **overrides,
    }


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


def fence_fields(**overrides: Any) -> dict[str, Any]:
    return {**FENCE_FIELDS, **overrides}


def fence_parameters(**overrides: Any) -> FenceParameters:
    fields = fence_fields(**overrides)
    del fields["type"]
    fields["rail_heights"] = tuple(fields["rail_heights"])
    return FenceParameters(**fields)


def box_piece(**overrides: Any) -> dict[str, Any]:
    return {**ASSEMBLY_BOX_PIECE, **overrides}


def cylinder_piece(**overrides: Any) -> dict[str, Any]:
    return {**ASSEMBLY_CYLINDER_PIECE, **overrides}


def assembly_fields(*pieces: dict[str, Any]) -> dict[str, Any]:
    return {"type": "assembly", "pieces": list(pieces)}


def assembly_data(*pieces: dict[str, Any]) -> dict[str, Any]:
    return {"format_version": 1, "name": ASSEMBLY_NAME, "builder": assembly_fields(*pieces)}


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


def mesh_problems(mesh: Mesh, centre_point: Vector3) -> list[str]:
    problems = []
    if closed_edge_counts(mesh.faces) != {1}:
        problems.append("not closed")
    if len(set(mesh.vertices)) != len(mesh.vertices):
        problems.append("duplicate vertices")
    for face in mesh.faces:
        points = tuple(mesh.vertices[corner] for corner in face)
        local = tuple(subtract(point, points[0]) for point in points)
        normal = polygon_normal(local)
        length = math.hypot(*normal)
        if len(set(face)) != len(face) or length == 0.0:
            problems.append(f"degenerate face {face}")
            continue
        if dot(normal, subtract(centre(points), centre_point)) <= 0.0:
            problems.append(f"inward face {face}")
        if max(abs(dot(normal, point)) / length for point in local) > ASSEMBLY_PLANE_TOLERANCE:
            problems.append(f"bent face {face}")
    if not all(0.0 <= value <= 1.0 for corners in mesh.face_uvs for uv in corners for value in uv):
        problems.append("uv outside 0-1")
    return problems


def point_bounds(points: tuple[Vector3, ...]) -> tuple[Vector3, Vector3]:
    low = [min(point[axis] for point in points) for axis in range(3)]
    high = [max(point[axis] for point in points) for axis in range(3)]
    return (low[0], low[1], low[2]), (high[0], high[1], high[2])


def mesh_bounds(mesh: Mesh) -> tuple[Vector3, Vector3]:
    return point_bounds(mesh.vertices)


def short_id(value: Any) -> str | None:
    return "huge" if type(value) is int and abs(value) > sys.maxsize else None


def kicker_fields(**overrides: Any) -> dict[str, Any]:
    return {**KICKER_FIELDS, **overrides}


def quarry_block_fields(**overrides: Any) -> dict[str, Any]:
    return {**QUARRY_BLOCK_FIELDS, **overrides}
