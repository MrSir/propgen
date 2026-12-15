# Troubleshooting

propgen prints the errors it expects as `error: <message>` on stderr and exits with code 1. Find your message below. Typer's usage errors, such as a missing option, show a usage box and exit with code 2. Anything else shows a Python traceback.

Prop file errors start with the exact path of the field. List items are counted from 0: `parts[1].radius` is the second part's radius. Errors at the top level say `prop`.

## Files and Blender

| Message | Cause | Fix |
|---|---|---|
| `prop parameter file not found: <path>` | `build --params` points at no file. | Check the path. Relative paths are resolved from your current directory; from a game repository use `poetry -P`. |
| `[Errno 2] No such file or directory: '<path>'` | `report` points at no file. | As above. |
| `Expecting ',' delimiter: line L column C (char N)` and other JSON messages | A JSON syntax error. | Strict JSON allows neither comments nor trailing commas. |
| `output path is not a folder: <path>` | `--out` is an existing file. | Pick a folder. |
| `Blender executable not set: pass --blender or set BLENDER_PATH` | No Blender given. | Pass `--blender` or set `BLENDER_PATH`. |
| `cannot start Blender <path>: <reason>` | The path is wrong or not executable. | Point at the Blender executable itself (`blender.exe` on Windows, `Blender.app/Contents/MacOS/Blender` on macOS). |
| `build` exits with 1 after Blender's log | The build script failed inside Blender. | Read the traceback above the exit. An old Blender (before 5.0) fails on API differences. |

## Top level

| Message | Fix |
|---|---|
| `prop: must be an object` | The file must hold one JSON object. |
| `prop: unknown fields ['…']` | Remove or fix the field. Allowed: `format_version`, `name`, `lod_ratios`, `parts`, `collision`, `builder`, `game`. |
| `format_version: missing` | Add `"format_version": 1`. |
| `format_version: 2 is outside [1, 1]` | The file is for a newer propgen; update the submodule. |
| `name: missing` / `name: must not be empty` | Add a name. |
| `name: <name> must be letters and digits, starting with a letter` | No spaces, underscores or hyphens: `BoomGateArm`, not `Boom_Gate_Arm`. |

## LOD ratios

| Message | Fix |
|---|---|
| `lod_ratios: needs 1 to 4 entries, has N` | Use one to four ratios. |
| `lod_ratios[i]: X is outside [0.01, 1.0]` | Use ratios between 0.01 and 1.0. |
| `lod_ratios[0]: must be 1.0, the full-detail LOD0` | Start with `1.0`. |
| `lod_ratios: must decrease from each LOD to the next` | Sort them from 1.0 down, without repeats. |

## Parts and collision

| Message pattern | Example | Fix |
|---|---|---|
| `parts: missing` | | Add `parts`, or a `builder`. |
| `parts: needs 1 to 256 entries, has N` | `parts: needs 1 to 256 entries, has 0` | At least one part. |
| `collision: needs 0 to 32 entries, has N` | | Merge collision shapes. |
| `<item>.primitive: must be one of [...], is X` | `parts[0].primitive: must be one of ['box', 'cylinder', 'tube', 'extrusion'], is cone` | Use a listed primitive. Collision allows only `box` and `cylinder`. |
| `<item>: unknown fields [...]` | `collision[0]: unknown fields ['slot']` | Remove the field. Collision shapes have no `slot`; a primitive takes only its own fields. |
| `<item>.slot: missing` | `parts[2].slot: missing` | Every part needs a slot. |
| `<field>: missing` | `parts[0].size: missing` | Add the primitive's required field. |
| `<field>: must be a number` / `a string` / `a list` / `true or false` | `parts[1].capped: must be true or false` | Wrong JSON type. `"0.5"` and `true` are not numbers. |
| `<field>: must be finite, is nan` | | Use a real number. |
| `<field>: X is outside [A, B]` | `parts[0].radius: 0.0 is outside [0.001, 1000.0]` | See the limits on [Parameter Reference](Parameter-Reference#limits-used-below). |
| `<field>: must be a whole number, is X` | `parts[0].segments: must be a whole number, is 8.5` | |
| `<field>: must be a list of N numbers` | `parts[0].origin: must be a list of 3 numbers` | Vectors are `[x, y, z]`; profile points `[x, y]`. |
| `<field>: needs A to B entries, has N` | `parts[1].path: needs 2 to 256 entries, has 1` | |
| `<item>.path[i]: repeats the point before it` | | Points closer than 1 mm. Remove one. |
| `<item>.profile: must run counter-clockwise` | | Reverse the profile's point order. |
| `<item>.profile: has no area` | | The points are in a line. |

## Builders

| Message | Fix |
|---|---|
| `builder: must be an object` | `builder` holds `{ "type": …, … }`. |
| `builder: cannot be combined with ['parts']` (or `['collision']`) | A builder makes both; remove the lists. |
| `builder.type: must be one of ['boom_gate', 'sign'], is X` | Use a known builder. |
| `builder: unknown fields [...]` | Remove or fix the field. See [Builders](Builders). |
| `builder.piece: must be one of ['housing', 'arm', 'rest_post']` | Pick a piece. |
| `builder.band_length: must not be longer than arm_length` | Shorten the bands. |
| `builder.band_length: gives N bands, more than 256` | Lengthen the bands. |
| `builder.arm_height: must put the underside of the arm above footing_height` | Raise the arm or lower the footing. |
| `builder.rest_post_size: must be at least arm_thickness + 0.04 to hold the arm` | Widen the rest post. |

## Geometry

| Message | Cause | Fix |
|---|---|---|
| `cannot normalize the zero-length vector (0.0, 0.0, 0.0)` | A tube path turns straight back on itself, so a ring has no direction, or a face has no area. | Move the point, or add one to round the turn. |

## Results look wrong

| Symptom | Likely cause |
|---|---|
| A face is dark or invisible from outside | A self-crossing extrusion profile. Draw the outline without crossings. |
| The texture is the wrong size | The material's repeat size, not the prop: UVs are always 1 unit = 1 m. Or the mesh is scaled in the engine. See [UVs and Texel Density](UVs-and-Texel-Density). |
| The texture is stretched on a sloped face | Box projection stretches faces at 45° to every axis by up to √2. Use a world-aligned material, or split the face. |
| A LOD has holes or slivers | Decimate collapsed thin boxes. Raise the ratio or drop the LOD for box-only props. |
| The engine generated its own collision | The `UCX_` names do not match the mesh, or the import's collision option was off. Do not rename the objects. |
| The prop is mirrored in the engine | The engine flips Y for its left-handed frame; expected. Mirror the placement offsets too. See [Output Files](Output-Files#axes-and-units). |
| The boom gate arm floats beside the housing | The arm is not at the pivot. See [Builders](Builders#putting-the-pieces-together). |
| `report`'s LOD counts differ from the engine's | They are estimates; Decimate lands within a few triangles, and the engine counts after its own triangulation. |
