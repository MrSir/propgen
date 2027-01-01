import math
import random
from itertools import product

from propgen.constants import (
    AXIS_SIGNS,
    PARALLEL_LIMIT,
    QUARRY_BLOCK_EDGE_PLANE_SHARES,
    QUARRY_BLOCK_FACE_STREAM,
    QUARRY_BLOCK_MAX_LEAN_RATIO,
    QUARRY_BLOCK_MIN_CUT_RATIO,
    QUARRY_BLOCK_MIN_FACE_ANGLE,
    QUARRY_BLOCK_PLANE_CLEARANCE,
    QUARRY_BLOCK_SLOT,
    QUARRY_BLOCK_TOP_CUT_DEPTH_RANGE,
    QUARRY_BLOCK_TOP_CUT_SPAN_RANGE,
    QUARRY_BLOCK_TOP_CUTS,
    QUARRY_BLOCK_TOP_STREAM,
)
from propgen.services.builders.quarry_block_parameters import QuarryBlockParameters
from propgen.services.geometry.convex_polytope import ConvexHullBuilder, ConvexPolytope, PlaneClipper
from propgen.services.geometry.placement import Placement
from propgen.services.geometry.vector_math import Vector3, add, dot, normalize, scale, subtract
from propgen.services.params.prop_parameters import CollisionParameters, MeshSpec, PartParameters, PropShapes


class QuarryBlockBuilder:
    def __init__(self, parameters: QuarryBlockParameters) -> None:
        self._parameters = parameters
        self._extent = max(parameters.length, parameters.width, parameters.height + parameters.depth)
        self._half_length = parameters.length / 2.0 / self._extent
        self._half_width = parameters.width / 2.0 / self._extent
        self._top = parameters.height / self._extent
        self._bottom = -parameters.depth / self._extent
        self._hulls = ConvexHullBuilder()
        self._clipper = PlaneClipper()

    def build(self) -> PropShapes:
        solid = self._rounded(self._uneven(self._frustum()))
        mesh = MeshSpec(
            positions=tuple(scale(vertex, self._extent) for vertex in solid.vertices),
            faces=solid.faces,
        )
        return PropShapes(
            parts=(PartParameters(primitive=mesh, placement=Placement(), slot=QUARRY_BLOCK_SLOT),),
            collision=(CollisionParameters(primitive=mesh, placement=Placement()),),
        )

    def _stream(self, name: str) -> random.Random:
        return random.Random(f"{self._parameters.seed}:{name}")

    def _frustum(self) -> ConvexPolytope:
        generator = self._stream(QUARRY_BLOCK_FACE_STREAM)
        left, right, front, back = (self._lean(generator) for _ in range(4))
        bottom = tuple(
            (x * self._half_length, y * self._half_width, self._bottom) for x, y in product(AXIS_SIGNS, AXIS_SIGNS)
        )
        top = tuple(
            (x, y, self._top)
            for x, y in product(
                (left - self._half_length, self._half_length - right),
                (front - self._half_width, self._half_width - back),
            )
        )
        return self._hulls.build(bottom + top)

    def _lean(self, generator: random.Random) -> float:
        rise = self._top - self._bottom
        widest = 2.0 * min(self._half_length, self._half_width) * QUARRY_BLOCK_MAX_LEAN_RATIO
        steepest = max(QUARRY_BLOCK_MIN_FACE_ANGLE, math.degrees(math.atan2(rise, widest)))
        return rise / math.tan(math.radians(generator.uniform(steepest, 90.0)))

    def _uneven(self, solid: ConvexPolytope) -> ConvexPolytope:
        if self._parameters.unevenness / self._extent <= QUARRY_BLOCK_MIN_CUT_RATIO:
            return solid
        generator = self._stream(QUARRY_BLOCK_TOP_STREAM)
        for _ in range(QUARRY_BLOCK_TOP_CUTS):
            angle = generator.uniform(0.0, 2.0 * math.pi)
            across = (math.cos(angle), math.sin(angle))
            reach = self._half_length * abs(across[0]) + self._half_width * abs(across[1])
            span = 2.0 * reach * generator.uniform(*QUARRY_BLOCK_TOP_CUT_SPAN_RANGE)
            depth = generator.uniform(*QUARRY_BLOCK_TOP_CUT_DEPTH_RANGE) * self._parameters.unevenness / self._extent
            slope = depth / span
            normal = normalize((slope * across[0], slope * across[1], 1.0))
            start = (across[0] * (reach - span), across[1] * (reach - span), self._top)
            solid = self._clipped(solid, normal, dot(normal, start))
        return solid

    def _rounded(self, solid: ConvexPolytope) -> ConvexPolytope:
        radius = self._parameters.edge_radius / self._extent
        planes: list[tuple[Vector3, float]] = []
        for (start, end), faces in solid.edge_faces().items():
            first, second = solid.normal(faces[0]), solid.normal(faces[-1])
            if min(first[2], second[2]) < -PARALLEL_LIMIT:
                continue
            cosine = dot(first, second)
            if radius * (math.sqrt(2.0 / (1.0 + cosine)) - 1.0) <= QUARRY_BLOCK_MIN_CUT_RATIO:
                continue
            middle = scale(add(solid.vertices[start], solid.vertices[end]), 0.5)
            axis = subtract(middle, scale(add(first, second), radius / (1.0 + cosine)))
            for share in QUARRY_BLOCK_EDGE_PLANE_SHARES:
                normal = self._between(first, second, share)
                planes.append((normal, dot(normal, axis) + radius))
        for normal, offset in planes:
            solid = self._clipped(solid, normal, offset)
        return solid

    @staticmethod
    def _between(first: Vector3, second: Vector3, share: float) -> Vector3:
        angle = math.acos(max(-1.0, min(1.0, dot(first, second))))
        return normalize(add(scale(first, math.sin((1.0 - share) * angle)), scale(second, math.sin(share * angle))))

    def _clipped(self, solid: ConvexPolytope, normal: Vector3, offset: float) -> ConvexPolytope:
        return self._clipper.clip_clear(solid, normal, offset, QUARRY_BLOCK_PLANE_CLEARANCE)
