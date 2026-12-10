from pathlib import Path

import pytest

from propgen.services.assembly.prop_assembler import create_prop_assembler
from propgen.services.geometry.vector_math import dot, polygon_normal
from propgen.services.params.prop_parameter_reader import create_prop_parameter_reader
from tests.constants import (
    EXAMPLE_CRATE_BOUNDS,
    EXAMPLE_CRATE_SLOTS,
    EXAMPLE_CRATE_TRIANGLES,
    EXAMPLE_CRATE_VERTICES,
    TWO_METRE_FACE_UV_SPAN,
)
from tests.helpers import prop_data


def test_mesh_of_the_example_crate(example_crate_path: Path) -> None:
    mesh = create_prop_assembler().mesh(create_prop_parameter_reader().read_file(example_crate_path))

    assert EXAMPLE_CRATE_VERTICES == len(mesh.vertices)
    assert EXAMPLE_CRATE_TRIANGLES == mesh.triangle_count
    assert EXAMPLE_CRATE_SLOTS == mesh.slots
    assert [len(face) for face in mesh.faces] == [len(corners) for corners in mesh.face_uvs]
    assert pytest.approx(EXAMPLE_CRATE_BOUNDS) == tuple(
        max(vertex[axis] for vertex in mesh.vertices) - min(vertex[axis] for vertex in mesh.vertices)
        for axis in range(3)
    )


def test_mesh_projects_uvs_after_placement() -> None:
    data = prop_data(parts=[{"primitive": "box", "slot": "a", "size": [2, 1, 1], "rotation_degrees": [0, 0, 90]}])
    mesh = create_prop_assembler().mesh(create_prop_parameter_reader().read(data))
    top = next(
        index
        for index, face in enumerate(mesh.faces)
        if dot(polygon_normal(tuple(mesh.vertices[corner] for corner in face)), (0.0, 0.0, 1.0)) > 0.5
    )
    us = [uv[0] for uv in mesh.face_uvs[top]]
    vs = [uv[1] for uv in mesh.face_uvs[top]]

    assert pytest.approx((1.0, TWO_METRE_FACE_UV_SPAN)) == (max(us) - min(us), max(vs) - min(vs))


def test_collision_of_the_example_crate(example_crate_path: Path) -> None:
    shapes = create_prop_assembler().collision(create_prop_parameter_reader().read_file(example_crate_path))

    assert 1 == len(shapes)
    assert pytest.approx((1.2, 0.8, 0.9)) == tuple(
        max(point[axis] for point in shapes[0].positions) - min(point[axis] for point in shapes[0].positions)
        for axis in range(3)
    )
