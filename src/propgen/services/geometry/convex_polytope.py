import math
from dataclasses import dataclass
from itertools import combinations

from propgen.constants import GEOMETRY_EPSILON, MIN_SOLID_FACETS
from propgen.services.geometry.vector_math import (
    Vector3,
    add,
    cross,
    dot,
    length,
    normalize,
    polygon_normal,
    require_direction,
    require_finite,
    scale,
    subtract,
)
from propgen.services.mesh.shape import Face


class DegenerateHullError(ValueError):
    pass


def centroid(points: tuple[Vector3, ...]) -> Vector3:
    total = (0.0, 0.0, 0.0)
    for point in points:
        total = add(total, point)
    return scale(total, 1.0 / len(points))


@dataclass(frozen=True)
class ConvexPolytope:
    vertices: tuple[Vector3, ...]
    faces: tuple[Face, ...]

    def normal(self, face: Face) -> Vector3:
        return polygon_normal(tuple(self.vertices[index] for index in face))

    def support(self, direction: Vector3) -> float:
        return max(dot(direction, vertex) for vertex in self.vertices)

    def edge_faces(self) -> dict[tuple[int, int], list[Face]]:
        edges: dict[tuple[int, int], list[Face]] = {}
        for face in self.faces:
            for start, end in zip(face, face[1:] + face[:1], strict=True):
                edges.setdefault((min(start, end), max(start, end)), []).append(face)
        return edges


class ConvexHullBuilder:
    def build(self, points: tuple[Vector3, ...]) -> ConvexPolytope:
        require_finite("hull points", *(value for point in points for value in point))
        if not points:
            raise DegenerateHullError("no points enclose no volume")
        low = tuple(min(point[axis] for point in points) for axis in range(3))
        extent = max(max(point[axis] for point in points) - low[axis] for axis in range(3))
        if extent <= 0.0 or not math.isfinite(extent):
            raise DegenerateHullError(f"{len(points)} points with extent {extent} enclose no volume")
        kept = self._welded(points, extent)
        corners = tuple(
            ((point[0] - low[0]) / extent, (point[1] - low[1]) / extent, (point[2] - low[2]) / extent) for point in kept
        )
        facets = self._maximal(
            dict(
                found
                for triple in combinations(range(len(corners)), 3)
                if (found := self._supporting_plane(corners, triple))
            )
        )
        if len(facets) < MIN_SOLID_FACETS:
            raise DegenerateHullError(f"{len(corners)} distinct points enclose no volume")
        return compacted(kept, tuple(self._outline(corners, members, normal) for members, normal in facets.items()))

    @staticmethod
    def _welded(points: tuple[Vector3, ...], extent: float) -> tuple[Vector3, ...]:
        kept: list[Vector3] = []
        for point in points:
            if all(length(subtract(point, other)) > GEOMETRY_EPSILON * extent for other in kept):
                kept.append(point)
        return tuple(kept)

    @staticmethod
    def _maximal(facets: dict[frozenset[int], Vector3]) -> dict[frozenset[int], Vector3]:
        return {members: normal for members, normal in facets.items() if not any(members < other for other in facets)}

    @staticmethod
    def _supporting_plane(
        points: tuple[Vector3, ...], triple: tuple[int, int, int]
    ) -> tuple[frozenset[int], Vector3] | None:
        origin = points[triple[0]]
        normal = cross(subtract(points[triple[1]], origin), subtract(points[triple[2]], origin))
        if length(normal) < GEOMETRY_EPSILON:
            return None
        normal = normalize(normal)
        heights = [dot(normal, subtract(point, origin)) for point in points]
        members = frozenset(index for index, height in enumerate(heights) if abs(height) <= GEOMETRY_EPSILON)
        if max(heights) <= GEOMETRY_EPSILON:
            return members, normal
        if min(heights) >= -GEOMETRY_EPSILON:
            return members, scale(normal, -1.0)
        return None

    def _outline(self, points: tuple[Vector3, ...], members: frozenset[int], normal: Vector3) -> Face:
        outline = [min(members, key=lambda index: points[index])]
        while (following := self._next_corner(points, members, normal, outline[-1])) not in outline:
            outline.append(following)
        cycle = outline[outline.index(following) :]
        first = cycle.index(min(cycle))
        return tuple(cycle[first:] + cycle[:first])

    @staticmethod
    def _next_corner(points: tuple[Vector3, ...], members: frozenset[int], normal: Vector3, current: int) -> int:
        others = sorted(members - {current})
        best = others[0]
        for other in others[1:]:
            towards_best = subtract(points[best], points[current])
            towards_other = subtract(points[other], points[current])
            turn = dot(normal, cross(towards_best, towards_other))
            if turn < -GEOMETRY_EPSILON or (turn <= GEOMETRY_EPSILON and length(towards_other) > length(towards_best)):
                best = other
        return best


class PlaneClipper:
    def clip(self, polytope: ConvexPolytope, normal: Vector3, offset: float) -> ConvexPolytope:
        require_finite("clip plane", *normal, offset)
        size = require_direction(normal)
        tolerance = GEOMETRY_EPSILON * max(
            max(vertex[axis] for vertex in polytope.vertices) - min(vertex[axis] for vertex in polytope.vertices)
            for axis in range(3)
        )
        distances = [self._snapped((dot(normal, vertex) - offset) / size, tolerance) for vertex in polytope.vertices]
        if max(distances) <= 0.0:
            return polytope
        vertices = list(polytope.vertices)
        cuts: dict[tuple[int, int], int] = {}
        rim = {index for index, distance in enumerate(distances) if distance == 0.0}
        faces = [
            self._clipped_face(face, distances, vertices, cuts)
            for face in polytope.faces
            if any(distances[index] != 0.0 for index in face)
        ]
        rim.update(cuts.values())
        faces.append(self._cap(vertices, rim, normal))
        return compacted(tuple(vertices), tuple(face for face in faces if len(face) >= 3))

    def clip_clear(self, polytope: ConvexPolytope, normal: Vector3, offset: float, clearance: float) -> ConvexPolytope:
        for height in sorted((dot(normal, vertex) for vertex in polytope.vertices), reverse=True):
            if abs(height - offset) < clearance:
                offset = height - clearance
        return self.clip(polytope, normal, offset)

    @staticmethod
    def _snapped(distance: float, tolerance: float) -> float:
        return 0.0 if abs(distance) <= tolerance else distance

    @staticmethod
    def _clipped_face(
        face: Face, distances: list[float], vertices: list[Vector3], cuts: dict[tuple[int, int], int]
    ) -> Face:
        kept: list[int] = []
        for start, end in zip(face, face[1:] + face[:1], strict=True):
            if distances[start] <= 0.0:
                kept.append(start)
            if distances[start] * distances[end] >= 0.0:
                continue
            key = (min(start, end), max(start, end))
            if key not in cuts:
                share = distances[key[0]] / (distances[key[0]] - distances[key[1]])
                cuts[key] = len(vertices)
                vertices.append(add(vertices[key[0]], scale(subtract(vertices[key[1]], vertices[key[0]]), share)))
            kept.append(cuts[key])
        return tuple(kept)

    @staticmethod
    def _cap(vertices: list[Vector3], rim: set[int], normal: Vector3) -> Face:
        if len(rim) < 3:
            return ()
        middle = centroid(tuple(vertices[index] for index in rim))
        first = normalize(subtract(vertices[min(rim)], middle))
        second = cross(normal, first)

        def angle(index: int) -> float:
            offset = subtract(vertices[index], middle)
            return math.atan2(dot(offset, second), dot(offset, first))

        return tuple(sorted(rim, key=angle))


def compacted(vertices: tuple[Vector3, ...], faces: tuple[Face, ...]) -> ConvexPolytope:
    used = sorted({index for face in faces for index in face})
    renumbered = {old: new for new, old in enumerate(used)}
    return ConvexPolytope(
        tuple(vertices[index] for index in used),
        tuple(tuple(renumbered[index] for index in face) for face in faces),
    )
