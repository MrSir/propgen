import sys
from unittest.mock import MagicMock

import pytest_mock

from propgen.blender.material_slots import MaterialSlots, create_material_slots
from tests.constants import SLOT_NAME


def test_material_reuses_an_existing_material(bpy: MagicMock) -> None:
    existing = bpy.data.materials.get.return_value

    assert existing == MaterialSlots(bpy).material(SLOT_NAME)

    bpy.data.materials.get.assert_called_once_with(SLOT_NAME)
    bpy.data.materials.new.assert_not_called()


def test_material_creates_a_missing_material(bpy: MagicMock) -> None:
    bpy.data.materials.get.return_value = None

    assert bpy.data.materials.new.return_value == MaterialSlots(bpy).material(SLOT_NAME)

    bpy.data.materials.new.assert_called_once_with(SLOT_NAME)


def test_create_material_slots(bpy: MagicMock, mocker: pytest_mock.MockerFixture) -> None:
    modules = mocker.patch.dict(sys.modules, {"bpy": bpy})
    slots_class = mocker.patch("propgen.blender.material_slots.MaterialSlots")

    assert slots_class.return_value == create_material_slots()

    slots_class.assert_called_once_with(modules["bpy"])
