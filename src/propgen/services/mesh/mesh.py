from dataclasses import dataclass

from propgen.services.geometry.vector_math import Vector2, Vector3
from propgen.services.mesh.shape import Face, Shape


@dataclass(frozen=True)
class Mesh:
    vertices: tuple[Vector3, ...]
    faces: tuple[Face, ...]
    face_slots: tuple[int, ...]
    face_uvs: tuple[tuple[Vector2, ...], ...]
    smooth: tuple[bool, ...]
    slots: tuple[str, ...]

    @property
    def triangle_count(self) -> int:
        return sum(len(face) - 2 for face in self.faces)

    @property
    def loop_uvs(self) -> tuple[Vector2, ...]:
        return tuple(uv for corners in self.face_uvs for uv in corners)


class MeshAccumulator:
    def __init__(self) -> None:
        self._vertices: list[Vector3] = []
        self._faces: list[Face] = []
        self._face_slots: list[int] = []
        self._face_uvs: list[tuple[Vector2, ...]] = []
        self._smooth: list[bool] = []
        self._slots: list[str] = []

    def add(self, shape: Shape, face_uvs: tuple[tuple[Vector2, ...], ...], slot: str) -> None:
        offset = len(self._vertices)
        slot_index = self._slot_index(slot)
        self._vertices.extend(shape.positions)
        self._faces.extend(tuple(index + offset for index in face) for face in shape.faces)
        self._face_slots.extend(slot_index for _ in shape.faces)
        self._face_uvs.extend(face_uvs)
        self._smooth.extend(shape.smooth)

    def build(self) -> Mesh:
        return Mesh(
            tuple(self._vertices),
            tuple(self._faces),
            tuple(self._face_slots),
            tuple(self._face_uvs),
            tuple(self._smooth),
            tuple(self._slots),
        )

    def _slot_index(self, slot: str) -> int:
        if slot not in self._slots:
            self._slots.append(slot)
        return self._slots.index(slot)
