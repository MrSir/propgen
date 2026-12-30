import math
from itertools import product

from propgen.constants import ASSEMBLY_SNAP_DISTANCE, AXIS_SIGNS
from propgen.services.geometry.convex_polytope import centroid
from propgen.services.geometry.vector_math import Vector3, dot, polygon_normal
from propgen.services.mesh.shape import Face
from propgen.services.params.prop_parameters import MeshSpec


def snapped(value: float) -> float:
    return 0.0 if value < ASSEMBLY_SNAP_DISTANCE else value


def without_repeats(face: tuple[int, ...]) -> Face:
    return tuple(index for place, index in enumerate(face) if index != face[place - 1])


class VertexPool:
    def __init__(self) -> None:
        self._indices: dict[Vector3, int] = {}

    def index(self, point: Vector3) -> int:
        return self._indices.setdefault(point, len(self._indices))

    @property
    def positions(self) -> tuple[Vector3, ...]:
        return tuple(self._indices)


class ChamferedBox:
    def __init__(self, size: Vector3, bevel: float) -> None:
        self._half = (size[0] / 2.0, size[1] / 2.0, size[2] / 2.0)
        self._inner = tuple(snapped(half - snapped(bevel)) for half in self._half)

    def mesh(self) -> MeshSpec:
        pool = VertexPool()
        faces = []
        for corners in self._outlines():
            face = without_repeats(tuple(pool.index(point) for point in corners))
            if len(set(face)) >= 3:
                faces.append(face)
        positions = pool.positions
        return MeshSpec(
            positions=positions,
            faces=tuple(self._outward(positions, face) for face in faces),
            smooth=tuple(False for _ in faces),
        )

    def _corner(self, signs: tuple[float, ...], axis: int) -> Vector3:
        point = [signs[each] * (self._half[each] if each == axis else self._inner[each]) for each in range(3)]
        return (point[0] + 0.0, point[1] + 0.0, point[2] + 0.0)

    def _outlines(self) -> list[tuple[Vector3, ...]]:
        return [*self._sides(), *self._edges(), *self._tips()]

    def _sides(self) -> list[tuple[Vector3, ...]]:
        outlines: list[tuple[Vector3, ...]] = []
        for axis, sign in product(range(3), AXIS_SIGNS):
            first, second = (axis + 1) % 3, (axis + 2) % 3
            corners = []
            for u, v in ((-1.0, -1.0), (1.0, -1.0), (1.0, 1.0), (-1.0, 1.0)):
                signs = [0.0, 0.0, 0.0]
                signs[axis], signs[first], signs[second] = sign, u, v
                corners.append(self._corner(tuple(signs), axis))
            outlines.append(tuple(corners))
        return outlines

    def _edges(self) -> list[tuple[Vector3, ...]]:
        outlines: list[tuple[Vector3, ...]] = []
        for along in range(3):
            first, second = (along + 1) % 3, (along + 2) % 3
            for u, v in product(AXIS_SIGNS, AXIS_SIGNS):
                ends = []
                for end in AXIS_SIGNS:
                    signs = [0.0, 0.0, 0.0]
                    signs[along], signs[first], signs[second] = end, u, v
                    ends.append(tuple(signs))
                outlines.append((
                    self._corner(ends[0], first),
                    self._corner(ends[1], first),
                    self._corner(ends[1], second),
                    self._corner(ends[0], second),
                ))
        return outlines

    def _tips(self) -> list[tuple[Vector3, ...]]:
        return [
            tuple(self._corner(signs, axis) for axis in range(3))
            for signs in product(AXIS_SIGNS, AXIS_SIGNS, AXIS_SIGNS)
        ]

    @staticmethod
    def _outward(positions: tuple[Vector3, ...], face: Face) -> Face:
        points = tuple(positions[index] for index in face)
        if dot(polygon_normal(points), centroid(points)) > 0.0:
            return face
        return face[::-1]


class ChamferedCylinder:
    def __init__(self, diameter: float, height: float, bevel: float, segments: int) -> None:
        self._radius = diameter / 2.0
        self._half_height = height / 2.0
        self._bevel = snapped(bevel)
        self._segments = segments

    def mesh(self) -> MeshSpec:
        pool = VertexPool()
        rings = [tuple(pool.index(point) for point in self._ring(radius, z)) for radius, z in self._profile()]
        faces: list[Face] = []
        smooth: list[bool] = []
        radii = [radius for radius, _ in self._profile()]
        for level in range(len(rings) - 1):
            upright = radii[level] == self._radius and radii[level + 1] == self._radius
            for start in range(self._segments):
                end = (start + 1) % self._segments
                quad = (rings[level][start], rings[level][end], rings[level + 1][end], rings[level + 1][start])
                face = without_repeats(quad)
                if len(set(face)) >= 3:
                    faces.append(face)
                    smooth.append(upright)
        for cap in (without_repeats(rings[0][::-1]), without_repeats(rings[-1])):
            if len(set(cap)) >= 3:
                faces.append(cap)
                smooth.append(False)
        return MeshSpec(positions=pool.positions, faces=tuple(faces), smooth=tuple(smooth))

    def _profile(self) -> list[tuple[float, float]]:
        inner_radius = snapped(self._radius - self._bevel)
        inner_height = snapped(self._half_height - self._bevel)
        levels = [
            (inner_radius, -self._half_height),
            (self._radius, -inner_height),
            (self._radius, inner_height),
            (inner_radius, self._half_height),
        ]
        return [level for place, level in enumerate(levels) if place == 0 or level != levels[place - 1]]

    def _ring(self, radius: float, height: float) -> tuple[Vector3, ...]:
        if radius == 0.0:
            return ((0.0, 0.0, height + 0.0),) * self._segments
        step = 2.0 * math.pi / self._segments
        return tuple(
            (radius * math.cos(step * index), radius * math.sin(step * index), height + 0.0)
            for index in range(self._segments)
        )
