import math
import random

from propgen.constants import (
    BOULDER_BUILD_SIZE,
    BOULDER_CUT_DEPTH_RANGE,
    BOULDER_CUT_STREAM,
    BOULDER_HULL_STREAM,
    BOULDER_MIN_BEVEL_DEPTH_RATIO,
    BOULDER_NOISE_REACH_RATIO,
    BOULDER_NOISE_STREAM,
    BOULDER_PLANE_CLEARANCE,
    BOULDER_POINT_RADIUS_RANGE,
    BOULDER_SLOT,
)
from propgen.services.builders.boulder_parameters import BoulderParameters
from propgen.services.geometry.convex_polytope import ConvexHullBuilder, ConvexPolytope, PlaneClipper, centroid
from propgen.services.geometry.placement import Placement
from propgen.services.geometry.vector_math import Vector3, add, cross, dot, length, normalize, scale, subtract
from propgen.services.mesh.shape import Face
from propgen.services.params.prop_parameters import CollisionParameters, MeshSpec, PartParameters, PropShapes


class BoulderBuilder:
    def __init__(self, parameters: BoulderParameters) -> None:
        self._parameters = parameters
        self._hulls = ConvexHullBuilder()
        self._clipper = PlaneClipper()

    def build(self) -> PropShapes:
        solid = self._cut(self._hulls.build(self._points()))
        positions, faces = self._surface(self._bevelled(solid))
        low, high = self._bounds(positions)
        factor = self._parameters.size / max(high[axis] - low[axis] for axis in range(3))
        anchor = ((low[0] + high[0]) / 2.0, (low[1] + high[1]) / 2.0, low[2])
        part = PartParameters(
            primitive=MeshSpec(positions=self._fitted(positions, anchor, factor), faces=faces),
            placement=Placement(),
            slot=BOULDER_SLOT,
        )
        hull = CollisionParameters(
            primitive=MeshSpec(positions=self._fitted(solid.vertices, anchor, factor), faces=solid.faces),
            placement=Placement(),
        )
        return PropShapes(parts=(part,), collision=(hull,))

    def _stream(self, name: str) -> random.Random:
        return random.Random(f"{self._parameters.seed}:{name}")

    def _points(self) -> tuple[Vector3, ...]:
        generator = self._stream(BOULDER_HULL_STREAM)
        half = BOULDER_BUILD_SIZE / 2.0
        radii = (half, half, half * (1.0 - self._parameters.flatness))
        return tuple(self._point(generator, radii) for _ in range(self._parameters.points))

    def _point(self, generator: random.Random, radii: Vector3) -> Vector3:
        direction = self._direction(generator)
        reach = generator.uniform(*BOULDER_POINT_RADIUS_RANGE)
        return (
            direction[0] * radii[0] * reach,
            direction[1] * radii[1] * reach,
            direction[2] * radii[2] * reach,
        )

    @staticmethod
    def _direction(generator: random.Random) -> Vector3:
        height = generator.uniform(-1.0, 1.0)
        angle = generator.uniform(0.0, 2.0 * math.pi)
        ring = math.sqrt(1.0 - height * height)
        return (ring * math.cos(angle), ring * math.sin(angle), height)

    def _cut(self, solid: ConvexPolytope) -> ConvexPolytope:
        generator = self._stream(BOULDER_CUT_STREAM)
        for _ in range(self._parameters.cuts):
            normal = self._direction(generator)
            middle = dot(normal, centroid(solid.vertices))
            reach = solid.support(normal) - middle
            depth = generator.uniform(*BOULDER_CUT_DEPTH_RANGE)
            solid = self._clear_clip(solid, normal, middle + reach * (1.0 - depth))
        return solid

    def _bevelled(self, solid: ConvexPolytope) -> ConvexPolytope:
        planes = []
        for (start, end), faces in solid.edge_faces().items():
            first = solid.normal(faces[0])
            normal = normalize(add(first, solid.normal(faces[-1])))
            depth = self._bevel_depth(dot(first, normal))
            if depth > BOULDER_BUILD_SIZE * BOULDER_MIN_BEVEL_DEPTH_RATIO:
                middle = scale(add(solid.vertices[start], solid.vertices[end]), 0.5)
                planes.append((normal, dot(normal, middle) - depth))
        for normal, offset in planes:
            solid = self._clear_clip(solid, normal, offset)
        return solid

    def _clear_clip(self, solid: ConvexPolytope, normal: Vector3, offset: float) -> ConvexPolytope:
        heights = sorted((dot(normal, vertex) for vertex in solid.vertices), reverse=True)
        for height in heights:
            if abs(height - offset) < BOULDER_PLANE_CLEARANCE:
                offset = height - BOULDER_PLANE_CLEARANCE
        return self._clipper.clip(solid, normal, offset)

    def _bevel_depth(self, cosine: float) -> float:
        return self._parameters.bevel * BOULDER_BUILD_SIZE * math.sqrt(max(1.0 - cosine * cosine, 0.0))

    def _surface(self, solid: ConvexPolytope) -> tuple[tuple[Vector3, ...], tuple[Face, ...]]:
        vertices = list(solid.vertices)
        faces: list[Face] = []
        facets: list[int] = []
        for facet, face in enumerate(solid.faces):
            middle = len(vertices)
            vertices.append(centroid(tuple(solid.vertices[index] for index in face)))
            faces.extend((start, end, middle) for start, end in zip(face, face[1:] + face[:1], strict=True))
            facets.extend(facet for _ in face)
        for _ in range(self._parameters.subdivisions):
            faces = self._subdivided(vertices, faces)
            facets = [facet for facet in facets for _ in range(4)]
        return self._displaced(solid, tuple(vertices), self._inner(faces, facets)), tuple(faces)

    @staticmethod
    def _inner(faces: list[Face], facets: list[int]) -> dict[int, int]:
        touching: dict[int, set[int]] = {}
        for face, facet in zip(faces, facets, strict=True):
            for index in face:
                touching.setdefault(index, set()).add(facet)
        return {index: min(found) for index, found in touching.items() if len(found) == 1}

    @staticmethod
    def _subdivided(vertices: list[Vector3], faces: list[Face]) -> list[Face]:
        middles: dict[tuple[int, int], int] = {}

        def middle(start: int, end: int) -> int:
            key = (min(start, end), max(start, end))
            if key not in middles:
                middles[key] = len(vertices)
                vertices.append(scale(add(vertices[start], vertices[end]), 0.5))
            return middles[key]

        result: list[Face] = []
        for first, second, third in faces:
            a, b, c = middle(first, second), middle(second, third), middle(third, first)
            result.extend(((first, a, c), (a, second, b), (c, b, third), (a, b, c)))
        return result

    def _displaced(
        self, solid: ConvexPolytope, vertices: tuple[Vector3, ...], inner: dict[int, int]
    ) -> tuple[Vector3, ...]:
        generator = self._stream(BOULDER_NOISE_STREAM)
        middle = centroid(solid.vertices)
        normals = tuple(solid.normal(face) for face in solid.faces)
        reaches = tuple(
            self._reach(solid, face, normal, middle) for face, normal in zip(solid.faces, normals, strict=True)
        )
        return tuple(
            add(vertex, scale(normals[inner[index]], generator.uniform(-reaches[inner[index]], reaches[inner[index]])))
            if index in inner
            else vertex
            for index, vertex in enumerate(vertices)
        )

    def _reach(self, solid: ConvexPolytope, face: Face, normal: Vector3, middle: Vector3) -> float:
        corners = tuple(solid.vertices[index] for index in face)
        centre = centroid(corners)
        width = min(
            length(cross(subtract(end, start), subtract(centre, start))) / length(subtract(end, start))
            for start, end in zip(corners, corners[1:] + corners[:1], strict=True)
        )
        depth = dot(normal, subtract(centre, middle))
        return min(self._parameters.noise * BOULDER_BUILD_SIZE, BOULDER_NOISE_REACH_RATIO * min(width, depth))

    @staticmethod
    def _bounds(positions: tuple[Vector3, ...]) -> tuple[Vector3, Vector3]:
        low = tuple(min(position[axis] for position in positions) for axis in range(3))
        high = tuple(max(position[axis] for position in positions) for axis in range(3))
        return (low[0], low[1], low[2]), (high[0], high[1], high[2])

    @staticmethod
    def _fitted(positions: tuple[Vector3, ...], anchor: Vector3, factor: float) -> tuple[Vector3, ...]:
        return tuple(scale(subtract(position, anchor), factor) for position in positions)
