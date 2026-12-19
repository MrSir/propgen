from typing import Any

import pytest

from propgen.constants import UV_METRES_PER_UNIT
from propgen.services.assembly.prop_assembler import create_prop_assembler
from propgen.services.builders.fence_builder import FenceBuilder
from propgen.services.params.prop_parameters import CylinderSpec, PropParameters, PropShapes, TubeSpec
from tests.constants import PROP_NAME
from tests.helpers import box_extent, fence_parameters


def build(**overrides: Any) -> PropShapes:
    return FenceBuilder(fence_parameters(**overrides)).build()


def rail(shapes: PropShapes, index: int) -> TubeSpec:
    primitive = shapes.parts[index].primitive
    assert isinstance(primitive, TubeSpec)
    return primitive


def test_build_makes_a_post_reaching_below_ground() -> None:
    shapes = build(piece="post")

    (part,) = shapes.parts
    assert isinstance(part.primitive, CylinderSpec)
    assert "Post" == part.slot
    assert (0.06, 8) == (part.primitive.radius, part.primitive.segments)
    assert pytest.approx(1.3) == part.primitive.height
    assert (0.0, 0.0, -0.1) == part.placement.origin


def test_build_gives_a_post_its_own_shape_as_collision() -> None:
    shapes = build(piece="post")

    (collision,) = shapes.collision
    assert shapes.parts[0].primitive == collision.primitive
    assert shapes.parts[0].placement == collision.placement


def test_build_makes_one_capped_rail_per_height() -> None:
    shapes = build(rail_heights=[0.3, 0.6, 0.9])

    assert ["Rail"] * 3 == [part.slot for part in shapes.parts]
    assert [(0.04, 8, True)] * 3 == [
        (rail(shapes, index).radius, rail(shapes, index).segments, rail(shapes, index).capped) for index in range(3)
    ]


@pytest.mark.parametrize(("index", "height"), [(0, 0.5), (1, 1.0)])
def test_build_rails_overlap_into_both_posts(index: int, height: float) -> None:
    path = rail(build(), index).path

    assert pytest.approx((-0.06, 0.0, height)) == path[0]
    assert pytest.approx((2.06, 0.0, height)) == path[-1]


@pytest.mark.parametrize(("index", "height"), [(0, 0.5), (1, 1.0)])
def test_build_rails_sag_and_lean_at_the_middle(index: int, height: float) -> None:
    path = rail(build(sag=0.05, lean=-0.03), index).path

    assert pytest.approx((1.0, -0.03, height - 0.05)) == path[len(path) // 2]


@pytest.mark.parametrize("lean", [0.03, -0.03])
def test_build_span_collision_covers_the_bent_rails(lean: float) -> None:
    shapes = build(sag=0.05, lean=lean)

    (collision,) = shapes.collision
    assert pytest.approx((0.0, 2.0)) == box_extent(collision, 0)
    assert pytest.approx((min(lean, 0.0) - 0.04, max(lean, 0.0) + 0.04)) == box_extent(collision, 1)
    assert pytest.approx((0.41, 1.04)) == box_extent(collision, 2)


@pytest.mark.parametrize(("piece", "length_axis"), [("post", 2), ("span", 0)])
def test_the_timber_texture_runs_along_the_length_of_the_piece(piece: str, length_axis: int) -> None:
    shapes = build(piece=piece, sag=0.0, lean=0.0)
    mesh = create_prop_assembler().mesh(PropParameters(PROP_NAME, (1.0,), shapes.parts, shapes.collision))
    sides = [index for index, smooth in enumerate(mesh.smooth) if smooth]

    lengths = [
        [mesh.vertices[vertex][length_axis] / UV_METRES_PER_UNIT for vertex in mesh.faces[index]] for index in sides
    ]
    texture_v = [[uv[1] for uv in mesh.face_uvs[index]] for index in sides]

    assert sides
    assert [max(values) - min(values) for values in lengths] == pytest.approx([
        max(values) - min(values) for values in texture_v
    ])
