from propgen.services.mesh.shape import Shape
from propgen.services.params.prop_parameters import (
    BoxSpec,
    CylinderSpec,
    ExtrusionSpec,
    MeshSpec,
    PrimitiveSpec,
    TubeSpec,
)
from propgen.services.primitives.box import BoxPrimitive
from propgen.services.primitives.cylinder import CylinderPrimitive
from propgen.services.primitives.extrusion import ExtrusionPrimitive
from propgen.services.primitives.tube import TubePrimitive


class PrimitiveFactory:
    def shape(self, spec: PrimitiveSpec) -> Shape:
        if isinstance(spec, BoxSpec):
            return BoxPrimitive(spec.size).shape()
        if isinstance(spec, CylinderSpec):
            return CylinderPrimitive(spec.radius, spec.height, spec.segments).shape()
        if isinstance(spec, TubeSpec):
            return TubePrimitive(spec.path, spec.radius, spec.segments, spec.capped).shape()
        if isinstance(spec, ExtrusionSpec):
            return ExtrusionPrimitive(spec.profile, spec.depth).shape()
        if isinstance(spec, MeshSpec):
            return Shape(spec.positions, spec.faces, spec.smooth or tuple(False for _ in spec.faces))
        raise TypeError(f"unknown primitive {spec!r}")
