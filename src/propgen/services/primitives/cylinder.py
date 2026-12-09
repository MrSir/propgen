from propgen.constants import X_AXIS, Y_AXIS, ZERO_VECTOR
from propgen.services.mesh.shape import Shape
from propgen.services.primitives.ring import Ring


class CylinderPrimitive:
    def __init__(self, radius: float, height: float, segments: int) -> None:
        self._radius = radius
        self._height = height
        self._segments = segments

    def shape(self) -> Shape:
        ring = Ring(self._segments)
        bottom = ring.points(ZERO_VECTOR, self._radius, X_AXIS, Y_AXIS)
        top = ring.points((0.0, 0.0, self._height), self._radius, X_AXIS, Y_AXIS)
        count = self._segments
        sides = ring.side_faces(0, count)
        caps = (ring.cap(2 * count, False), ring.cap(3 * count, True))
        return Shape(bottom + top + bottom + top, sides + caps, tuple(True for _ in sides) + (False, False))
