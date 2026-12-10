import sys
from unittest.mock import MagicMock

import pytest_mock

from propgen.blender.material_slots import MaterialSlots
from propgen.blender.mesh_object_builder import MeshObjectBuilder, create_mesh_object_builder
from propgen.constants import UV_LAYER_NAME
from propgen.services.mesh.mesh import Mesh
from propgen.services.mesh.shape import Shape
from tests.constants import OTHER_SLOT_NAME, PROP_NAME, SLOT_NAME

MESH = Mesh(
    vertices=((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (1.0, 1.0, 0.0), (0.0, 1.0, 0.0)),
    faces=((0, 1, 2), (0, 2, 3)),
    face_slots=(0, 1),
    face_uvs=(((0.0, 0.0), (1.0, 0.0), (1.0, 1.0)), ((0.0, 0.0), (1.0, 1.0), (0.0, 1.0))),
    smooth=(True, False),
    slots=(SLOT_NAME, OTHER_SLOT_NAME),
)
SHAPE = Shape(((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)), ((0, 1, 2),), (False,))


def test_build(bpy: MagicMock, mocker: pytest_mock.MockerFixture) -> None:
    materials = mocker.MagicMock(spec=MaterialSlots)
    materials.material.side_effect = lambda slot: f"material {slot}"
    collection = mocker.MagicMock()
    data = bpy.data.meshes.new.return_value

    assert bpy.data.objects.new.return_value == MeshObjectBuilder(bpy, materials).build(PROP_NAME, collection, MESH)

    bpy.data.meshes.new.assert_called_once_with(PROP_NAME)
    data.from_pydata.assert_called_once_with(MESH.vertices, [], MESH.faces)
    assert [
        mocker.call(f"material {SLOT_NAME}"),
        mocker.call(f"material {OTHER_SLOT_NAME}"),
    ] == data.materials.append.call_args_list
    assert [
        mocker.call("material_index", MESH.face_slots),
        mocker.call("use_smooth", MESH.smooth),
    ] == data.polygons.foreach_set.call_args_list
    data.uv_layers.new.assert_called_once_with(name=UV_LAYER_NAME)
    data.uv_layers.new.return_value.data.foreach_set.assert_called_once_with(
        "uv", [0.0, 0.0, 1.0, 0.0, 1.0, 1.0, 0.0, 0.0, 1.0, 1.0, 0.0, 1.0]
    )
    data.update.assert_called_once()
    bpy.data.objects.new.assert_called_once_with(PROP_NAME, data)
    collection.objects.link.assert_called_once_with(bpy.data.objects.new.return_value)


def test_build_collision(bpy: MagicMock, mocker: pytest_mock.MockerFixture) -> None:
    materials = mocker.MagicMock(spec=MaterialSlots)
    collection = mocker.MagicMock()
    data = bpy.data.meshes.new.return_value

    result = MeshObjectBuilder(bpy, materials).build_collision("UCX_Prop_00", collection, SHAPE)

    assert bpy.data.objects.new.return_value == result
    data.from_pydata.assert_called_once_with(SHAPE.positions, [], SHAPE.faces)
    data.materials.append.assert_not_called()
    data.uv_layers.new.assert_not_called()
    bpy.data.objects.new.assert_called_once_with("UCX_Prop_00", data)
    collection.objects.link.assert_called_once_with(result)
    materials.material.assert_not_called()


def test_create_mesh_object_builder(bpy: MagicMock, mocker: pytest_mock.MockerFixture) -> None:
    modules = mocker.patch.dict(sys.modules, {"bpy": bpy})
    builder_class = mocker.patch("propgen.blender.mesh_object_builder.MeshObjectBuilder")
    create_slots = mocker.patch("propgen.blender.mesh_object_builder.create_material_slots")

    assert builder_class.return_value == create_mesh_object_builder()

    builder_class.assert_called_once_with(modules["bpy"], create_slots.return_value)
