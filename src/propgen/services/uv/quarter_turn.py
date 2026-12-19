from propgen.services.geometry.vector_math import Vector2


def quarter_turn(face_uvs: tuple[tuple[Vector2, ...], ...]) -> tuple[tuple[Vector2, ...], ...]:
    return tuple(tuple((-v, u) for u, v in face) for face in face_uvs)
