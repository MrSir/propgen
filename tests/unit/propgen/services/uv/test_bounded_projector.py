import pytest
import pytest_mock

from propgen.services.mesh.shape import Shape
from propgen.services.uv.bounded_projector import BoundedProjector
from propgen.services.uv.box_projector import BoxProjector

QUAD = Shape(((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (1.0, 1.0, 0.0), (0.0, 1.0, 0.0)), ((0, 1, 2, 3),), (False,))


@pytest.mark.parametrize(
    ("uvs", "expected"),
    [
        (((0.0, 0.0), (0.5, 0.0), (0.5, 0.25)), ((0.0, 0.0), (0.5, 0.0), (0.5, 0.25))),
        (((-3.0, 2.0), (-2.5, 2.0), (-2.5, 2.25)), ((0.0, 0.0), (0.5, 0.0), (0.5, 0.25))),
        (((0.0, 0.0), (1.0, 0.0), (1.0, 1.0)), ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0))),
        (((0.0, 0.0), (4.0, 0.0), (4.0, 2.0)), ((0.0, 0.0), (1.0, 0.0), (1.0, 0.5))),
        (((0.0, -5.0), (1.0, -5.0), (1.0, 0.0)), ((0.0, 0.0), (0.2, 0.0), (0.2, 1.0))),
    ],
    ids=["small_keeps_its_scale", "moved_to_the_origin", "exactly_one", "wide_scaled_down", "tall_scaled_down"],
)
def test_project_moves_each_face_to_the_origin_and_only_shrinks_long_ones(
    uvs: tuple[tuple[float, float], ...],
    expected: tuple[tuple[float, float], ...],
    mocker: pytest_mock.MockerFixture,
) -> None:
    projector = mocker.MagicMock(spec=BoxProjector)
    projector.project.return_value = (uvs,)

    (bounded,) = BoundedProjector(projector).project(QUAD)

    projector.project.assert_called_once_with(QUAD)
    assert [pytest.approx(uv) for uv in expected] == list(bounded)
