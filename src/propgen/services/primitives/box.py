from propgen.constants import BOX_CORNER_COUNT, BOX_FACES
from propgen.services.geometry.vector_math import Vector3
from propgen.services.mesh.shape import Shape


class BoxPrimitive:
    def __init__(self, size: Vector3) -> None:
        self._size = size

    def shape(self) -> Shape:
        half = tuple(component * 0.5 for component in self._size)
        corners = tuple(
            (half[0] if index & 1 else -half[0], half[1] if index & 2 else -half[1], half[2] if index & 4 else -half[2])
            for index in range(BOX_CORNER_COUNT)
        )
        return Shape(corners, BOX_FACES, tuple(False for _ in BOX_FACES))
