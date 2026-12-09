import pytest
import pytest_mock

from propgen.constants import UV_METRES_PER_UNIT
from propgen.services.mesh.shape import Shape
from propgen.services.primitives.box import BoxPrimitive
from propgen.services.uv.box_projector import BoxProjector, create_box_projector
from tests.constants import BOX_SIZE, TWO_METRE_FACE_UV_SPAN
from tests.helpers import flat


def spans(corners: tuple[tuple[float, float], ...]) -> tuple[float, float]:
    us = [corner[0] for corner in corners]
    vs = [corner[1] for corner in corners]
    return (max(us) - min(us), max(vs) - min(vs))


def test_project_gives_a_two_metre_face_a_uv_span_of_two() -> None:
    face_uvs = BoxProjector(UV_METRES_PER_UNIT).project(BoxPrimitive(BOX_SIZE).shape())
    top, bottom = face_uvs[1], face_uvs[0]

    assert pytest.approx((TWO_METRE_FACE_UV_SPAN, 1.0)) == spans(top)
    assert pytest.approx((TWO_METRE_FACE_UV_SPAN, 1.0)) == spans(bottom)


def test_project_gives_every_box_face_its_world_size() -> None:
    face_uvs = BoxProjector(UV_METRES_PER_UNIT).project(BoxPrimitive(BOX_SIZE).shape())

    assert sorted([(2.0, 1.0)] * 4 + [(1.0, 1.0)] * 2) == sorted(
        tuple(round(span, 9) for span in spans(corners)) for corners in face_uvs
    )


def test_project_divides_by_the_metres_per_unit() -> None:
    face_uvs = BoxProjector(2.0).project(BoxPrimitive(BOX_SIZE).shape())
    assert pytest.approx((1.0, 0.5)) == spans(face_uvs[1])


@pytest.mark.parametrize(
    ("points", "expected"),
    [
        (((1.0, 0.0, 0.0), (1.0, 2.0, 0.0), (1.0, 2.0, 3.0)), ((0.0, 0.0), (2.0, 0.0), (2.0, 3.0))),
        (((-1.0, 2.0, 0.0), (-1.0, 0.0, 0.0), (-1.0, 0.0, 3.0)), ((-2.0, 0.0), (0.0, 0.0), (0.0, 3.0))),
        (((2.0, 1.0, 0.0), (0.0, 1.0, 0.0), (0.0, 1.0, 3.0)), ((-2.0, 0.0), (0.0, 0.0), (0.0, 3.0))),
        (((0.0, -1.0, 0.0), (2.0, -1.0, 0.0), (2.0, -1.0, 3.0)), ((0.0, 0.0), (2.0, 0.0), (2.0, 3.0))),
        (((0.0, 0.0, 5.0), (2.0, 0.0, 5.0), (2.0, 3.0, 5.0)), ((0.0, 0.0), (2.0, 0.0), (2.0, 3.0))),
        (((0.0, 3.0, 5.0), (2.0, 3.0, 5.0), (2.0, 0.0, 5.0)), ((0.0, -3.0), (2.0, -3.0), (2.0, 0.0))),
    ],
)
def test_project_keeps_each_face_unmirrored(
    points: tuple[tuple[float, float, float], ...],
    expected: tuple[tuple[float, float], ...],
) -> None:
    shape = Shape(points, ((0, 1, 2),), (False,))
    assert pytest.approx(flat(expected)) == flat(BoxProjector(UV_METRES_PER_UNIT).project(shape)[0])


def test_create_box_projector(mocker: pytest_mock.MockerFixture) -> None:
    projector_class = mocker.patch("propgen.services.uv.box_projector.BoxProjector")

    assert projector_class.return_value == create_box_projector()

    projector_class.assert_called_once_with(UV_METRES_PER_UNIT)
