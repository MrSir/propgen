from dataclasses import dataclass
from pathlib import Path
from typing import Any

import bpy

from propgen.blender.scene_reset import create_scene_reset


@dataclass(frozen=True)
class FbxMesh:
    name: str
    triangle_count: int
    slots: tuple[str, ...]
    dimensions: tuple[float, float, float]
    uv_spans: tuple[tuple[float, float], ...]


class FbxSnapshotTaker:
    def meshes(self, path: Path) -> dict[str, FbxMesh]:
        create_scene_reset().reset()
        bpy.ops.import_scene.fbx(filepath=str(path))
        return {
            mesh_object.name: self._mesh(mesh_object) for mesh_object in bpy.data.objects if mesh_object.type == "MESH"
        }

    def _mesh(self, mesh_object: Any) -> FbxMesh:
        data = mesh_object.data
        return FbxMesh(
            name=mesh_object.name,
            triangle_count=sum(len(polygon.vertices) - 2 for polygon in data.polygons),
            slots=tuple(material.name for material in data.materials),
            dimensions=(mesh_object.dimensions.x, mesh_object.dimensions.y, mesh_object.dimensions.z),
            uv_spans=self._uv_spans(data),
        )

    @staticmethod
    def _uv_spans(data: Any) -> tuple[tuple[float, float], ...]:
        if not data.uv_layers:
            return ()
        uvs = data.uv_layers[0].data
        spans = []
        for polygon in data.polygons:
            corners = [uvs[loop].uv for loop in polygon.loop_indices]
            spans.append((
                max(c[0] for c in corners) - min(c[0] for c in corners),
                max(c[1] for c in corners) - min(c[1] for c in corners),
            ))
        return tuple(spans)
