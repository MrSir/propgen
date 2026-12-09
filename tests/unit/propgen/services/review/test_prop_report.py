import pytest_mock

from propgen.services.assembly.prop_assembler import PropAssembler
from propgen.services.geometry.placement import Placement
from propgen.services.mesh.mesh import Mesh
from propgen.services.params.prop_parameters import BoxSpec, CollisionParameters, PartParameters, PropParameters
from propgen.services.review.prop_report import PropReport, create_prop_report
from tests.constants import OTHER_SLOT_NAME, PROP_NAME, SLOT_NAME

MESH = Mesh(
    vertices=((0.0, 0.0, 0.0), (2.0, 0.0, 0.0), (2.0, 1.0, 0.5), (0.0, 1.0, 0.5)),
    faces=((0, 1, 2, 3), (0, 1, 2)),
    face_slots=(0, 1),
    face_uvs=((), ()),
    smooth=(False, False),
    slots=(SLOT_NAME, OTHER_SLOT_NAME),
)


def parameters() -> PropParameters:
    return PropParameters(
        name=PROP_NAME,
        lod_ratios=(1.0, 0.5),
        parts=(PartParameters(BoxSpec((1.0, 1.0, 1.0)), Placement(), SLOT_NAME),),
        collision=(CollisionParameters(BoxSpec((1.0, 1.0, 1.0)), Placement()),),
    )


def test_format(mocker: pytest_mock.MockerFixture) -> None:
    assembler = mocker.MagicMock(spec=PropAssembler)
    assembler.mesh.return_value = MESH

    text = PropReport(assembler).format(parameters())

    assert (
        f"{PROP_NAME}: 4 vertices, 3 triangles\n"
        f"  slot {SLOT_NAME}: 2 triangles\n"
        f"  slot {OTHER_SLOT_NAME}: 1 triangles\n"
        "  LOD0: ratio 1.00, about 3 triangles\n"
        "  LOD1: ratio 0.50, about 2 triangles\n"
        "  bounds 2.000 x 1.000 x 0.500 m\n"
        "  collision shapes: 1"
    ) == text
    assembler.mesh.assert_called_once_with(parameters())


def test_create_prop_report(mocker: pytest_mock.MockerFixture) -> None:
    report_class = mocker.patch("propgen.services.review.prop_report.PropReport")
    create_assembler = mocker.patch("propgen.services.review.prop_report.create_prop_assembler")

    assert report_class.return_value == create_prop_report()

    report_class.assert_called_once_with(create_assembler.return_value)
