from propgen.services.mesh.mesh import Mesh, MeshAccumulator
from propgen.services.mesh.shape import Shape
from propgen.services.params.prop_parameters import PropParameters
from propgen.services.primitives.primitive_factory import PrimitiveFactory
from propgen.services.uv.box_projector import BoxProjector, create_box_projector


class PropAssembler:
    def __init__(self, factory: PrimitiveFactory, projector: BoxProjector) -> None:
        self._factory = factory
        self._projector = projector

    def mesh(self, parameters: PropParameters) -> Mesh:
        accumulator = MeshAccumulator()
        for part in parameters.parts:
            shape = self._factory.shape(part.primitive).placed(part.placement)
            accumulator.add(shape, self._projector.project(shape), part.slot)
        return accumulator.build()

    def collision(self, parameters: PropParameters) -> tuple[Shape, ...]:
        return tuple(self._factory.shape(shape.primitive).placed(shape.placement) for shape in parameters.collision)


def create_prop_assembler() -> PropAssembler:
    return PropAssembler(PrimitiveFactory(), create_box_projector())
