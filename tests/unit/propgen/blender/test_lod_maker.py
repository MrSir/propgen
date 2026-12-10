import sys
from unittest.mock import MagicMock

import pytest
import pytest_mock

from propgen.blender.lod_maker import LodMaker, create_lod_maker
from propgen.constants import DECIMATE_MODIFIER_NAME
from tests.constants import LOD_RATIO


def test_make(bpy: MagicMock, mocker: pytest_mock.MockerFixture) -> None:
    source = mocker.MagicMock()
    collection = mocker.MagicMock()
    modifier = source.modifiers.new.return_value
    data = bpy.data.meshes.new_from_object.return_value

    result = LodMaker(bpy).make(source, "Prop_LOD1", LOD_RATIO, collection)

    assert bpy.data.objects.new.return_value == result
    source.modifiers.new.assert_called_once_with(name=DECIMATE_MODIFIER_NAME, type="DECIMATE")
    assert LOD_RATIO == modifier.ratio
    source.evaluated_get.assert_called_once_with(bpy.context.evaluated_depsgraph_get.return_value)
    bpy.data.meshes.new_from_object.assert_called_once_with(source.evaluated_get.return_value)
    source.modifiers.remove.assert_called_once_with(modifier)
    assert "Prop_LOD1" == data.name
    bpy.data.objects.new.assert_called_once_with("Prop_LOD1", data)
    collection.objects.link.assert_called_once_with(result)


def test_make_removes_the_modifier_when_evaluation_fails(bpy: MagicMock, mocker: pytest_mock.MockerFixture) -> None:
    source = mocker.MagicMock()
    bpy.data.meshes.new_from_object.side_effect = RuntimeError("evaluation failed")

    with pytest.raises(RuntimeError, match="evaluation failed"):
        LodMaker(bpy).make(source, "Prop_LOD1", LOD_RATIO, mocker.MagicMock())

    source.modifiers.remove.assert_called_once_with(source.modifiers.new.return_value)
    bpy.data.objects.new.assert_not_called()


def test_create_lod_maker(bpy: MagicMock, mocker: pytest_mock.MockerFixture) -> None:
    modules = mocker.patch.dict(sys.modules, {"bpy": bpy})
    maker_class = mocker.patch("propgen.blender.lod_maker.LodMaker")

    assert maker_class.return_value == create_lod_maker()

    maker_class.assert_called_once_with(modules["bpy"])
