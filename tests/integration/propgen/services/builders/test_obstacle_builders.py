import math
import random
from itertools import product

import pytest

from propgen.services.builders.kicker_builder import KickerBuilder
from propgen.services.builders.kicker_parameter_reader import KickerParameterReader
from propgen.services.builders.quarry_block_builder import QuarryBlockBuilder
from propgen.services.builders.quarry_block_parameter_reader import QuarryBlockParameterReader
from propgen.services.geometry.vector_math import Vector3, dot, normalize, polygon_normal, subtract
from propgen.services.params.field_reader import FieldReader
from propgen.services.params.prop_parameters import MeshSpec, PropShapes
from tests.constants import (
    KICKER_HEIGHTS,
    KICKER_LENGTH,
    KICKER_LENGTH_TOLERANCE,
    KICKER_LIP_ANGLES,
    KICKER_LIP_TOLERANCE_DEGREES,
    KICKER_SEEDS,
    KICKER_WEDGE_DEGREES,
    KICKER_WIDTHS,
    OBSTACLE_TOLERANCE,
    QUARRY_BLOCK_MIN_FACE_ANGLE,
    QUARRY_BLOCK_SEEDS,
    QUARRY_BLOCK_SIZE_VALUES,
)
from tests.helpers import centre, closed_edge_counts, kicker_fields, point_bounds, quarry_block_fields


def kicker(**overrides: float) -> PropShapes:
    return KickerBuilder(KickerParameterReader().read(FieldReader(kicker_fields(**overrides), "builder"))).build()


def block(**overrides: float) -> PropShapes:
    reader = QuarryBlockParameterReader()
    return QuarryBlockBuilder(reader.read(FieldReader(quarry_block_fields(**overrides), "builder"))).build()


def planes(mesh: MeshSpec) -> list[tuple[Vector3, float]]:
    found = []
    for face in mesh.faces:
        points = [mesh.positions[index] for index in face]
        normal = normalize(polygon_normal(tuple(subtract(point, points[0]) for point in points)))
        found.append((normal, dot(normal, points[0])))
    return found


def solid_problems(mesh: MeshSpec, convex: bool) -> list[str]:
    problems = []
    if closed_edge_counts(mesh.faces) != {1}:
        problems.append("not closed")
    if not all(math.isfinite(value) for point in mesh.positions for value in point):
        problems.append("not finite")
    if len(set(mesh.positions)) != len(mesh.positions):
        problems.append("duplicate vertices")
    size = max(max(abs(value) for value in point) for point in mesh.positions)
    tolerance = OBSTACLE_TOLERANCE * max(size, 1.0)
    middle = centre(mesh.positions)
    for face, (normal, offset) in zip(mesh.faces, planes(mesh), strict=True):
        if any(abs(dot(normal, mesh.positions[index]) - offset) > tolerance for index in face):
            problems.append("bent face")
        if convex and dot(normal, middle) >= offset:
            problems.append("inward face")
        if convex and any(dot(normal, point) - offset > tolerance for point in mesh.positions):
            problems.append("not convex")
    return sorted(set(problems))


def volume(mesh: MeshSpec) -> float:
    total = 0.0
    for face in mesh.faces:
        first = mesh.positions[face[0]]
        for second, third in zip(face[1:], face[2:], strict=False):
            b, c = mesh.positions[second], mesh.positions[third]
            total += (
                first[0] * (b[1] * c[2] - b[2] * c[1])
                + first[1] * (b[2] * c[0] - b[0] * c[2])
                + first[2] * (b[0] * c[1] - b[1] * c[0])
            )
    return total / 6.0


def spans(mesh: MeshSpec) -> list[tuple[float, float]]:
    return list(zip(*point_bounds(mesh.positions), strict=True))


def mesh_of(shapes: PropShapes) -> MeshSpec:
    primitive = shapes.parts[0].primitive
    assert isinstance(primitive, MeshSpec)
    return primitive


def hulls_of(shapes: PropShapes) -> list[MeshSpec]:
    return [shape.primitive for shape in shapes.collision if isinstance(shape.primitive, MeshSpec)]


def kicker_problems(shapes: PropShapes, height: float, lip_angle: float, width: float) -> list[str]:
    lip = math.radians(lip_angle)
    radius = height / (1.0 - math.cos(lip))
    half = radius * math.sin(lip) / 2.0
    top, wedges = mesh_of(shapes), hulls_of(shapes)
    tolerance = OBSTACLE_TOLERANCE * max(radius, 1.0)
    problems = [f"part {problem}" for problem in solid_problems(top, False)]
    for wedge in wedges:
        problems += [f"wedge {problem}" for problem in solid_problems(wedge, True)]
    if len(wedges) != len(shapes.collision) or len(wedges) < lip_angle / KICKER_WEDGE_DEGREES - OBSTACLE_TOLERANCE:
        problems.append("wedge count")
    for axis, expected in enumerate(((-half, half), (-width / 2.0, width / 2.0), (0.0, height))):
        if max(abs(a - b) for a, b in zip(spans(top)[axis], expected, strict=True)) > tolerance:
            problems.append(f"bounds on axis {axis}")
    for x, _, z in top.positions:
        arc = radius - math.sqrt(max(radius * radius - (x + half) ** 2, 0.0))
        if z > tolerance and abs(z - arc) > tolerance:
            problems.append("top off the arc")
    if volume(top) <= 0.0 or abs(volume(top) - sum(volume(wedge) for wedge in wedges)) > tolerance * max(width, 1.0):
        problems.append("collision does not fill the visible solid")
    if any(point not in top.positions for wedge in wedges for point in wedge.positions):
        problems.append("collision corner off the visible solid")
    return sorted(set(problems))


def last_chord_angle(shapes: PropShapes) -> float:
    wedge = hulls_of(shapes)[-1]
    (low_x, high_x) = spans(wedge)[0]
    top = {round(x, 9): max(p[2] for p in wedge.positions if abs(p[0] - x) < 1e-9) for x in (low_x, high_x)}
    return math.degrees(math.atan2(top[round(high_x, 9)] - top[round(low_x, 9)], high_x - low_x))


@pytest.mark.parametrize(
    ("height", "lip_angle", "width"), list(product(KICKER_HEIGHTS, KICKER_LIP_ANGLES, KICKER_WIDTHS))
)
def test_a_kicker_holds_every_property_at_the_ends_of_its_ranges(height: float, lip_angle: float, width: float) -> None:
    shapes = kicker(height=height, lip_angle=lip_angle, width=width)

    assert [] == kicker_problems(shapes, height, lip_angle, width)


@pytest.mark.parametrize("seed", KICKER_SEEDS)
def test_a_random_kicker_holds_every_property(seed: int) -> None:
    chance = random.Random(seed)
    height, lip_angle, width = chance.uniform(0.1, 10.0), chance.uniform(5.0, 80.0), chance.uniform(0.1, 10.0)

    assert [] == kicker_problems(kicker(height=height, lip_angle=lip_angle, width=width), height, lip_angle, width)


def test_a_kicker_builds_the_same_every_time() -> None:
    assert kicker() == kicker()


@pytest.mark.parametrize("lip_angle", KICKER_LIP_ANGLES)
def test_the_last_wedge_of_a_kicker_is_at_its_lip_angle(lip_angle: float) -> None:
    assert pytest.approx(lip_angle, abs=KICKER_LIP_TOLERANCE_DEGREES) == last_chord_angle(kicker(lip_angle=lip_angle))


def test_the_specified_kicker_is_its_length_and_its_lip() -> None:
    shapes = kicker(height=1.4, lip_angle=40.0, width=3.0)
    low, high = spans(mesh_of(shapes))[0]

    assert pytest.approx(KICKER_LENGTH, abs=KICKER_LENGTH_TOLERANCE) == high - low
    assert pytest.approx(40.0, abs=KICKER_LIP_TOLERANCE_DEGREES) == last_chord_angle(shapes)


def top_height(mesh: MeshSpec, x: float, y: float) -> float:
    return min(
        (offset - normal[0] * x - normal[1] * y) / normal[2] for normal, offset in planes(mesh) if normal[2] > 0.1
    )


def block_problems(shapes: PropShapes, fields: dict[str, float]) -> list[str]:
    length, width, height, depth = (fields[key] for key in ("length", "width", "height", "depth"))
    radius, unevenness = fields["edge_radius"], fields["unevenness"]
    mesh = mesh_of(shapes)
    tolerance = OBSTACLE_TOLERANCE * max(length, width, height + depth)
    problems = solid_problems(mesh, True)
    if hulls_of(shapes) != [mesh] or len(shapes.collision) != 1:
        problems.append("collision differs from the visible mesh")
    for axis, (low, high) in enumerate(spans(mesh)[:2]):
        half = (length, width)[axis] / 2.0
        if abs(low + half) > tolerance or abs(high - half) > tolerance:
            problems.append(f"bounds on axis {axis}")
    low, high = spans(mesh)[2]
    if abs(low + depth) > tolerance or high > height + tolerance:
        problems.append("height bounds")
    if not height - unevenness - tolerance <= top_height(mesh, 0.0, 0.0) <= height + tolerance:
        problems.append("centre outside the unevenness")
    inset = (height + depth) / math.tan(math.radians(QUARRY_BLOCK_MIN_FACE_ANGLE)) + radius
    reach_x, reach_y = length / 2.0 - inset, width / 2.0 - inset
    for share_x, share_y in product((-1.0, -0.5, 0.0, 0.5, 1.0), repeat=2):
        if reach_x > 0.0 and reach_y > 0.0:
            top = top_height(mesh, share_x * reach_x, share_y * reach_y)
            if not height - unevenness - tolerance <= top <= height + tolerance:
                problems.append("top more uneven than asked")
    return sorted(set(problems))


def block_extremes() -> list[dict[str, float]]:
    cases = []
    for length, width, height, depth in product(QUARRY_BLOCK_SIZE_VALUES, repeat=4):
        for radius_share, uneven_share in product((0.0, 1.0), repeat=2):
            cases.append({
                "length": length,
                "width": width,
                "height": height,
                "depth": depth,
                "edge_radius": radius_share * min(length, width, height + depth) * 0.25,
                "unevenness": uneven_share * height * 0.25,
            })
    return cases


@pytest.mark.parametrize("length", QUARRY_BLOCK_SIZE_VALUES)
@pytest.mark.parametrize("width", QUARRY_BLOCK_SIZE_VALUES)
def test_a_quarry_block_holds_every_property_at_the_ends_of_its_ranges(length: float, width: float) -> None:
    failures = []
    for case in block_extremes():
        if (case["length"], case["width"]) == (length, width):
            failures += [(problem, case) for problem in block_problems(block(**case), case)]

    assert [] == failures


@pytest.mark.parametrize("seed", QUARRY_BLOCK_SEEDS)
def test_a_random_quarry_block_holds_every_property(seed: int) -> None:
    chance = random.Random(seed)
    fields = {key: chance.uniform(0.2, 20.0) for key in ("length", "width", "height", "depth")}
    fields["edge_radius"] = chance.uniform(0.0, min(fields["length"], fields["width"], fields["height"]) * 0.25)
    fields["unevenness"] = chance.uniform(0.0, fields["height"] * 0.25)

    assert [] == block_problems(block(seed=seed, **fields), fields)


def test_a_quarry_block_builds_the_same_for_the_same_seed() -> None:
    assert block() == block()


def test_a_quarry_block_of_another_seed_differs() -> None:
    assert mesh_of(block(seed=1)).positions != mesh_of(block(seed=2)).positions


def test_the_faces_of_a_quarry_block_lean_in_between_85_and_90_degrees() -> None:
    mesh = mesh_of(block(edge_radius=0.0, unevenness=0.0))
    sides = [normal for normal, _ in planes(mesh) if abs(normal[2]) < 0.5]

    assert 4 == len(sides)
    assert all(
        -OBSTACLE_TOLERANCE <= normal[2] <= math.cos(math.radians(QUARRY_BLOCK_MIN_FACE_ANGLE)) for normal in sides
    )


def test_the_top_of_a_quarry_block_is_uneven() -> None:
    mesh = mesh_of(block(edge_radius=0.0))
    tops = [normal for normal, _ in planes(mesh) if normal[2] > 0.9]

    assert len(tops) > 1


def test_rounding_a_quarry_block_takes_the_radius_off_every_edge_above_ground() -> None:
    radius = 0.06
    sharp = mesh_of(block(edge_radius=0.0, unevenness=0.0))
    rounded = mesh_of(block(edge_radius=radius, unevenness=0.0))
    faces = planes(sharp)
    checked = []
    for first, second in product(range(len(faces)), repeat=2):
        shared = set(sharp.faces[first]) & set(sharp.faces[second])
        one, two = faces[first][0], faces[second][0]
        if first >= second or len(shared) != 2 or min(one[2], two[2]) < -0.5:
            continue
        bisector = normalize((one[0] + two[0], one[1] + two[1], one[2] + two[2]))
        removed = max(dot(bisector, p) for p in sharp.positions) - max(dot(bisector, p) for p in rounded.positions)
        checked.append((removed, radius * (1.0 / dot(bisector, one) - 1.0)))

    assert 8 == len(checked)
    assert [pytest.approx(expected, abs=OBSTACLE_TOLERANCE) for _, expected in checked] == [
        removed for removed, _ in checked
    ]
