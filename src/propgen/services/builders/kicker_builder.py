import math

from propgen.constants import KICKER_MAX_WEDGE_DEGREES, KICKER_SLOT
from propgen.services.builders.chamfered_solids import VertexPool, without_repeats
from propgen.services.builders.kicker_parameters import KickerParameters
from propgen.services.geometry.placement import Placement
from propgen.services.geometry.vector_math import Vector2, Vector3
from propgen.services.mesh.shape import Face
from propgen.services.params.prop_parameters import CollisionParameters, MeshSpec, PartParameters, PropShapes


class KickerBuilder:
    def __init__(self, parameters: KickerParameters) -> None:
        self._parameters = parameters

    def build(self) -> PropShapes:
        arc = self._arc()
        smooth_top = self._solid(arc, True)
        part = PartParameters(primitive=smooth_top, placement=Placement(), slot=KICKER_SLOT)
        wedges = tuple(
            CollisionParameters(primitive=self._solid(arc[start : start + 2], False), placement=Placement())
            for start in range(len(arc) - 1)
        )
        return PropShapes(parts=(part,), collision=wedges)

    def _arc(self) -> tuple[Vector2, ...]:
        lip = math.radians(self._parameters.lip_angle)
        radius = self._parameters.height / (1.0 - math.cos(lip))
        segments = math.ceil(self._parameters.lip_angle / KICKER_MAX_WEDGE_DEGREES)
        start = -radius * math.sin(lip) / 2.0
        inner = tuple(
            (start + radius * math.sin(angle), radius * (1.0 - math.cos(angle)))
            for angle in (lip * index / segments for index in range(1, segments))
        )
        return ((start, 0.0), *inner, (-start, self._parameters.height))

    def _solid(self, arc: tuple[Vector2, ...], smooth_top: bool) -> MeshSpec:
        pool = VertexPool()
        half = self._parameters.width / 2.0
        faces: list[Face] = []
        smooth: list[bool] = []

        def face(is_smooth: bool, *corners: Vector3) -> None:
            indices = without_repeats(tuple(pool.index(corner) for corner in corners))
            if len(set(indices)) >= 3:
                faces.append(indices)
                smooth.append(is_smooth)

        for (near, low), (far, high) in zip(arc, arc[1:], strict=False):
            face(smooth_top, (near, -half, low), (far, -half, high), (far, half, high), (near, half, low))
            face(False, (near, -half, 0.0), (near, half, 0.0), (far, half, 0.0), (far, -half, 0.0))
            face(False, (near, -half, 0.0), (far, -half, 0.0), (far, -half, high), (near, -half, low))
            face(False, (near, half, low), (far, half, high), (far, half, 0.0), (near, half, 0.0))
        (first, first_height), (last, last_height) = arc[0], arc[-1]
        face(False, (first, -half, 0.0), (first, -half, first_height), (first, half, first_height), (first, half, 0.0))
        face(False, (last, -half, 0.0), (last, half, 0.0), (last, half, last_height), (last, -half, last_height))
        return MeshSpec(positions=pool.positions, faces=tuple(faces), smooth=tuple(smooth))
