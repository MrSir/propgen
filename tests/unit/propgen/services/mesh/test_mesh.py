from propgen.services.mesh.mesh import Mesh, MeshAccumulator
from propgen.services.mesh.shape import Shape
from tests.constants import OTHER_SLOT_NAME, SLOT_NAME

TRIANGLE = Shape(((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)), ((0, 1, 2),), (True,))
QUAD = Shape(((0.0, 0.0, 1.0), (1.0, 0.0, 1.0), (1.0, 1.0, 1.0), (0.0, 1.0, 1.0)), ((0, 1, 2, 3),), (False,))
TRIANGLE_UVS = (((0.0, 0.0), (1.0, 0.0), (0.0, 1.0)),)
QUAD_UVS = (((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)),)


def test_triangle_count() -> None:
    mesh = Mesh((), ((0, 1, 2), (0, 1, 2, 3)), (0, 0), ((), ()), (False, False), ("a",))
    assert 3 == mesh.triangle_count


def test_loop_uvs_follow_face_order() -> None:
    mesh = Mesh((), ((0, 1, 2),), (0,), (((0.1, 0.2), (0.3, 0.4), (0.5, 0.6)),), (False,), ("a",))
    assert ((0.1, 0.2), (0.3, 0.4), (0.5, 0.6)) == mesh.loop_uvs


def test_build_offsets_faces_and_shares_slots() -> None:
    accumulator = MeshAccumulator()
    accumulator.add(TRIANGLE, TRIANGLE_UVS, SLOT_NAME)
    accumulator.add(QUAD, QUAD_UVS, OTHER_SLOT_NAME)
    accumulator.add(TRIANGLE, TRIANGLE_UVS, SLOT_NAME)

    mesh = accumulator.build()

    assert TRIANGLE.positions + QUAD.positions + TRIANGLE.positions == mesh.vertices
    assert ((0, 1, 2), (3, 4, 5, 6), (7, 8, 9)) == mesh.faces
    assert (0, 1, 0) == mesh.face_slots
    assert (SLOT_NAME, OTHER_SLOT_NAME) == mesh.slots
    assert TRIANGLE_UVS + QUAD_UVS + TRIANGLE_UVS == mesh.face_uvs
    assert (True, False, True) == mesh.smooth


def test_build_without_shapes_is_empty() -> None:
    assert Mesh((), (), (), (), (), ()) == MeshAccumulator().build()
