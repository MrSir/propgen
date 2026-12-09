from collections.abc import Sequence
from pathlib import Path
from typing import Any


class FbxExporter:
    def __init__(self, bpy: Any) -> None:
        self._bpy = bpy

    def export(self, objects: Sequence[Any], path: Path) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        view_layer = self._bpy.context.view_layer
        for scene_object in view_layer.objects:
            scene_object.select_set(False)
        for selected in objects:
            selected.select_set(True)
        view_layer.objects.active = objects[0]
        self._bpy.ops.export_scene.fbx(
            filepath=str(path),
            use_selection=True,
            object_types={"MESH"},
            mesh_smooth_type="FACE",
            path_mode="STRIP",
        )
        return path


def create_fbx_exporter() -> FbxExporter:
    import bpy

    return FbxExporter(bpy)
