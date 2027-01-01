# Parameter Reference

Every field of a prop file, with its type, default and limits. The conventions are on [Parameter File](Parameter-File). Values outside a limit are errors, never clamped. Every number must be finite.

## Limits used below

| Name | Range | Used for |
|---|---|---|
| size | 0.001 to 1000.0 m | every size, radius, height, depth and builder size |
| position | −1000.0 to 1000.0 m | `origin`, path points, profile points |
| rotation | −360.0 to 360.0° | `rotation_degrees` |
| segments | 3 to 128, whole number | round shapes |

## Top level

| Field | Type | Default | Limits |
|---|---|---|---|
| `format_version` | number | required | exactly `1` |
| `name` | string | required | letters and digits, starting with a letter (`[A-Za-z][A-Za-z0-9]*`) |
| `lod_ratios` | list of numbers | `[1.0]` | 1 to 4 entries, each 0.01 to 1.0; the first is `1.0`; each smaller than the one before |
| `parts` | list of parts | required unless `builder` | 1 to 256 entries |
| `collision` | list of collision shapes | `[]` | 0 to 32 entries; not allowed with `builder` |
| `builder` | object | none | see [Builders](Builders); not allowed with `parts` or `collision` |
| `game` | anything | none | not read |

## Placement (every part and collision shape)

| Field | Type | Default | Limits | Meaning |
|---|---|---|---|---|
| `origin` | `[x, y, z]` | `[0, 0, 0]` | position | Where the shape's local origin goes. |
| `rotation_degrees` | `[x, y, z]` | `[0, 0, 0]` | rotation | Rotation about X, then Y, then Z, applied before the move. |

## Part

| Field | Type | Default | Limits |
|---|---|---|---|
| `primitive` | string | required | `box`, `cylinder`, `tube` or `extrusion` |
| `slot` | string | required | not empty |
| `fit_uv` | boolean | optional, default `false` | `true` maps the part's faces onto 0 to 1 over its X and Z bounds (back faces mirrored) instead of box-projecting them. |
| placement | | | see above |
| the primitive's fields | | | see below |

A part may hold only these fields; any other is an error, for example `parts[0]: unknown fields ['colour']`.

## Collision shape

| Field | Type | Default | Limits |
|---|---|---|---|
| `primitive` | string | required | `box` or `cylinder` |
| placement | | | see above |
| the primitive's fields | | | see below |

A collision shape has no `slot`.

## Primitive fields

### `box`

| Field | Type | Default | Limits | Meaning |
|---|---|---|---|---|
| `size` | `[x, y, z]` | required | size, each | Full size along each local axis. The box is centred on its origin. |

### `cylinder`

| Field | Type | Default | Limits | Meaning |
|---|---|---|---|---|
| `radius` | number | required | size | Radius of the side ring's corners. |
| `height` | number | required | size | Length along local +Z from the base at the origin. |
| `segments` | whole number | 12 | segments | Corners round the ring. |

### `tube`

| Field | Type | Default | Limits | Meaning |
|---|---|---|---|---|
| `path` | list of `[x, y, z]` | required | 2 to 256 points, each position | The centre line, in the part's local space. No two neighbouring points closer than 1 mm. |
| `radius` | number | required | size | Radius of every ring. |
| `segments` | whole number | 12 | segments | Corners round each ring. |
| `capped` | `true` / `false` | `true` | | Close both ends with flat caps. |

A path that turns back on itself by about 169° or more fails with `turns back too sharply for a tube`. A radius so large that the tube would fold into itself at a bend fails with `is too large for the bends of the path`.

### `extrusion`

| Field | Type | Default | Limits | Meaning |
|---|---|---|---|---|
| `profile` | list of `[x, y]` | required | 3 to 256 points, each position | A closed outline in local XY, counter-clockwise seen from +Z, with an area. The last point joins the first. No two neighbouring points closer than 1 mm, the last and first included. |
| `depth` | number | required | size | Length along local +Z from 0. |

A clockwise profile fails with `must run counter-clockwise`; reverse the point order. A profile that crosses itself is not caught, and gives inside-out faces.

## Builder

| Field | Type | Default | Limits |
|---|---|---|---|
| `type` | string | required | `boom_gate`, `sign`, `fence`, `boulder`, `assembly`, `kicker` or `quarry_block` |
| the builder's fields | | | see [Builders](Builders#boom_gate) |

## Generic constants

These are fixed in `src/propgen/constants.py`, not per prop:

| Constant | Value | Meaning |
|---|---|---|
| `PARAMETER_FORMAT_VERSION` | 1 | The only accepted `format_version`. |
| `UV_METRES_PER_UNIT` | 1.0 | 1 UV unit = 1 m. See [UVs and Texel Density](UVs-and-Texel-Density). |
| `DEFAULT_SEGMENTS` | 12 | `segments` when left out. |
| `COLLISION_PREFIX` | `UCX_` | Collision mesh prefix. |
| `LOD_FILE_PATTERN` | `{name}_LOD{lod}.fbx` | Output file names. |
| `UV_LAYER_NAME` | `UVMap` | The UV layer's name in Blender and the FBX. |
