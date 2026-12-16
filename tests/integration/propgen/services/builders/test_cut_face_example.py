from pathlib import Path

from propgen.services.assembly.prop_assembler import create_prop_assembler
from propgen.services.params.prop_parameter_reader import create_prop_parameter_reader
from tests.constants import CUT_FACE_EXAMPLE_FILE_NAME, CUT_FACE_EXAMPLE_NAME, EXAMPLES_FOLDER


def test_the_example_cut_face_builds() -> None:
    parameters = create_prop_parameter_reader().read_file(
        Path(__file__).resolve().parents[5] / EXAMPLES_FOLDER / CUT_FACE_EXAMPLE_FILE_NAME
    )

    mesh = create_prop_assembler().mesh(parameters)

    assert CUT_FACE_EXAMPLE_NAME == parameters.name
    assert ("Rock",) == mesh.slots
    assert mesh.triangle_count == 2 * len(mesh.faces)
    assert mesh.triangle_count > 0
    assert len(parameters.collision) > 0
