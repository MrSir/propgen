from typing import Any

from propgen.blender.material_slots import MaterialSlots, create_material_slots
from propgen.constants import UV_LAYER_NAME
from propgen.services.mesh.mesh import Mesh
from propgen.services.mesh.shape import Shape


class MeshObjectBuilder:
    def __init__(self, bpy: Any, materials: MaterialSlots) -> None:
        self._bpy = bpy
        self._materials = materials

    def build(self, name: str, collection: Any, mesh: Mesh) -> Any:
        data = self._bpy.data.meshes.new(name)
        data.from_pydata(mesh.vertices, [], mesh.faces)
        for slot in mesh.slots:
            data.materials.append(self._materials.material(slot))
        data.polygons.foreach_set("material_index", mesh.face_slots)
        data.polygons.foreach_set("use_smooth", mesh.smooth)
        uv_layer = data.uv_layers.new(name=UV_LAYER_NAME)
        uv_layer.data.foreach_set("uv", [value for uv in mesh.loop_uvs for value in uv])
        data.update()
        return self._linked(name, data, collection)

    def build_collision(self, name: str, collection: Any, shape: Shape) -> Any:
        data = self._bpy.data.meshes.new(name)
        data.from_pydata(shape.positions, [], shape.faces)
        data.update()
        return self._linked(name, data, collection)

    def _linked(self, name: str, data: Any, collection: Any) -> Any:
        mesh_object = self._bpy.data.objects.new(name, data)
        collection.objects.link(mesh_object)
        return mesh_object


def create_mesh_object_builder() -> MeshObjectBuilder:
    import bpy

    return MeshObjectBuilder(bpy, create_material_slots())
