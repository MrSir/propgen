import os
import subprocess
import sys

import pytest
import pytest_mock

from propgen.services.geometry.convex_polytope import (
    ConvexHullBuilder,
    ConvexPolytope,
    DegenerateHullError,
    PlaneClipper,
    centroid,
)
from propgen.services.geometry.vector_math import DegenerateVectorError, NonFiniteValueError, Vector3
from tests.constants import (
    CLIP_NORMAL_LENGTHS,
    CUBE_CORNERS,
    CUBE_FACETS,
    CUBE_HULL_POINTS,
    CUBE_SPARE_POINTS,
    FLAT_HULL_POINTS,
    HULL_COUNT_SCRIPT,
    HULL_SCALES,
    HULL_TIMEOUT_SECONDS,
    NEAR_DUPLICATE_POINT,
    NEARLY_COPLANAR_HULL_POINTS,
    NON_FINITE_VALUES,
    OCTAHEDRON_CORNERS,
    OCTAHEDRON_FACES,
    OCTAHEDRON_HULL_POINTS,
)
from tests.helpers import closed_edge_counts, mesh_extent


def octahedron() -> ConvexPolytope:
    return ConvexHullBuilder().build(OCTAHEDRON_HULL_POINTS)


def test_the_hull_drops_the_points_inside_it() -> None:
    result = octahedron()

    assert OCTAHEDRON_CORNERS == len(result.vertices)
    assert OCTAHEDRON_FACES == len(result.faces)
    assert {1} == closed_edge_counts(result.faces)


def test_the_hull_faces_point_outwards() -> None:
    result = octahedron()

    for face in result.faces:
        normal = result.normal(face)
        assert sum(normal[axis] * result.vertices[face[0]][axis] for axis in range(3)) > 0.0


def test_the_hull_of_points_sharing_a_facet_is_closed() -> None:
    result = ConvexHullBuilder().build(CUBE_HULL_POINTS)

    assert {1} == closed_edge_counts(result.faces)


@pytest.mark.parametrize("spare", CUBE_SPARE_POINTS)
def test_the_hull_keeps_only_the_corners_of_a_facet(spare: tuple[Vector3, ...]) -> None:
    result = ConvexHullBuilder().build(CUBE_HULL_POINTS + spare)

    assert CUBE_CORNERS == len(result.vertices)
    assert [4] * CUBE_FACETS == [len(face) for face in result.faces]
    assert {1} == closed_edge_counts(result.faces)
    assert pytest.approx((1.0, 1.0, 1.0)) == mesh_extent(result.vertices)


def test_the_hull_finishes_when_a_near_duplicate_comes_first() -> None:
    finished = subprocess.run(
        [sys.executable, "-c", HULL_COUNT_SCRIPT.format(points=(NEAR_DUPLICATE_POINT, *CUBE_HULL_POINTS))],
        env={**os.environ, "PYTHONPATH": os.pathsep.join(sys.path)},
        capture_output=True,
        text=True,
        check=True,
        timeout=HULL_TIMEOUT_SECONDS,
    )

    assert [str(CUBE_CORNERS), str(CUBE_FACETS)] == finished.stdout.split()


def test_the_hull_of_nearly_coplanar_points_is_closed() -> None:
    result = ConvexHullBuilder().build(NEARLY_COPLANAR_HULL_POINTS)

    assert {1} == closed_edge_counts(result.faces)


@pytest.mark.parametrize("points", FLAT_HULL_POINTS, ids=["empty", "collinear", "coplanar"])
def test_the_hull_rejects_points_without_volume(points: tuple[Vector3, ...]) -> None:
    with pytest.raises(DegenerateHullError, match="volume"):
        ConvexHullBuilder().build(points)


@pytest.mark.parametrize("value", NON_FINITE_VALUES)
def test_the_hull_rejects_a_point_that_is_not_finite(value: float) -> None:
    with pytest.raises(NonFiniteValueError, match="finite"):
        ConvexHullBuilder().build(CUBE_HULL_POINTS + ((value, 0.5, 0.5),))


@pytest.mark.parametrize("value", NON_FINITE_VALUES)
def test_clipping_rejects_a_plane_offset_that_is_not_finite(value: float) -> None:
    with pytest.raises(NonFiniteValueError, match="finite"):
        PlaneClipper().clip(octahedron(), (0.0, 0.0, 1.0), value)


@pytest.mark.parametrize("value", NON_FINITE_VALUES)
def test_clipping_rejects_a_plane_normal_that_is_not_finite(value: float) -> None:
    with pytest.raises(NonFiniteValueError, match="finite"):
        PlaneClipper().clip(octahedron(), (0.0, value, 1.0), 0.5)


def test_clipping_rejects_a_plane_without_a_normal() -> None:
    with pytest.raises(DegenerateVectorError):
        PlaneClipper().clip(octahedron(), (0.0, 0.0, 0.0), -1.0)


def test_support_is_the_furthest_reach_in_a_direction() -> None:
    assert pytest.approx(1.0) == octahedron().support((0.0, 0.0, 1.0))


def test_centroid_is_the_mean_point() -> None:
    assert pytest.approx((0.5, 0.0, 1.0)) == centroid(((0.0, 0.0, 0.0), (1.0, 0.0, 2.0)))


def test_every_edge_of_a_hull_joins_two_faces() -> None:
    assert {2} == {len(faces) for faces in octahedron().edge_faces().values()}


def test_clipping_keeps_the_side_behind_the_plane_and_caps_it() -> None:
    result = PlaneClipper().clip(octahedron(), (0.0, 0.0, 1.0), 0.5)

    assert pytest.approx((2.0, 2.0, 1.5)) == mesh_extent(result.vertices)
    assert {1} == closed_edge_counts(result.faces)


def test_clipping_through_corners_stays_closed() -> None:
    result = PlaneClipper().clip(octahedron(), (0.0, 0.0, 1.0), 0.0)

    assert OCTAHEDRON_CORNERS - 1 == len(result.vertices)
    assert {1} == closed_edge_counts(result.faces)


def test_clipping_beside_the_solid_changes_nothing() -> None:
    solid = octahedron()

    assert solid is PlaneClipper().clip(solid, (0.0, 0.0, 1.0), 2.0)


@pytest.mark.parametrize("factor", HULL_SCALES)
def test_the_hull_does_not_depend_on_the_size_of_the_points(factor: float) -> None:
    points = tuple((point[0] * factor, point[1] * factor, point[2] * factor) for point in CUBE_HULL_POINTS)

    result = ConvexHullBuilder().build(points)

    assert CUBE_FACETS == len(result.faces)
    assert {1} == closed_edge_counts(result.faces)
    assert pytest.approx((factor, factor, factor)) == mesh_extent(result.vertices)


@pytest.mark.parametrize("size", CLIP_NORMAL_LENGTHS)
def test_clipping_does_not_depend_on_the_length_of_the_normal(size: float) -> None:
    result = PlaneClipper().clip(octahedron(), (0.0, 0.0, size), 0.5 * size)

    assert pytest.approx((2.0, 2.0, 1.5)) == mesh_extent(result.vertices)


@pytest.mark.parametrize("offset", [1.0, 1.0 - 1e-7, 1.0 + 1e-7])
def test_clear_clipping_moves_a_plane_off_a_corner(offset: float, mocker: pytest_mock.MockerFixture) -> None:
    clipper = PlaneClipper()
    clip = mocker.patch.object(clipper, "clip")
    solid = mocker.MagicMock()
    solid.vertices = ((0.0, 0.0, 1.0), (0.0, 0.0, -1.0))

    result = clipper.clip_clear(solid, (0.0, 0.0, 1.0), offset, 1e-5)

    assert clip.return_value == result
    clip.assert_called_once_with(solid, (0.0, 0.0, 1.0), pytest.approx(1.0 - 1e-5, abs=1e-12))


def test_clear_clipping_keeps_a_plane_clear_of_every_corner(mocker: pytest_mock.MockerFixture) -> None:
    clipper = PlaneClipper()
    clip = mocker.patch.object(clipper, "clip")
    solid = mocker.MagicMock()
    solid.vertices = ((0.0, 0.0, 1.0), (0.0, 0.0, -1.0))

    clipper.clip_clear(solid, (0.0, 0.0, 1.0), 0.5, 1e-5)

    clip.assert_called_once_with(solid, (0.0, 0.0, 1.0), 0.5)
