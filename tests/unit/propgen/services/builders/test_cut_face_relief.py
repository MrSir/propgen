import pytest

from propgen.constants import CUT_FACE_MAX_RECESS
from propgen.services.builders.cut_face_relief import CutFaceRelief
from tests.helpers import cut_face_parameters

BED_COUNT = 3
SAMPLE_ALONGS = (-5.0, -2.2, 0.0, 1.7, 5.0)
SAMPLE_HEIGHTS = (0.0, 1.5, 4.5, 9.0)
DRILL_VERTICES_PER_LINE = 5


def samples(relief: CutFaceRelief) -> list[float]:
    return [relief.at(along, z, 1, 0.5) for along in SAMPLE_ALONGS for z in SAMPLE_HEIGHTS]


def test_at_stays_within_zero_and_depth() -> None:
    parameters = cut_face_parameters(fracture=2.0)

    values = samples(CutFaceRelief(parameters, BED_COUNT))

    assert all(0.0 <= value <= parameters.depth for value in values)
    assert max(values) > min(values)


def test_at_is_the_same_for_the_same_seed() -> None:
    assert samples(CutFaceRelief(cut_face_parameters(), BED_COUNT)) == samples(
        CutFaceRelief(cut_face_parameters(), BED_COUNT)
    )


def test_at_differs_for_another_seed() -> None:
    assert samples(CutFaceRelief(cut_face_parameters(seed=5), BED_COUNT)) != samples(
        CutFaceRelief(cut_face_parameters(seed=6), BED_COUNT)
    )


def test_at_without_fracture_or_lean_is_the_base_relief_away_from_drill_lines() -> None:
    parameters = cut_face_parameters(fracture=0.0, lean=0.0, drill_spacing=1000.0)

    relief = CutFaceRelief(parameters, BED_COUNT)

    assert [parameters.depth * 0.5] * len(SAMPLE_ALONGS) == pytest.approx([
        relief.at(along, 3.0, 0, 0.0) for along in SAMPLE_ALONGS
    ])


@pytest.mark.parametrize(("lean", "step_back"), [(0.05, 0.15), (0.1, 0.2), (-0.1, 0.0)])
def test_at_leans_back_with_height_in_the_bed(lean: float, step_back: float) -> None:
    relief = CutFaceRelief(cut_face_parameters(fracture=0.0, lean=lean, drill_spacing=1000.0), BED_COUNT)

    assert step_back == pytest.approx(relief.at(0.0, 0.0, 0, 0.0) - relief.at(0.0, 3.0, 0, 1.0))


def test_at_caps_the_recess_over_the_whole_height() -> None:
    relief = CutFaceRelief(cut_face_parameters(fracture=0.0, lean=0.5, drill_spacing=1000.0), BED_COUNT)

    assert CUT_FACE_MAX_RECESS == pytest.approx(relief.at(0.0, 0.0, 0, 0.0) - relief.at(0.0, 9.0, 2, 1.0))


def test_at_only_steps_back_from_one_bed_to_the_next() -> None:
    relief = CutFaceRelief(cut_face_parameters(fracture=1.0, lean=0.0, drill_spacing=1000.0), BED_COUNT)

    reliefs = [relief.at(0.0, 3.0, bed, 0.0) for bed in range(BED_COUNT)]

    assert reliefs == sorted(reliefs, reverse=True)
    assert reliefs[0] > reliefs[-1]


def test_drill_vertices_come_in_fives_inside_the_width() -> None:
    parameters = cut_face_parameters(seed=3)

    vertices = CutFaceRelief(parameters, BED_COUNT).drill_vertices

    assert vertices
    assert len(vertices) % DRILL_VERTICES_PER_LINE == 0
    assert all(abs(vertex) < parameters.width / 2.0 + parameters.drill_spacing for vertex in vertices)


def test_a_drill_line_cuts_a_groove() -> None:
    relief = CutFaceRelief(cut_face_parameters(fracture=0.0, lean=0.0), BED_COUNT)
    centre = relief.drill_vertices[2]
    base = cut_face_parameters().depth * 0.5

    assert relief.at(centre, 3.0, 0, 0.0) < base
    assert relief.at(relief.drill_vertices[0] - 0.01, 3.0, 0, 0.0) == pytest.approx(base)
