from propgen.services.mesh.mesh import Mesh, MeshAccumulator
from propgen.services.mesh.shape import Shape
from propgen.services.params.prop_parameters import PropParameters
from propgen.services.primitives.primitive_factory import PrimitiveFactory
from propgen.services.uv.box_projector import BoxProjector, create_box_projector
from propgen.services.uv.fit_projector import FitProjector
from propgen.services.uv.quarter_turn import quarter_turn


class PropAssembler:
    def __init__(self, factory: PrimitiveFactory, projector: BoxProjector, fit_projector: FitProjector) -> None:
        self._factory = factory
        self._projector = projector
        self._fit_projector = fit_projector

    def mesh(self, parameters: PropParameters) -> Mesh:
        accumulator = MeshAccumulator()
        for part in parameters.parts:
            shape = self._factory.shape(part.primitive).placed(part.placement)
            projector = self._fit_projector if part.fit_uv else self._projector
            face_uvs = projector.project(shape)
            accumulator.add(shape, quarter_turn(face_uvs) if part.turn_uv else face_uvs, part.slot)
        return accumulator.build()

    def collision(self, parameters: PropParameters) -> tuple[Shape, ...]:
        return tuple(self._factory.shape(shape.primitive).placed(shape.placement) for shape in parameters.collision)


def create_prop_assembler() -> PropAssembler:
    return PropAssembler(PrimitiveFactory(), create_box_projector(), FitProjector())
