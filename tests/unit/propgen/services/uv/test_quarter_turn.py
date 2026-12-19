import pytest

from propgen.services.uv.quarter_turn import quarter_turn


@pytest.mark.parametrize(
    ("uv", "turned"),
    [
        ((0.0, 0.0), (0.0, 0.0)),
        ((2.0, 0.0), (0.0, 2.0)),
        ((0.0, 3.0), (-3.0, 0.0)),
        ((-2.0, -3.0), (3.0, -2.0)),
    ],
)
def test_quarter_turn_rotates_a_corner_without_mirroring_it(
    uv: tuple[float, float],
    turned: tuple[float, float],
) -> None:
    assert ((turned,),) == quarter_turn(((uv,),))


def test_quarter_turn_keeps_every_face_and_corner_in_order() -> None:
    face_uvs = (((1.0, 0.0), (0.0, 1.0)), ((2.0, 0.0),))

    assert (((0.0, 1.0), (-1.0, 0.0)), ((0.0, 2.0),)) == quarter_turn(face_uvs)
