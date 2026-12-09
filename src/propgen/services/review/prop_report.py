from propgen.services.assembly.prop_assembler import PropAssembler, create_prop_assembler
from propgen.services.mesh.mesh import Mesh
from propgen.services.params.prop_parameters import PropParameters


class PropReport:
    def __init__(self, assembler: PropAssembler) -> None:
        self._assembler = assembler

    def format(self, parameters: PropParameters) -> str:
        mesh = self._assembler.mesh(parameters)
        lines = [f"{parameters.name}: {len(mesh.vertices)} vertices, {mesh.triangle_count} triangles"]
        lines += [
            f"  slot {slot}: {self._slot_triangles(mesh, index)} triangles" for index, slot in enumerate(mesh.slots)
        ]
        lines += [
            f"  LOD{lod}: ratio {ratio:.2f}, about {round(mesh.triangle_count * ratio)} triangles"
            for lod, ratio in enumerate(parameters.lod_ratios)
        ]
        lines.append(f"  bounds {self._bounds(mesh)} m")
        lines.append(f"  collision shapes: {len(parameters.collision)}")
        return "\n".join(lines)

    @staticmethod
    def _slot_triangles(mesh: Mesh, slot_index: int) -> int:
        return sum(len(face) - 2 for face, slot in zip(mesh.faces, mesh.face_slots, strict=True) if slot == slot_index)

    @staticmethod
    def _bounds(mesh: Mesh) -> str:
        spans = (
            max(vertex[axis] for vertex in mesh.vertices) - min(vertex[axis] for vertex in mesh.vertices)
            for axis in range(3)
        )
        return " x ".join(f"{span:.3f}" for span in spans)


def create_prop_report() -> PropReport:
    return PropReport(create_prop_assembler())
