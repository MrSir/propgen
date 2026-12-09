from typing import Any

from propgen.constants import DECIMATE_MODIFIER_NAME


class LodMaker:
    def __init__(self, bpy: Any) -> None:
        self._bpy = bpy

    def make(self, source: Any, name: str, ratio: float, collection: Any) -> Any:
        modifier = source.modifiers.new(name=DECIMATE_MODIFIER_NAME, type="DECIMATE")
        modifier.ratio = ratio
        try:
            evaluated = source.evaluated_get(self._bpy.context.evaluated_depsgraph_get())
            data = self._bpy.data.meshes.new_from_object(evaluated)
        finally:
            source.modifiers.remove(modifier)
        data.name = name
        lod_object = self._bpy.data.objects.new(name, data)
        collection.objects.link(lod_object)
        return lod_object


def create_lod_maker() -> LodMaker:
    import bpy

    return LodMaker(bpy)
