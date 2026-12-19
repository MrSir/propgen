from propgen.constants import FENCE_POST, FENCE_POST_SLOT, FENCE_RAIL_PATH_SEGMENTS, FENCE_RAIL_SLOT
from propgen.services.builders.fence_parameters import FenceParameters
from propgen.services.geometry.placement import Placement
from propgen.services.geometry.vector_math import Vector3
from propgen.services.params.prop_parameters import (
    BoxSpec,
    CollisionParameters,
    CylinderSpec,
    PartParameters,
    PropShapes,
    TubeSpec,
)


class FenceBuilder:
    def __init__(self, parameters: FenceParameters) -> None:
        self._parameters = parameters

    def build(self) -> PropShapes:
        if self._parameters.piece == FENCE_POST:
            return self._post()
        return self._span()

    def _post(self) -> PropShapes:
        fence = self._parameters
        cylinder = CylinderSpec(
            radius=fence.post_radius, height=fence.post_height + fence.post_embed, segments=fence.post_segments
        )
        placement = Placement(origin=(0.0, 0.0, -fence.post_embed))
        return PropShapes(
            parts=(PartParameters(primitive=cylinder, placement=placement, slot=FENCE_POST_SLOT),),
            collision=(CollisionParameters(primitive=cylinder, placement=placement),),
        )

    def _span(self) -> PropShapes:
        return PropShapes(
            parts=tuple(self._rail(height) for height in self._parameters.rail_heights),
            collision=(self._span_collision(),),
        )

    def _rail(self, height: float) -> PartParameters:
        fence = self._parameters
        path = tuple(self._rail_point(height, index) for index in range(FENCE_RAIL_PATH_SEGMENTS + 1))
        return PartParameters(
            primitive=TubeSpec(path=path, radius=fence.rail_radius, segments=fence.rail_segments, capped=True),
            placement=Placement(),
            slot=FENCE_RAIL_SLOT,
            turn_uv=True,
        )

    def _rail_point(self, height: float, index: int) -> Vector3:
        fence = self._parameters
        along = index / FENCE_RAIL_PATH_SEGMENTS
        bend = 4.0 * along * (1.0 - along)
        overlap = fence.end_overlap * ((index == FENCE_RAIL_PATH_SEGMENTS) - (index == 0))
        return (fence.span_length * along + overlap, fence.lean * bend, height - fence.sag * bend)

    def _span_collision(self) -> CollisionParameters:
        fence = self._parameters
        bottom = fence.rail_heights[0] - fence.sag - fence.rail_radius
        top = fence.rail_heights[-1] + fence.rail_radius
        return CollisionParameters(
            primitive=BoxSpec(size=(fence.span_length, 2.0 * fence.rail_radius + abs(fence.lean), top - bottom)),
            placement=Placement(origin=(fence.span_length / 2.0, fence.lean / 2.0, (bottom + top) / 2.0)),
        )
