from propgen.services.geometry.vector_math import Vector2
from propgen.services.mesh.shape import Shape


class ExtrusionPrimitive:
    def __init__(self, profile: tuple[Vector2, ...], depth: float) -> None:
        self._profile = profile
        self._depth = depth

    def shape(self) -> Shape:
        count = len(self._profile)
        bottom = tuple((x, y, 0.0) for x, y in self._profile)
        top = tuple((x, y, self._depth) for x, y in self._profile)
        sides = tuple(
            (index, (index + 1) % count, count + (index + 1) % count, count + index) for index in range(count)
        )
        caps = (tuple(reversed(range(count))), tuple(range(count, 2 * count)))
        faces = sides + caps
        return Shape(bottom + top, faces, tuple(False for _ in faces))
