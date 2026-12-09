from typing import Any


class MaterialSlots:
    def __init__(self, bpy: Any) -> None:
        self._bpy = bpy

    def material(self, slot: str) -> Any:
        existing = self._bpy.data.materials.get(slot)
        if existing is not None:
            return existing
        return self._bpy.data.materials.new(slot)


def create_material_slots() -> MaterialSlots:
    import bpy

    return MaterialSlots(bpy)
