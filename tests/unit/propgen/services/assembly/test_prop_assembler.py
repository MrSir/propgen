import pytest_mock

from propgen.services.assembly.prop_assembler import PropAssembler, create_prop_assembler
from propgen.services.geometry.placement import Placement
from propgen.services.mesh.shape import Shape
from propgen.services.params.prop_parameters import BoxSpec, CollisionParameters, PartParameters, PropParameters
from propgen.services.primitives.primitive_factory import PrimitiveFactory
from propgen.services.uv.box_projector import BoxProjector
from tests.constants import OTHER_SLOT_NAME, PROP_NAME, SLOT_NAME

TRIANGLE = Shape(((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)), ((0, 1, 2),), (False,))
UVS = (((0.0, 0.0), (1.0, 0.0), (0.0, 1.0)),)
SHIFT = Placement(origin=(0.0, 0.0, 5.0))


def parameters() -> PropParameters:
    return PropParameters(
        name=PROP_NAME,
        lod_ratios=(1.0,),
        parts=(
            PartParameters(BoxSpec((1.0, 1.0, 1.0)), SHIFT, SLOT_NAME),
            PartParameters(BoxSpec((2.0, 2.0, 2.0)), Placement(), OTHER_SLOT_NAME),
        ),
        collision=(CollisionParameters(BoxSpec((3.0, 3.0, 3.0)), SHIFT),),
    )


def test_mesh_places_each_part_before_projecting(mocker: pytest_mock.MockerFixture) -> None:
    factory = mocker.MagicMock(spec=PrimitiveFactory)
    factory.shape.return_value = TRIANGLE
    projector = mocker.MagicMock(spec=BoxProjector)
    projector.project.return_value = UVS

    mesh = PropAssembler(factory, projector).mesh(parameters())

    assert [
        mocker.call(BoxSpec((1.0, 1.0, 1.0))),
        mocker.call(BoxSpec((2.0, 2.0, 2.0))),
    ] == factory.shape.call_args_list
    assert [mocker.call(TRIANGLE.placed(SHIFT)), mocker.call(TRIANGLE)] == projector.project.call_args_list
    assert (SLOT_NAME, OTHER_SLOT_NAME) == mesh.slots
    assert (0, 1) == mesh.face_slots
    assert TRIANGLE.placed(SHIFT).positions + TRIANGLE.positions == mesh.vertices
    assert UVS + UVS == mesh.face_uvs


def test_collision_places_each_shape(mocker: pytest_mock.MockerFixture) -> None:
    factory = mocker.MagicMock(spec=PrimitiveFactory)
    factory.shape.return_value = TRIANGLE
    projector = mocker.MagicMock(spec=BoxProjector)

    assert (TRIANGLE.placed(SHIFT),) == PropAssembler(factory, projector).collision(parameters())

    factory.shape.assert_called_once_with(BoxSpec((3.0, 3.0, 3.0)))
    projector.project.assert_not_called()


def test_create_prop_assembler(mocker: pytest_mock.MockerFixture) -> None:
    assembler_class = mocker.patch("propgen.services.assembly.prop_assembler.PropAssembler")
    factory_class = mocker.patch("propgen.services.assembly.prop_assembler.PrimitiveFactory")
    create_projector = mocker.patch("propgen.services.assembly.prop_assembler.create_box_projector")

    assert assembler_class.return_value == create_prop_assembler()

    assembler_class.assert_called_once_with(factory_class.return_value, create_projector.return_value)
