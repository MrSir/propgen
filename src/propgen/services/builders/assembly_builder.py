from propgen.constants import ASSEMBLY_CYLINDER
from propgen.services.builders.assembly_parameters import AssemblyParameters, AssemblyPiece
from propgen.services.builders.chamfered_solids import ChamferedBox, ChamferedCylinder
from propgen.services.params.prop_parameters import MeshSpec, PartParameters, PropShapes


class AssemblyBuilder:
    def __init__(self, parameters: AssemblyParameters) -> None:
        self._parameters = parameters

    def build(self) -> PropShapes:
        return PropShapes(parts=tuple(self._part(piece) for piece in self._parameters.pieces), collision=())

    def _part(self, piece: AssemblyPiece) -> PartParameters:
        return PartParameters(primitive=self._mesh(piece), placement=piece.placement, slot=piece.slot, bounded_uv=True)

    @staticmethod
    def _mesh(piece: AssemblyPiece) -> MeshSpec:
        if piece.shape == ASSEMBLY_CYLINDER:
            return ChamferedCylinder(piece.size[0], piece.size[2], piece.bevel, piece.segments).mesh()
        return ChamferedBox(piece.size, piece.bevel).mesh()
