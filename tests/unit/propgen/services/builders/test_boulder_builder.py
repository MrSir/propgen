import math

import pytest

from propgen.constants import (
    BOULDER_BEVEL_LIMITS,
    BOULDER_CUT_LIMITS,
    BOULDER_FLATNESS_LIMITS,
    BOULDER_NOISE_LIMITS,
    BOULDER_POINT_LIMITS,
    BOULDER_SLOT,
    BOULDER_SUBDIVISION_LIMITS,
    SIZE_LIMITS,
)
from propgen.services.builders.boulder_builder import BoulderBuilder
from propgen.services.geometry.vector_math import dot, polygon_normal, subtract
from propgen.services.params.prop_parameters import MeshSpec, PropShapes
from tests.constants import (
    BOULDER_CONVEX_TOLERANCE,
    BOULDER_GROUND_TOLERANCE,
    BOULDER_HARD_CASES,
    BOULDER_SEEDS,
    BOULDER_SIZE_TOLERANCE,
    BOULDER_SIZES,
    BOULDER_SLIVER_SEEDS,
    BOULDER_TINY_SEEDS,
)
from tests.helpers import boulder_parameters, closed_edge_counts, folded_faces, mesh_extent


def build(**overrides: object) -> PropShapes:
    return BoulderBuilder(boulder_parameters(**overrides)).build()


def mesh(shapes: PropShapes) -> MeshSpec:
    primitive = shapes.parts[0].primitive
    assert isinstance(primitive, MeshSpec)
    return primitive


def hull(shapes: PropShapes) -> MeshSpec:
    primitive = shapes.collision[0].primitive
    assert isinstance(primitive, MeshSpec)
    return primitive


def test_the_same_seed_builds_the_same_boulder() -> None:
    assert build() == build()


def test_another_seed_builds_another_boulder() -> None:
    assert mesh(build(seed=1)).positions != mesh(build(seed=2)).positions


@pytest.mark.parametrize("size", BOULDER_SIZES)
@pytest.mark.parametrize("seed", BOULDER_SEEDS)
def test_the_boulder_is_closed_and_wound_one_way(seed: int, size: float) -> None:
    shapes = build(seed=seed, size=size)

    assert {1} == closed_edge_counts(mesh(shapes).faces)
    assert {1} == closed_edge_counts(hull(shapes).faces)


@pytest.mark.parametrize("seed", BOULDER_TINY_SEEDS)
def test_the_smallest_size_the_reader_accepts_builds_a_closed_boulder(seed: int) -> None:
    shapes = build(seed=seed, size=SIZE_LIMITS[0])

    assert {1} == closed_edge_counts(mesh(shapes).faces)


@pytest.mark.parametrize("seed", BOULDER_SLIVER_SEEDS)
def test_the_most_cut_and_bevelled_boulder_the_reader_accepts_is_closed(seed: int) -> None:
    shapes = build(
        seed=seed,
        points=BOULDER_POINT_LIMITS[1],
        cuts=BOULDER_CUT_LIMITS[1],
        bevel=BOULDER_BEVEL_LIMITS[1],
        noise=BOULDER_NOISE_LIMITS[1],
        flatness=BOULDER_FLATNESS_LIMITS[1],
        subdivisions=BOULDER_SUBDIVISION_LIMITS[0],
    )

    assert {1} == closed_edge_counts(mesh(shapes).faces)
    assert {1} == closed_edge_counts(hull(shapes).faces)


@pytest.mark.parametrize("seed", BOULDER_SEEDS)
def test_the_size_scales_the_boulder_without_changing_its_shape(seed: int) -> None:
    small = mesh(build(seed=seed, size=BOULDER_SIZES[0]))
    large = mesh(build(seed=seed, size=BOULDER_SIZES[-1]))
    factor = BOULDER_SIZES[-1] / BOULDER_SIZES[0]

    assert small.faces == large.faces
    for near, far in zip(small.positions, large.positions, strict=True):
        assert pytest.approx(tuple(value * factor for value in near), abs=BOULDER_SIZE_TOLERANCE) == far


@pytest.mark.parametrize("size", BOULDER_SIZES)
@pytest.mark.parametrize("seed", BOULDER_SEEDS)
def test_the_longest_side_is_the_size_and_the_base_is_on_the_ground(seed: int, size: float) -> None:
    positions = mesh(build(seed=seed, size=size)).positions

    assert pytest.approx(size, abs=BOULDER_SIZE_TOLERANCE) == max(mesh_extent(positions))
    assert pytest.approx(0.0, abs=BOULDER_GROUND_TOLERANCE) == min(point[2] for point in positions)
    for axis in (0, 1):
        values = [point[axis] for point in positions]
        assert pytest.approx(0.0, abs=BOULDER_GROUND_TOLERANCE) == min(values) + max(values)


@pytest.mark.parametrize("seed", BOULDER_SEEDS)
def test_the_collision_hull_is_convex_and_faces_outwards(seed: int) -> None:
    spec = hull(build(seed=seed))

    outside: list[float] = []
    for face in spec.faces:
        corners = tuple(spec.positions[index] for index in face)
        normal = polygon_normal(corners)
        outside.extend(dot(normal, subtract(point, corners[0])) for point in spec.positions)

    assert max(outside) <= BOULDER_CONVEX_TOLERANCE
    assert min(outside) < -BOULDER_CONVEX_TOLERANCE


def test_the_boulder_has_one_part_on_the_rock_slot_and_one_hull() -> None:
    shapes = build()

    assert (BOULDER_SLOT,) == tuple(part.slot for part in shapes.parts)
    assert 1 == len(shapes.collision)


def test_each_subdivision_makes_four_triangles_of_one() -> None:
    plain = mesh(build(subdivisions=0))

    assert 4 * len(plain.faces) == len(mesh(build(subdivisions=1)).faces)
    assert {3} == {len(face) for face in plain.faces}


def test_cuts_change_the_shape() -> None:
    assert hull(build(cuts=0)) != hull(build(cuts=6))


def test_bevel_adds_faces_to_the_mesh_and_leaves_the_hull_sharp() -> None:
    sharp = build(bevel=0.0)
    bevelled = build(bevel=0.05)

    assert len(mesh(bevelled).faces) > len(mesh(sharp).faces)
    assert len(hull(bevelled).faces) == len(hull(sharp).faces)


def test_noise_moves_the_surface_but_not_the_hull_shape() -> None:
    smooth = mesh(build(noise=0.0))
    rough = mesh(build(noise=0.08))

    assert smooth.faces == rough.faces
    assert smooth.positions != rough.positions


def test_flatness_lowers_the_boulder() -> None:
    round_one = mesh_extent(mesh(build(flatness=0.0, cuts=0)).positions)
    flat_one = mesh_extent(mesh(build(flatness=0.7, cuts=0)).positions)

    assert flat_one[2] / max(flat_one) < round_one[2] / max(round_one)


@pytest.mark.parametrize("case", BOULDER_HARD_CASES, ids=lambda case: str(case["seed"]))
def test_a_hard_boulder_is_closed_without_slivers(case: dict[str, float]) -> None:
    shapes = build(**case)

    for spec in (mesh(shapes), hull(shapes)):
        assert {1} == closed_edge_counts(spec.faces)
        for face in spec.faces:
            assert pytest.approx(1.0) == math.hypot(*polygon_normal(tuple(spec.positions[index] for index in face)))


@pytest.mark.parametrize("case", BOULDER_HARD_CASES, ids=lambda case: str(case["seed"]))
def test_the_noise_folds_no_triangle(case: dict[str, float]) -> None:
    assert 0 == folded_faces(mesh(build(**{**case, "noise": 0.0})), mesh(build(**case)))
