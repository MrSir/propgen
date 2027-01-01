from itertools import product

EXAMPLES_FOLDER = "examples"
EXAMPLE_CRATE_FILE_NAME = "example_crate.json"
EXAMPLE_CRATE_NAME = "ExampleCrate"
EXAMPLE_CRATE_TRIANGLES = 84
EXAMPLE_CRATE_VERTICES = 78
EXAMPLE_CRATE_SLOTS = ("Planks", "Handles")
EXAMPLE_CRATE_SLOT_TRIANGLES = (24, 60)
EXAMPLE_CRATE_BOUNDS = (1.3199913, 0.8, 0.9)

TOLERANCE = 1e-9
BOX_SIZE = (2.0, 1.0, 1.0)
BOX_TRIANGLES = 12
BOX_CORNERS = 8
BOX_FACE_COUNT = 6
TWO_METRE_FACE_UV_SPAN = 2.0
CYLINDER_RADIUS = 0.5
CYLINDER_HEIGHT = 2.0
CYLINDER_SEGMENTS = 8
TUBE_PATH = ((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (1.0, 1.0, 1.0))
TUBE_RADIUS = 0.1
TUBE_SEGMENTS = 6
EXTRUSION_PROFILE = ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))
EXTRUSION_DEPTH = 0.5
PLACEMENT_ORIGIN = (1.0, 2.0, 3.0)
SLOT_NAME = "Paint"
OTHER_SLOT_NAME = "Rust"
PROP_NAME = "TestProp"
FBX_FILE_NAME = "TestProp_LOD0.fbx"
LOD_RATIO = 0.5
BUILD_BLENDER_EXECUTABLE = "blender"
BUILD_ENTRY_SCRIPT = "entry.py"
CLI_BLENDER_EXECUTABLE = "/opt/blender/blender"
OUTPUT_FOLDER = "out"
PARAMETER_FILE_NAME = "prop.json"

BLENDER_RUNNING_MODULE = "bpy"
BLENDER_TESTS_FOLDER = "blender"
BLENDER_PROPS_FOLDER = "props"
BLENDER_SIZE_TOLERANCE = 1e-3

EXAMPLE_BOOM_GATE_FILE_PATTERN = "example_boom_gate_{piece}.json"
BOOM_GATE_FIELDS = {
    "type": "boom_gate",
    "piece": "arm",
    "arm_length": 6.0,
    "arm_height": 1.0,
    "arm_thickness": 0.1,
    "band_length": 0.5,
    "housing_size": 0.4,
    "rest_post_size": 0.16,
    "footing_height": 0.15,
}
SIGN_FIELDS = {
    "type": "sign",
    "piece": "board_rectangle",
    "board_width": 1.2,
    "board_height": 0.8,
    "board_thickness": 0.02,
    "board_bend": 0.03,
    "post_height": 2.2,
    "post_radius": 0.04,
    "post_spacing": 1.0,
}
SIGN_PIECE_SUMMARIES = {
    "board_rectangle": ("SignBoardRectangle", 36, (1.2, 0.05, 0.8), 1, ("Face",)),
    "board_triangle": ("SignBoardTriangle", 8, (1.2, 0.02, 0.8), 1, ("Face",)),
    "post_single": ("SignPostSingle", 44, (0.08, 0.08, 2.2), 1, ("Post",)),
    "post_double": ("SignPostDouble", 88, (1.08, 0.08, 2.2), 2, ("Post",)),
}
SIGN_RECTANGLE_FRONT_UV_SPAN = (0.25, 1.0)
SIGN_RECTANGLE_FACE_COUNT = 8
SIGN_BEND_SEGMENTS_EXPECTED = 4
SIGN_POST_SEGMENTS_EXPECTED = 12
BOOM_GATE_ARM_LENGTH = 6.0
BOOM_GATE_LENGTH_TOLERANCE = 0.01
WELD_DECIMALS = 6
BOOM_GATE_BAND_COUNT = 12
BOOM_GATE_HINGE_OFFSET = 0.35
BOOM_GATE_HUB_RADIUS = 0.06
BOOM_GATE_CABINET_TOP = 1.2
BOOM_GATE_ARM_UNDERSIDE = 0.95
BOOM_GATE_PIECE_SUMMARIES = {
    "housing": ("ExampleBoomGateHousing", 80, 92, (0.6, 0.6, 1.24), 3, ("Footing", "Housing", "Mechanism")),
    "arm": ("ExampleBoomGateArm", 96, 144, (6.0, 0.1, 0.1), 1, ("BandRed", "BandWhite")),
    "rest_post": ("ExampleBoomGateRestPost", 32, 48, (0.36, 0.36, 1.05), 2, ("Footing", "Post")),
}
QUAD_MESH_POSITIONS = ((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (1.0, 0.0, 1.0), (0.0, 0.0, 1.0))
QUAD_MESH_FACES = ((0, 1, 2, 3),)

EXAMPLE_FENCE_FILE_PATTERN = "example_fence_{piece}.json"
FENCE_FIELDS = {
    "type": "fence",
    "piece": "span",
    "span_length": 2.0,
    "post_height": 1.2,
    "post_radius": 0.06,
    "rail_radius": 0.04,
    "post_segments": 8,
    "rail_segments": 8,
    "rail_heights": [0.5, 1.0],
    "end_overlap": 0.06,
    "sag": 0.02,
    "lean": 0.0,
    "post_embed": 0.1,
}
RUN_SPAN_LENGTH = 2.5
RUN_PIVOT_HEIGHT = 0.8
RUN_VARIANTS = 3
RUN_TOLERANCE = 1e-9
FENCE_PIECE_SUMMARIES = {
    "post": ("ExampleFencePost", 28, (0.12, 0.12, 1.3), 1, ("Post",)),
    "span": ("ExampleFenceSpan", 152, (2.12214, 0.08, 0.59999), 1, ("Rail",)),
}

BOULDER_FIELDS = {
    "type": "boulder",
    "seed": 101,
    "size": 1.0,
    "flatness": 0.25,
    "points": 14,
    "cuts": 4,
    "bevel": 0.04,
    "noise": 0.02,
    "subdivisions": 1,
}
BOULDER_NAME = "TestBoulder"
BOULDER_FEW_POINT_FIELDS = {
    "seed": 301,
    "flatness": 0.15,
    "points": 12,
    "cuts": 6,
    "bevel": 0.04,
    "noise": 0.02,
    "subdivisions": 0,
}
BOULDER_SMALL_SIZES = (0.001, 0.0011, 0.01, 0.5, 1.0)
BOULDER_FEW_POINT_SEEDS = (301, *range(20))
BOULDER_LOD_RATIOS = [1.0, 0.5, 0.25]
BOULDER_SEEDS = (1, 101, 202, 303, 9999)
BOULDER_SIZES = (0.3, 1.0, 2.5)
BOULDER_SIZE_TOLERANCE = 1e-9
BOULDER_TINY_SEEDS = tuple(range(10))
BOULDER_CONVEX_TOLERANCE = 1e-6
BOULDER_GROUND_TOLERANCE = 1e-9
BOULDER_SLIVER_SEEDS = (66, 326, 329)
BOULDER_HARD_CASES = (
    {"points": 32, "cuts": 12, "flatness": 0.7, "bevel": 0.05, "noise": 0.08, "subdivisions": 0, "seed": 0},
    {"points": 32, "cuts": 1, "flatness": 0.0, "bevel": 0.0, "noise": 0.08, "subdivisions": 0, "seed": 4},
    {"points": 32, "cuts": 12, "flatness": 0.557, "bevel": 0.033, "noise": 0.08, "subdivisions": 0, "seed": 5},
    {"points": 8, "cuts": 9, "flatness": 0.7, "bevel": 0.027, "noise": 0.0, "subdivisions": 0, "seed": 346},
    {"points": 12, "cuts": 12, "flatness": 0.7, "bevel": 0.05, "noise": 0.0, "subdivisions": 1, "seed": 973},
    {"points": 29, "cuts": 0, "flatness": 0.0, "bevel": 0.05, "noise": 0.0, "subdivisions": 0, "seed": 1039},
    {"points": 32, "cuts": 12, "flatness": 0.7, "bevel": 0.024, "noise": 0.08, "subdivisions": 1, "seed": 2250},
    {"points": 8, "cuts": 12, "flatness": 0.0, "bevel": 0.0, "noise": 0.045, "subdivisions": 1, "seed": 2314},
    {"points": 32, "cuts": 12, "flatness": 0.7, "bevel": 0.05, "noise": 0.08, "subdivisions": 3, "seed": 66},
)
HULL_SCALES = (1e-6, 1e-3, 1e3, 1e6)
CLIP_NORMAL_LENGTHS = (1e-8, 1e8)
BOULDER_BAD_FIELDS = (
    ("seed", -1),
    ("seed", 1.5),
    ("size", 0.0),
    ("size", float("nan")),
    ("size", float("inf")),
    ("flatness", -0.1),
    ("flatness", 0.8),
    ("points", 7),
    ("points", 33),
    ("points", 8.5),
    ("cuts", -1),
    ("cuts", 13),
    ("bevel", 0.06),
    ("noise", 0.09),
    ("subdivisions", 4),
)
OCTAHEDRON_HULL_POINTS = (
    (1.0, 0.0, 0.0),
    (-1.0, 0.0, 0.0),
    (0.0, 1.0, 0.0),
    (0.0, -1.0, 0.0),
    (0.0, 0.0, 1.0),
    (0.0, 0.0, -1.0),
    (0.1, 0.1, 0.1),
)
OCTAHEDRON_CORNERS = 6
OCTAHEDRON_FACES = 8
CUBE_HULL_POINTS: tuple[tuple[float, float, float], ...] = tuple((x, y, z) for x, y, z in product((0.0, 1.0), repeat=3))
CUBE_CORNERS = 8
CUBE_FACETS = 6
CUBE_SPARE_POINTS = (
    ((0.5, 0.5, 1.0),),
    ((0.5, 0.0, 0.0),),
    ((0.0, 0.0, 0.0), (1.0, 1.0, 1.0)),
    ((1e-12, 0.0, 0.0),),
)
FLAT_HULL_POINTS = (
    (),
    tuple((float(step), 0.0, 0.0) for step in range(5)),
    ((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (1.0, 1.0, 0.0), (0.0, 1.0, 0.0)),
)
NEAR_DUPLICATE_POINT = (1e-12, 0.0, 0.0)
NEARLY_COPLANAR_HULL_POINTS = (
    (0.0, 1.0, 1.0),
    (0.99999999, 0.0, 1.0),
    (1.0, 1.0, 0.99999999),
    (0.5, 0.5, 1.0),
    (0.5, 0.0, 0.0),
)
HULL_TIMEOUT_SECONDS = 10
HULL_COUNT_SCRIPT = """
from propgen.services.geometry.convex_polytope import ConvexHullBuilder

result = ConvexHullBuilder().build({points!r})
print(len(result.vertices), len(result.faces))
"""
NON_FINITE_VALUES = (float("nan"), float("inf"), float("-inf"))

ASSEMBLY_PIECE_NAME = "builder.pieces"
ASSEMBLY_BOX_PIECE = {"shape": "box", "slot": "Paint", "size": [0.4, 0.2, 0.1]}
ASSEMBLY_CYLINDER_PIECE = {"shape": "cylinder", "slot": "Rust", "size": [0.2, 0.2, 0.4]}
ASSEMBLY_NAME = "TestStand"
ASSEMBLY_TWO_PIECES = (
    {"shape": "box", "slot": "Paint", "size": [0.4, 0.2, 0.1], "position": [0.0, 0.0, 0.05], "bevel": 0.01},
    {
        "shape": "cylinder",
        "slot": "Rust",
        "size": [0.2, 0.2, 0.4],
        "position": [0.5, 0.1, 0.3],
        "bevel": 0.02,
        "segments": 12,
    },
)
ASSEMBLY_TWO_PIECE_LOW = (-0.2, -0.1, 0.0)
ASSEMBLY_TWO_PIECE_HIGH = (0.6, 0.2, 0.5)
ASSEMBLY_BOUNDS_TOLERANCE = 1e-4
ASSEMBLY_SIZES = (0.002, 0.0022, 0.05, 1.0, 5.0)
ASSEMBLY_SEGMENTS = (3, 4, 5, 12, 64)
ASSEMBLY_BEVEL_RATIOS = (0.0, 0.001, 0.5, 0.9, 0.999, 1.0)
ASSEMBLY_RANDOM_SEEDS = tuple(range(50))
ASSEMBLY_PLANE_TOLERANCE = 1e-6
ASSEMBLY_BOX_TRIANGLES = 12
ASSEMBLY_CHAMFERED_BOX_TRIANGLES = 44
ASSEMBLY_CHAMFERED_BOX_VERTICES = 24
ASSEMBLY_BAD_PIECE_FIELDS = (
    ("shape", "sphere", "shape"),
    ("shape", "", "shape"),
    ("shape", 1, "shape"),
    ("size", [0.0019, 0.1, 0.1], "size[0]"),
    ("size", [0.1, 5.001, 0.1], "size[1]"),
    ("size", [0.1, 0.1, 0.0], "size[2]"),
    ("size", [-0.1, 0.1, 0.1], "size[0]"),
    ("size", [float("nan"), 0.1, 0.1], "size[0]"),
    ("size", [0.1, float("inf"), 0.1], "size[1]"),
    ("size", [0.1, 0.1, float("-inf")], "size[2]"),
    ("size", [0.1, 0.1], "size"),
    ("size", [0.1, 0.1, 0.1, 0.1], "size"),
    ("size", [True, 0.1, 0.1], "size[0]"),
    ("size", "big", "size"),
    ("bevel", -0.001, "bevel"),
    ("bevel", 0.0501, "bevel"),
    ("bevel", float("nan"), "bevel"),
    ("bevel", float("inf"), "bevel"),
    ("bevel", True, "bevel"),
    ("bevel", "0.01", "bevel"),
    ("position", [0.0, 0.0], "position"),
    ("position", [float("nan"), 0.0, 0.0], "position[0]"),
    ("position", [0.0, 1000.1, 0.0], "position[1]"),
    ("rotation_degrees", [0.0, 0.0, 360.1], "rotation_degrees[2]"),
    ("rotation_degrees", [float("inf"), 0.0, 0.0], "rotation_degrees[0]"),
    ("size", [10**400, 0.1, 0.1], "size[0]"),
    ("bevel", 10**400, "bevel"),
    ("position", [0.0, -(10**400), 0.0], "position[1]"),
    ("slot", "", "slot"),
    ("slot", 3, "slot"),
)
ASSEMBLY_BAD_SEGMENTS = (2, 129, 8.5, float("nan"), "12", 10**400)

HUGE_WHOLE_NUMBERS = (10**400, -(10**400), 2 * 10**308)
HUGE_WHOLE_NUMBER_DIGITS = (310, 401, 4300, 4301, 5001)
HUGE_NUMBER_FIELDS = (
    ("format_version", {"format_version": "HUGE"}),
    ("lod_ratios[1]", {"lod_ratios": [1.0, "HUGE"]}),
    ("parts[0].size[0]", {"parts": [{"primitive": "box", "slot": "Paint", "size": ["HUGE", 1.0, 1.0]}]}),
)
HUGE_NUMBER_PLACEHOLDER = '"HUGE"'

SMALLEST_PRIMITIVES = (
    {"primitive": "box", "size": [0.001, 0.001, 0.001]},
    {"primitive": "cylinder", "radius": 0.001, "height": 0.001},
    {"primitive": "tube", "radius": 0.001, "path": [[0.0, 0.0, 0.0], [0.0, 0.0, 0.001]]},
    {"primitive": "extrusion", "depth": 0.001, "profile": [[0.0, 0.0], [0.001, 0.0], [0.001, 0.001], [0.0, 0.001]]},
)
SMALLEST_PRIMITIVE_ORIGINS = ((0.0, 0.0, 0.0), (10.0, -10.0, 5.0), (1000.0, 1000.0, -1000.0))

COLLINEAR_PARAMETERS = (0.0, 0.3, 1.0)
COLLINEAR_DIRECTION = (0.3, -0.7, 0.55)
COLLINEAR_ORIGINS = ((0.0, 0.0, 0.0), (10.1, -7.3, 3.7), (100.1, -73.3, 37.7), (999.1, -730.3, 377.7))
COLLINEAR_LENGTHS = (0.001, 0.002, 0.01, 0.5, 1.0, 10.0)
SMALLEST_FACE_SIDE = 0.001
FACE_NORMAL_TOLERANCE = 1e-6
TILTED_FACE_DEGREES = 45.0
EXACT_TOLERANCE = 1e-9
NON_FINITE_FACES = (
    ((float("nan"), 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)),
    ((float("inf"), 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)),
    ((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, float("-inf"), 0.0)),
    ((0.0, 0.0, 0.0), (1e200, 0.0, 0.0), (0.0, 1e200, 0.0)),
)

FLAT_PROFILE_SEEDS = range(25)
FLAT_PROFILE_POINTS = 100
FLAT_PROFILE_CORNER = 985.0
FLAT_PROFILE_LENGTHS = (0.001, 10.0)
REPEATED_POINT_PROFILES = (
    [[0.0, 0.0], [1.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0]],
    [[0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0], [0.0, 0.0]],
    [[0.0, 0.0], [1.0, 0.0], [1.0, 1e-10], [1.0, 1.0], [0.0, 1.0]],
    [[900.0, 900.0], [901.0, 900.0], [901.0, 900.0], [901.0, 901.0]],
)
DOUBLED_BACK_PATHS = (
    [[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 0.0]],
    [[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.0, 1e-9, 0.0]],
    [[0.0, 0.0, 0.0], [0.0, 0.0, 1.0], [0.0, 1.0, 1.0], [0.0, 0.0, 1.0]],
)

BRACKET_PATH = ((0.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, 1.0, 1.0), (0.0, 1.0, 0.0))
UNEVEN_CORNER_PATH = ((0.0, 0.0, 0.0), (0.0, 0.0, 1.0), (10.0, 0.0, 1.0), (10.0, 0.0, 0.0))
WIDE_SHARP_PATH = ((-999.0, 0.0, 999.0), (-87.72897761151773, 0.0, 0.0), (-999.0, 999.0, 999.0))
INWARD_SIDE_PATH = (
    (598.54, 526.24, 999.0),
    (0.0, 999.0, 0.0),
    (0.0, -529.66, 0.0),
    (0.0, 121.92, -999.0),
    (999.0, -699.78, -108.92),
)
RIGHT_ANGLE_PATH = ((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (1.0, 1.0, 0.0))
SLANTED_STRAIGHT_PATH = ((0.0, 0.0, 0.0), (0.1, 0.2, 0.3), (1.0, 2.0, 3.0))
THIN_TUBE_RADIUS = 0.01
SMALLEST_TUBE_RADIUS = 0.001
LARGEST_TUBE_RADIUS = 1000.0
ACCEPTED_TUBES = (
    (BRACKET_PATH, THIN_TUBE_RADIUS, 12),
    (UNEVEN_CORNER_PATH, THIN_TUBE_RADIUS, 12),
    (WIDE_SHARP_PATH, LARGEST_TUBE_RADIUS, 12),
    (BRACKET_PATH, THIN_TUBE_RADIUS, 3),
    (BRACKET_PATH, THIN_TUBE_RADIUS, 64),
)
ACCEPTED_TUBE_IDS = ("bracket", "uneven_corner", "wide_sharp", "bracket_3_sides", "bracket_64_sides")
FOLDED_TUBES = (
    (RIGHT_ANGLE_PATH, LARGEST_TUBE_RADIUS, 12),
    (INWARD_SIDE_PATH, LARGEST_TUBE_RADIUS, 12),
)
ACCEPTED_TURN_DEGREES = (0.0, 45.0, 90.0, 160.0, 168.4)
REJECTED_TURN_DEGREES = (168.6, 170.0, 179.0, 180.0)
RIGHT_ANGLE_LARGEST_RADIUS = 1.39
RIGHT_ANGLE_FOLDING_RADIUS = 1.41
SQUARE_TUBE_SEGMENTS = 4
RANDOM_TUBE_SEEDS = tuple(range(50))
RANDOM_TUBE_POINT_LIMITS = (2, 8)
RANDOM_TUBE_SEGMENTS = (3, 4, 12, 64)
RANDOM_TUBE_RADII = (0.001, 0.05, 1.0)
RANDOM_TUBE_LEG_RATIOS = (4.0, 40.0)
FAR_PLACEMENT = {"origin": [1000.0, -1000.0, 1000.0], "rotation_degrees": [30.0, 45.0, -60.0]}
FAR_SMALLEST_PROFILE = ((-1000.0, -1000.0), (-999.999, -1000.0), (-999.999, -999.999), (-1000.0, -999.999))
NEARLY_CLOSED_CORNER_PROFILE = ((0.0, 0.0), (1000.0, 0.0), (1000.0, 1e-10))
FOLDED_RAIL_FIELDS = {
    "span_length": 0.01,
    "sag": 0.001,
    "end_overlap": 0.0,
    "rail_radius": 300.0,
    "rail_heights": [301.0],
    "post_height": 700.0,
}
PLACED_REACH = 3000.0
AREA_NOISE_POINTS = ((0.0, 0.0), (0.3, 0.4), (0.6, 0.8))
AREA_NOISE_SEEDS = tuple(range(25))
KICKER_FIELDS = {"type": "kicker", "height": 1.4, "lip_angle": 40.0, "width": 3.0}
KICKER_HEIGHTS = (0.1, 1.4, 10.0)
KICKER_LIP_ANGLES = (5.0, 7.0, 40.0, 42.0, 80.0)
KICKER_WIDTHS = (0.1, 3.0, 10.0)
KICKER_SEEDS = tuple(range(50))
KICKER_BAD_FIELDS = tuple(
    (key, value)
    for key, values in (
        ("height", (0.0, 0.099, 10.001, -1.4, float("nan"), float("inf"), "1.4", None)),
        ("lip_angle", (0.0, 4.999, 80.001, -40.0, float("nan"), float("-inf"), "40", None)),
        ("width", (0.0, 0.099, 10.001, -3.0, float("nan"), float("inf"), "3", None)),
    )
    for value in values
)
KICKER_LENGTH = 3.846
KICKER_LENGTH_TOLERANCE = 0.01
KICKER_LIP_TOLERANCE_DEGREES = 2.0
KICKER_WEDGE_DEGREES = 3.5
QUARRY_BLOCK_FIELDS = {
    "type": "quarry_block",
    "seed": 2203,
    "length": 5.0,
    "width": 3.0,
    "height": 1.5,
    "depth": 0.3,
    "edge_radius": 0.06,
    "unevenness": 0.05,
}
QUARRY_BLOCK_SIZE_VALUES = (0.2, 3.0, 20.0)
QUARRY_BLOCK_SEEDS = tuple(range(50))
QUARRY_BLOCK_BAD_FIELDS = (
    *(
        (key, value)
        for key in ("length", "width", "height", "depth")
        for value in (0.0, 0.199, 20.001, -1.0, float("nan"), float("inf"), "1", None)
    ),
    ("edge_radius", -0.001),
    ("edge_radius", 0.451),
    ("edge_radius", float("nan")),
    ("edge_radius", float("inf")),
    ("unevenness", -0.001),
    ("unevenness", 0.376),
    ("unevenness", float("nan")),
    ("unevenness", float("inf")),
    ("seed", -1),
    ("seed", 2147483648),
    ("seed", 1.5),
    ("seed", float("nan")),
    ("seed", "1"),
)
QUARRY_BLOCK_MIN_FACE_ANGLE = 85.0
OBSTACLE_TOLERANCE = 1e-6
KICKER_NAME = "TestKicker"
QUARRY_BLOCK_NAME = "TestQuarryBlock"
OBSTACLE_BLENDER_CASES = (
    (KICKER_NAME, KICKER_FIELDS, 12),
    (QUARRY_BLOCK_NAME, QUARRY_BLOCK_FIELDS, 1),
)
