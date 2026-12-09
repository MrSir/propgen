from typing import Any


class SceneReset:
    def __init__(self, bpy: Any) -> None:
        self._bpy = bpy

    def reset(self) -> Any:
        self._bpy.ops.wm.read_factory_settings(use_empty=True)
        return self._bpy.context.scene.collection


def create_scene_reset() -> SceneReset:
    import bpy

    return SceneReset(bpy)
