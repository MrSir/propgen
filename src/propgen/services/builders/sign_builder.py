from propgen.constants import (
    SIGN_BEND_SEGMENTS,
    SIGN_BOARD_RECTANGLE,
    SIGN_BOARD_TRIANGLE,
    SIGN_FACE_SLOT,
    SIGN_POST_DOUBLE,
    SIGN_POST_SEGMENTS,
    SIGN_POST_SLOT,
    UPRIGHT_ROTATION_DEGREES,
)
from propgen.services.builders.sign_parameters import SignParameters
from propgen.services.geometry.placement import Placement
from propgen.services.geometry.vector_math import Vector2, Vector3
from propgen.services.params.prop_parameters import (
    BoxSpec,
    CollisionParameters,
    CylinderSpec,
    ExtrusionSpec,
    PartParameters,
    PropShapes,
)


class SignBuilder:
    def __init__(self, parameters: SignParameters) -> None:
        self._parameters = parameters

    def build(self) -> PropShapes:
        if self._parameters.piece == SIGN_BOARD_RECTANGLE:
            return self._rectangle()
        if self._parameters.piece == SIGN_BOARD_TRIANGLE:
            return self._triangle()
        return self._posts()

    def _rectangle(self) -> PropShapes:
        sign = self._parameters
        part = PartParameters(
            primitive=ExtrusionSpec(profile=self._bent_profile(), depth=sign.board_height),
            placement=Placement(),
            slot=SIGN_FACE_SLOT,
            fit_uv=True,
        )
        return PropShapes(parts=(part,), collision=(self._board_collision(),))

    def _triangle(self) -> PropShapes:
        sign = self._parameters
        half = sign.board_width / 2.0
        part = PartParameters(
            primitive=ExtrusionSpec(
                profile=((-half, 0.0), (half, 0.0), (0.0, sign.board_height)), depth=sign.board_thickness
            ),
            placement=Placement(rotation_degrees=UPRIGHT_ROTATION_DEGREES),
            slot=SIGN_FACE_SLOT,
            fit_uv=True,
        )
        return PropShapes(parts=(part,), collision=(self._board_collision(),))

    def _bent_profile(self) -> tuple[Vector2, ...]:
        sign = self._parameters
        xs = tuple(sign.board_width * (index / SIGN_BEND_SEGMENTS - 0.5) for index in range(SIGN_BEND_SEGMENTS + 1))
        front = tuple((x, -sign.board_bend * (1.0 - (2.0 * x / sign.board_width) ** 2)) for x in xs)
        back = tuple((x, y + sign.board_thickness) for x, y in reversed(front))
        return front + back

    def _board_collision(self) -> CollisionParameters:
        sign = self._parameters
        depth = sign.board_thickness + sign.board_bend
        return CollisionParameters(
            primitive=BoxSpec(size=(sign.board_width, depth, sign.board_height)),
            placement=Placement(origin=(0.0, (sign.board_thickness - sign.board_bend) / 2.0, sign.board_height / 2.0)),
        )

    def _posts(self) -> PropShapes:
        centres = self._post_centres()
        return PropShapes(
            parts=tuple(
                PartParameters(primitive=self._post_cylinder(), placement=Placement(origin=centre), slot=SIGN_POST_SLOT)
                for centre in centres
            ),
            collision=tuple(
                CollisionParameters(primitive=self._post_cylinder(), placement=Placement(origin=centre))
                for centre in centres
            ),
        )

    def _post_centres(self) -> tuple[Vector3, ...]:
        if self._parameters.piece != SIGN_POST_DOUBLE:
            return ((0.0, 0.0, 0.0),)
        half = self._parameters.post_spacing / 2.0
        return ((-half, 0.0, 0.0), (half, 0.0, 0.0))

    def _post_cylinder(self) -> CylinderSpec:
        sign = self._parameters
        return CylinderSpec(radius=sign.post_radius, height=sign.post_height, segments=SIGN_POST_SEGMENTS)
