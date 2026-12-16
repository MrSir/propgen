EXAMPLES_FOLDER = "examples"
EXAMPLE_CRATE_FILE_NAME = "example_crate.json"
EXAMPLE_CRATE_NAME = "ExampleCrate"
EXAMPLE_CRATE_TRIANGLES = 84
EXAMPLE_CRATE_VERTICES = 78
EXAMPLE_CRATE_SLOTS = ("Planks", "Handles")
EXAMPLE_CRATE_SLOT_TRIANGLES = (24, 60)
EXAMPLE_CRATE_BOUNDS = (1.32, 0.8, 0.9)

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

CUT_FACE_FIELDS = {
    "type": "cut_face",
    "piece": "straight",
    "seed": 5,
    "width": 10.0,
    "height": 9.0,
    "depth": 1.5,
    "edge_margin": 1.0,
    "lean": 0.05,
    "bedding_spacing": 3.0,
    "drill_spacing": 3.0,
    "fracture": 0.8,
    "corner_degrees": 90.0,
    "collision_width": 3.5,
}
CUT_FACE_EXAMPLE_FILE_NAME = "example_cut_face.json"
CUT_FACE_EXAMPLE_NAME = "CutFace"
CUT_FACE_STRAIGHT_COLLISION_COUNT = 4
CUT_FACE_CORNER_HALF_ANGLE = 45.0
CUT_FACE_MESH_POSITIONS = ((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (1.0, 0.0, 1.0), (0.0, 0.0, 1.0))
CUT_FACE_MESH_FACES = ((0, 1, 2, 3),)
