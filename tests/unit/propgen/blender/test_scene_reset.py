import sys
from unittest.mock import MagicMock

import pytest_mock

from propgen.blender.scene_reset import SceneReset, create_scene_reset


def test_reset(bpy: MagicMock) -> None:
    assert bpy.context.scene.collection == SceneReset(bpy).reset()
    bpy.ops.wm.read_factory_settings.assert_called_once_with(use_empty=True)


def test_create_scene_reset(bpy: MagicMock, mocker: pytest_mock.MockerFixture) -> None:
    modules = mocker.patch.dict(sys.modules, {"bpy": bpy})
    reset_class = mocker.patch("propgen.blender.scene_reset.SceneReset")

    assert reset_class.return_value == create_scene_reset()

    reset_class.assert_called_once_with(modules["bpy"])
