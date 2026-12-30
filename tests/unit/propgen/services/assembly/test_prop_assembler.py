import pytest
import pytest_mock

from propgen.services.assembly.prop_assembler import PropAssembler, create_prop_assembler
from propgen.services.geometry.placement import Placement
from propgen.services.mesh.shape import Shape
from propgen.services.params.prop_parameters import BoxSpec, CollisionParameters, PartParameters, PropParameters
from propgen.services.primitives.primitive_factory import PrimitiveFactory
from propgen.services.uv.bounded_projector import BoundedProjector
from propgen.services.uv.box_projector import BoxProjector
from propgen.services.uv.fit_projector import FitProjector
from tests.constants import OTHER_SLOT_NAME, PROP_NAME, SLOT_NAME

TRIANGLE = Shape(((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)), ((0, 1, 2),), (False,))
UVS = (((0.0, 0.0), (1.0, 0.0), (0.0, 1.0)),)
SHIFT = Placement(origin=(0.0, 0.0, 5.0))
FIT_UVS = (((0.5, 0.5), (1.0, 0.5), (0.5, 1.0)),)
TURNED_UVS = (((0.0, 0.0), (0.0, 1.0), (-1.0, 0.0)),)
TURNED_FIT_UVS = (((-0.5, 0.5), (-0.5, 1.0), (-1.0, 0.5)),)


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

    mesh = PropAssembler(
        factory, projector, mocker.MagicMock(spec=FitProjector), mocker.MagicMock(spec=BoundedProjector)
    ).mesh(parameters())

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

    assert (TRIANGLE.placed(SHIFT),) == PropAssembler(
        factory, projector, mocker.MagicMock(spec=FitProjector), mocker.MagicMock(spec=BoundedProjector)
    ).collision(parameters())

    factory.shape.assert_called_once_with(BoxSpec((3.0, 3.0, 3.0)))
    projector.project.assert_not_called()


def test_create_prop_assembler(mocker: pytest_mock.MockerFixture) -> None:
    assembler_class = mocker.patch("propgen.services.assembly.prop_assembler.PropAssembler")
    factory_class = mocker.patch("propgen.services.assembly.prop_assembler.PrimitiveFactory")
    create_projector = mocker.patch("propgen.services.assembly.prop_assembler.create_box_projector")
    fit_projector_class = mocker.patch("propgen.services.assembly.prop_assembler.FitProjector")

    bounded_projector_class = mocker.patch("propgen.services.assembly.prop_assembler.BoundedProjector")

    assert assembler_class.return_value == create_prop_assembler()

    assembler_class.assert_called_once_with(
        factory_class.return_value,
        create_projector.return_value,
        fit_projector_class.return_value,
        bounded_projector_class.return_value,
    )
    bounded_projector_class.assert_called_once_with(create_projector.return_value)


def test_mesh_projects_a_fit_uv_part_with_the_fit_projector(mocker: pytest_mock.MockerFixture) -> None:
    factory = mocker.MagicMock(spec=PrimitiveFactory)
    factory.shape.return_value = TRIANGLE
    projector = mocker.MagicMock(spec=BoxProjector)
    projector.project.return_value = UVS
    fit_projector = mocker.MagicMock(spec=FitProjector)
    fit_projector.project.return_value = FIT_UVS
    fitted = PartParameters(BoxSpec((1.0, 1.0, 1.0)), SHIFT, SLOT_NAME, fit_uv=True)
    plain = PartParameters(BoxSpec((2.0, 2.0, 2.0)), Placement(), OTHER_SLOT_NAME)

    mesh = PropAssembler(factory, projector, fit_projector, mocker.MagicMock(spec=BoundedProjector)).mesh(
        PropParameters(PROP_NAME, (1.0,), (fitted, plain), ())
    )

    fit_projector.project.assert_called_once_with(TRIANGLE.placed(SHIFT))
    projector.project.assert_called_once_with(TRIANGLE)
    assert FIT_UVS + UVS == mesh.face_uvs


@pytest.mark.parametrize(("fit_uv", "turned"), [(False, TURNED_UVS), (True, TURNED_FIT_UVS)])
def test_mesh_turns_the_uvs_of_a_turn_uv_part_only(
    fit_uv: bool,
    turned: tuple[tuple[tuple[float, float], ...], ...],
    mocker: pytest_mock.MockerFixture,
) -> None:
    factory = mocker.MagicMock(spec=PrimitiveFactory)
    factory.shape.return_value = TRIANGLE
    projector = mocker.MagicMock(spec=BoxProjector)
    projector.project.return_value = UVS
    fit_projector = mocker.MagicMock(spec=FitProjector)
    fit_projector.project.return_value = FIT_UVS
    turning = PartParameters(BoxSpec((1.0, 1.0, 1.0)), SHIFT, SLOT_NAME, fit_uv=fit_uv, turn_uv=True)
    plain = PartParameters(BoxSpec((2.0, 2.0, 2.0)), Placement(), OTHER_SLOT_NAME)

    mesh = PropAssembler(factory, projector, fit_projector, mocker.MagicMock(spec=BoundedProjector)).mesh(
        PropParameters(PROP_NAME, (1.0,), (turning, plain), ())
    )

    assert turned + UVS == mesh.face_uvs


@pytest.mark.parametrize("fit_uv", [False, True])
def test_mesh_projects_a_bounded_uv_part_with_the_bounded_projector_unless_it_is_fitted(
    fit_uv: bool, mocker: pytest_mock.MockerFixture
) -> None:
    factory = mocker.MagicMock(spec=PrimitiveFactory)
    factory.shape.return_value = TRIANGLE
    projector = mocker.MagicMock(spec=BoxProjector)
    fit_projector = mocker.MagicMock(spec=FitProjector)
    fit_projector.project.return_value = FIT_UVS
    bounded_projector = mocker.MagicMock(spec=BoundedProjector)
    bounded_projector.project.return_value = UVS
    part = PartParameters(BoxSpec((1.0, 1.0, 1.0)), SHIFT, SLOT_NAME, fit_uv=fit_uv, bounded_uv=True)

    mesh = PropAssembler(factory, projector, fit_projector, bounded_projector).mesh(
        PropParameters(PROP_NAME, (1.0,), (part,), ())
    )

    assert (FIT_UVS if fit_uv else UVS) == mesh.face_uvs
    assert (0 if fit_uv else 1) == bounded_projector.project.call_count
    projector.project.assert_not_called()
