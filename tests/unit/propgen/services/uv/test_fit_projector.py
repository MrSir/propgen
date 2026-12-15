import pytest

from propgen.services.mesh.shape import Shape
from propgen.services.primitives.box import BoxPrimitive
from propgen.services.uv.fit_projector import FitProjector


def flat(face_uvs: tuple[tuple[tuple[float, float], ...], ...]) -> list[float]:
    return [coordinate for face in face_uvs for corner in face for coordinate in corner]


FRONT = (0, 1, 2, 3)
SLAB = Shape(
    ((0.0, 0.0, 0.0), (2.0, 0.0, 0.0), (2.0, 0.0, 4.0), (0.0, 0.0, 4.0)),
    (FRONT,),
    (False,),
)
BACK_SLAB = Shape(SLAB.positions, ((3, 2, 1, 0),), (False,))


def test_project_fits_a_front_face_to_the_unit_square() -> None:
    assert [0.0, 0.0, 1.0, 0.0, 1.0, 1.0, 0.0, 1.0] == pytest.approx(flat(FitProjector().project(SLAB)))


def test_project_mirrors_a_back_face_so_the_image_reads_correctly() -> None:
    uvs = FitProjector().project(BACK_SLAB)

    assert [1.0, 1.0, 0.0, 1.0, 0.0, 0.0, 1.0, 0.0] == pytest.approx(flat(uvs))


def test_project_measures_the_bounds_over_the_whole_shape() -> None:
    box = BoxPrimitive((2.0, 1.0, 4.0)).shape()

    uvs = FitProjector().project(box)

    coordinates = flat(uvs)
    assert 0.0 == min(coordinates)
    assert 1.0 == max(coordinates)
    assert len(box.faces) == len(uvs)


def test_project_survives_a_shape_flat_along_x() -> None:
    wall = Shape(((0.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 1.0, 1.0), (0.0, 0.0, 1.0)), (FRONT,), (False,))

    assert all(0.0 <= coordinate <= 1.0 for coordinate in flat(FitProjector().project(wall)))
