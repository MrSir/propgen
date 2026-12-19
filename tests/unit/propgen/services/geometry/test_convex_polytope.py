import pytest

from propgen.services.geometry.convex_polytope import ConvexHullBuilder, ConvexPolytope, PlaneClipper, centroid
from tests.constants import CUBE_HULL_POINTS, OCTAHEDRON_CORNERS, OCTAHEDRON_FACES, OCTAHEDRON_HULL_POINTS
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
