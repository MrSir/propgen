from pathlib import Path

from propgen.services.params.prop_parameter_reader import create_prop_parameter_reader
from propgen.services.review.prop_report import create_prop_report
from tests.constants import EXAMPLE_CRATE_NAME, EXAMPLE_CRATE_SLOT_TRIANGLES, EXAMPLE_CRATE_SLOTS


def test_format_the_example_crate(example_crate_path: Path) -> None:
    lines = create_prop_report().format(create_prop_parameter_reader().read_file(example_crate_path)).splitlines()

    assert f"{EXAMPLE_CRATE_NAME}: 78 vertices, 84 triangles" == lines[0]
    assert [
        f"  slot {slot}: {count} triangles"
        for slot, count in zip(EXAMPLE_CRATE_SLOTS, EXAMPLE_CRATE_SLOT_TRIANGLES, strict=True)
    ] == lines[1:3]
    assert ["  LOD0: ratio 1.00, about 84 triangles", "  LOD1: ratio 0.50, about 42 triangles"] == lines[3:5]
    assert ["  bounds 1.320 x 0.800 x 0.900 m", "  collision shapes: 1"] == lines[5:]
