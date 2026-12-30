import pytest
import pytest_mock

from propgen.services.params.prop_parameters import (
    BoxSpec,
    CylinderSpec,
    ExtrusionSpec,
    MeshSpec,
    PrimitiveSpec,
    TubeSpec,
)
from propgen.services.primitives.primitive_factory import PrimitiveFactory
from tests.constants import (
    BOX_SIZE,
    CYLINDER_HEIGHT,
    CYLINDER_RADIUS,
    CYLINDER_SEGMENTS,
    EXTRUSION_DEPTH,
    EXTRUSION_PROFILE,
    QUAD_MESH_FACES,
    QUAD_MESH_POSITIONS,
    TUBE_PATH,
    TUBE_RADIUS,
    TUBE_SEGMENTS,
)

FACTORY = "propgen.services.primitives.primitive_factory"


@pytest.mark.parametrize(
    ("spec", "primitive_class", "arguments"),
    [
        (BoxSpec(BOX_SIZE), "BoxPrimitive", (BOX_SIZE,)),
        (
            CylinderSpec(CYLINDER_RADIUS, CYLINDER_HEIGHT, CYLINDER_SEGMENTS),
            "CylinderPrimitive",
            (CYLINDER_RADIUS, CYLINDER_HEIGHT, CYLINDER_SEGMENTS),
        ),
        (
            TubeSpec(TUBE_PATH, TUBE_RADIUS, TUBE_SEGMENTS, False),
            "TubePrimitive",
            (TUBE_PATH, TUBE_RADIUS, TUBE_SEGMENTS, False),
        ),
        (ExtrusionSpec(EXTRUSION_PROFILE, EXTRUSION_DEPTH), "ExtrusionPrimitive", (EXTRUSION_PROFILE, EXTRUSION_DEPTH)),
    ],
)
def test_shape(
    spec: PrimitiveSpec,
    primitive_class: str,
    arguments: tuple[object, ...],
    mocker: pytest_mock.MockerFixture,
) -> None:
    primitive = mocker.patch(f"{FACTORY}.{primitive_class}")

    assert primitive.return_value.shape.return_value == PrimitiveFactory().shape(spec)

    primitive.assert_called_once_with(*arguments)


def test_shape_of_a_mesh_spec_keeps_its_positions_and_faces_flat() -> None:
    shape = PrimitiveFactory().shape(MeshSpec(QUAD_MESH_POSITIONS, QUAD_MESH_FACES))

    assert QUAD_MESH_POSITIONS == shape.positions
    assert QUAD_MESH_FACES == shape.faces
    assert (False,) == shape.smooth


def test_shape_keeps_the_smooth_flags_of_a_mesh_spec() -> None:
    assert (True,) == PrimitiveFactory().shape(MeshSpec(QUAD_MESH_POSITIONS, QUAD_MESH_FACES, (True,))).smooth


def test_shape_rejects_an_unknown_spec() -> None:
    with pytest.raises(TypeError, match="unknown primitive"):
        PrimitiveFactory().shape("sphere")  # type: ignore[arg-type]
