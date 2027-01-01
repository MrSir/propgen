# Builders

A builder makes a prop's `parts` and `collision` from a few sizes, so a prop that has many parts, or several meshes that must fit together, is described once by what matters: how long, how high, how thick. A file uses a builder instead of `parts` and `collision`:

```json
{
  "format_version": 1,
  "name": "BoomGateArm",
  "builder": {
    "type": "boom_gate",
    "piece": "arm",
    "arm_length": 6.0,
    "arm_height": 1.0,
    "arm_thickness": 0.1,
    "band_length": 0.5,
    "housing_size": 0.4,
    "rest_post_size": 0.16,
    "footing_height": 0.15
  }
}
```

`name`, `lod_ratios` and `game` work as in any prop file. Everything after the builder is the same as for a hand-written file: the builder's parts get the same box-projected UVs, `report` counts them, and `build` exports them with LODs and `UCX_` collision. To see what a builder made, run `propgen report`.

| `type` | Makes |
|---|---|
| `boom_gate` | A road barrier in three pieces: housing, arm and rest post. |
| `sign` | A sign in four pieces: a bent rectangular board, a flat triangular board, a single post and a double post. |
| `fence` | A fence or railing in two pieces: a post and a span of rails. |
| `boulder` | An angular blasted-rock boulder with a convex hull for collision. |
| `assembly` | Any prop joined from listed boxes and cylinders, without collision. |
| `kicker` | A curved launch ramp with wedge collision. |
| `quarry_block` | A quarried stone block with rounded edges, an uneven top and one convex collision hull. |

The builder's proportions that are not fields (footing margin, cap overhang, hub radius and so on) are generic constants in `src/propgen/constants.py`, named `BOOM_GATE_*`.

## `sign`

A road sign on a post. Four meshes, one file each, all with the same sizes and a different `piece`. A board is one mesh with the slot `Face`, its origin at the bottom centre and its front facing -Y; its `fit_uv` mapping spans the front face exactly 0 to 1, so one image shows once across it. A post is one or two cylinders with the slot `Post`, origin on the ground.

| Field | Type | Limits | Meaning |
|---|---|---|---|
| `type` | string | `sign` | |
| `piece` | string | `board_rectangle`, `board_triangle`, `post_single` or `post_double` | Which mesh this file makes. |
| `board_width` | number | size | Board width (the triangle's base). |
| `board_height` | number | size | Board height. |
| `board_thickness` | number | size | Board thickness. |
| `board_bend` | number | 0 to 0.25 × `board_width` | How far the rectangle's centre bulges toward the front. The triangle is flat. |
| `post_height` | number | size | Post height. |
| `post_radius` | number | size | Post radius. |
| `post_spacing` | number | size, at least 2 × `post_radius` for `post_double` | Distance between the two posts' centres. |

Collision is one box per board and one cylinder per post.

## `boom_gate`

A boom barrier, the up-and-down arm across a site or car park entrance. It is three meshes, so the arm can be shown down or raised by rotating it about its pivot, and the rest post can stand anywhere under its tip. Write three files with the same sizes and a different `piece` each.

```
   housing                       arm (pivot at its origin)                  rest post
   ┌──┐
   │  ├●═══╤═══╤═══╤═══╤═══╤═══╤═══╤═══╤═══╤═══╤═══╤═══╤═══╗               ╓─╖
   │  │   red white red …                                    ─ ─ ─ ─ ─ ─ ►  ║ ║
   │  │                                                                     ║ ║
 ▄▄█▄▄█▄▄                                                                 ▄▄█▄▄
```

### Fields

| Field | Type | Limits | Meaning |
|---|---|---|---|
| `type` | string | `boom_gate` | |
| `piece` | string | `housing`, `arm` or `rest_post` | Which mesh this file makes. |
| `arm_length` | number | size | Length of the arm from the pivot to the tip. |
| `arm_height` | number | size | Height of the pivot and of the arm's centre line above the ground. About 1 m on real barriers. |
| `arm_thickness` | number | size | The arm's square cross-section. |
| `band_length` | number | size, at most `arm_length` | Length of each red or white band. The last band is shorter when the length does not divide evenly. At most 256 bands. |
| `housing_size` | number | size | Width and depth of the housing cabinet. |
| `rest_post_size` | number | size, at least `arm_thickness` + 0.04 | Width and depth of the rest post. It must be wide enough for the cradle's two prongs either side of the arm. |
| `footing_height` | number | size, below the arm's underside | Height of the concrete footing under the housing and the rest post. |

`size` is 0.001 to 1000 m. Unknown fields are errors.

### The pieces

All three are in their own space, with Z up and the arm pointing along +X.

**`housing`** stands on the ground at its origin.

| Part | Slot | Shape |
|---|---|---|
| Footing | `Footing` | box, `housing_size` + 0.2 wide, `footing_height` high |
| Cabinet | `Housing` | box, `housing_size` wide, from the footing up to `arm_height` + `housing_size` × 0.5 |
| Cap | `Housing` | box, 0.02 wider all round, 0.04 high, on top |
| Hinge hub | `Mechanism` | cylinder, radius `arm_thickness` × 0.6, `arm_thickness` long, along +Y from the cabinet's +Y side at `arm_height` |
| Counterweight | `Mechanism` | box on the cabinet's +Y side behind the hub (−X), `housing_size` × 0.5 high |

Collision: the footing, the cabinet with its cap, and the counterweight, as three boxes.

**`arm`** has its pivot at the origin.

| Part | Slot | Shape |
|---|---|---|
| Bands | `BandRed`, `BandWhite`, alternating from the pivot | boxes `band_length` × `arm_thickness` × `arm_thickness`, from x = 0 to x = `arm_length`, centred on Y and Z |

Collision: one box over the whole arm. The mesh spans exactly `arm_length` along +X, and rotating it about +Y raises it: a rotation of −90° about Y points it straight up.

**`rest_post`** stands on the ground at its origin, under the arm's centre line.

| Part | Slot | Shape |
|---|---|---|
| Footing | `Footing` | box, `rest_post_size` + 0.2 wide, `footing_height` high |
| Post | `Post` | box, `rest_post_size` wide, from the footing up to the arm's underside (`arm_height` − `arm_thickness` / 2) |
| Cradle prongs | `Post` | two boxes 0.02 thick either side of the arm, `arm_thickness` high, centred at `arm_height` |

Collision: the footing, and the post up to the top of the prongs.

### Putting the pieces together

In the housing's space:

| Piece | Place its origin at | Rotation |
|---|---|---|
| housing | `(0, 0, 0)` | none |
| arm, down | `(0, housing_size / 2 + 1.5 × arm_thickness, arm_height)` | none |
| arm, raised | the same point | −90° about Y |
| rest post | `(d, housing_size / 2 + 1.5 × arm_thickness, 0)` | none |

where `d` is how far from the pivot the arm rests, a little less than `arm_length` so the tip passes over the cradle, for example `arm_length` − 0.3.

The pivot point is the centre of the hinge hub's outer face plus half the arm's thickness, so the arm's side touches the hub. With the example sizes (`housing_size` 0.4, `arm_thickness` 0.1, `arm_height` 1.0) it is `(0, 0.35, 1.0)`.

Engines with a left-handed frame flip Y on import (see [Output Files](Output-Files#axes-and-units)); apply the same flip to these offsets.

### Size of the output

With the example files in `examples/example_boom_gate_*.json` (`arm_length` 6, `band_length` 0.5):

| Piece | Vertices | Triangles | Bounds (m) | Collision |
|---|---|---|---|---|
| housing | 80 | 92 | 0.600 × 0.600 × 1.240 | 3 |
| arm | 96 | 144 | 6.000 × 0.100 × 0.100 | 1 |
| rest post | 32 | 48 | 0.360 × 0.360 × 1.050 | 2 |

The arm grows by 12 triangles per band.

### Checks

Besides the field limits:

| Message | Fix |
|---|---|
| `builder.band_length: must not be longer than arm_length` | Shorten the bands. |
| `builder.band_length: gives N bands, more than 256` | Lengthen the bands. |
| `builder.arm_height: must put the underside of the arm above footing_height` | Raise the arm or lower the footing; the rest post would have no height. |
| `builder.rest_post_size: must be at least arm_thickness + 0.04 to hold the arm` | Widen the rest post or thin the arm. |

## `fence`

A fence or railing laid along a line: posts and spans of rails, one file each. Examples: `examples/example_fence_post.json` and `example_fence_span.json`. Every file has all the fields; files of one fence share the sizes and differ in `piece`, and span variants differ in `sag` and `lean`.

| Field | Type | Meaning |
|---|---|---|
| `piece` | string | `post` or `span`. |
| `span_length` | number | Distance between two post centres. |
| `post_height`, `post_radius` | number | The post, a cylinder. |
| `post_segments`, `rail_segments` | integer | Optional sides of the post and the rails, 3 to 128, default 12. |
| `rail_radius` | number | Radius of each rail tube. Too large for the bend of the rails is an error. |
| `rail_heights` | list | 1 to 4 rail centre heights, rising by at least 2 × `rail_radius`; the lowest stays above the ground and the highest below `post_height`. |
| `end_overlap` | number | How far a rail reaches past each post centre, at most 0.25 × `span_length`. |
| `post_embed` | number | How far the post and its collision reach below the ground, so it does not hang over the downhill side of a slope. |
| `sag`, `lean` | number | Dip and sideways (+Y) bow of the rails at mid-span, at most 0.1 × `span_length`. The ends stay put. |

| Piece | Origin | Slot | Collision |
|---|---|---|---|
| `post` | ground under the post's centre; the post runs from `-post_embed` to `post_height` | `Post` | one cylinder |
| `span` | ground under the start post's centre; the rails run along +X for `span_length` | `Rail` | one box from the lowest rail to the highest |

Texture V runs along the length of both posts and rails, so a grain texture follows each piece.

### Laying a run

`propgen.services.layout.run_layout.RunLayout(span_length, pivot_height, variant_count, ground_height)` places the pieces along a polyline of `(x, y)` points; `ground_height(x, y)` gives the ground's Z, and `pivot_height` is the mean of `rail_heights`. `layout(polyline)` returns a `Run`:

- `posts`: a `location` and `yaw_degrees` each. Posts stay vertical. There is one on every polyline point, and each segment is split on its own.
- `spans`: a `location`, `yaw_degrees`, `pitch_degrees` (positive is nose up), `length_scale` (scale along X) and `variant` index. Each span follows the ground between its two posts, and `length_scale` is its post-to-post distance over `span_length`. A remainder under 0.2 × `span_length` is added to the span before it.

The location of a pitched span is offset so that the rails at `pivot_height` meet both posts. A rail at another height shifts along the run by `(height - pivot_height) * sin(pitch)`, so its ends stay inside the posts only while `sin(pitch)` is at most `(end_overlap + post_radius) / max|height - pivot_height|`. A transform cannot shear the mesh: for steeper ground, lengthen `end_overlap` or bring the rails closer together. Units and axes are propgen's: metres, Z up.

## Adding a builder

A builder is a generic shape family, not one game's prop: its sizes come from the file, never from propgen. To add one:

1. Add its constants (`type` name, field names, slot names, proportions) to `src/propgen/constants.py`, and its `type` to `BUILDER_TYPES`.
2. Add a parameters dataclass and a reader in `src/propgen/services/builders/`. The reader takes the builder's `FieldReader`, rejects unknown fields and checks every rule that would otherwise give a broken shape, with the field path in the message.
3. Add a builder class whose constructor takes the parameters and whose `build()` returns `PropShapes(parts, collision)` made of the existing primitives.
4. Dispatch to it from `BuilderReader.read` and wire it in `create_builder_reader`.
5. Add an example file to `examples/`, tests, and a section on this page.

See [Architecture](Architecture#builders).

## boulder

One seeded rock per file: the convex hull of random points, cut by random planes, its edges chamfered, then subdivided and roughened by noise. The same file always makes the same mesh.

| Field | Range | Meaning |
|---|---|---|
| `seed` | 0–2147483647 | Picks the shape |
| `size` | 0.001–1000 | Longest extent in metres |
| `flatness` | 0–0.7 | How much lower than wide |
| `points` | 8–32 | Random points of the start hull |
| `cuts` | 0–12 | Random plane cuts |
| `bevel` | 0–0.05 | Edge chamfer, as a share of `size` |
| `noise` | 0–0.08 | Largest in-or-out move of a point inside a facet, as a share of `size`; narrow facets move less, facet edges stay put |
| `subdivisions` | 0–3 | Each level makes four triangles of one |

The mesh is closed, has the slot `Rock` and its origin at the centre of its base. Its one collision shape is the convex hull after the cuts and before the chamfer and noise. A builder is the only way to get a hull as collision: a hand-written `collision` list stays `box` and `cylinder`.

## kicker

A ramp whose surface is a circular arc from level ground up to `lip_angle` at `height`, with a vertical back. It rises towards +X and its origin is on the ground at the centre of its footprint. The arc's radius is `height ÷ (1 − cos lip_angle)`, so its length is that radius times `sin lip_angle`.

| Field | Range | Meaning |
|---|---|---|
| `height` | 0.1–10 | Height of the lip in metres |
| `lip_angle` | 5–80 | Slope at the lip in degrees |
| `width` | 0.1–10 | Width along Y in metres |

One slot, `Kicker`. The collision is one convex wedge per 3.5° of arc or less, with the same corners as the mesh.

## quarry_block

A stone block with four side faces leaning in at 85–90°, a top cut by a few gently tilted planes and rounded edges above the ground. The base is `length` × `width` at `depth` below the origin, and the centre of the top is at `height`. The mesh is convex, and its collision hull is the mesh itself. The same file always makes the same block.

| Field | Range | Meaning |
|---|---|---|
| `seed` | 0–2147483647 | Picks the faces' lean and the top cuts |
| `length`, `width` | 0.2–20 | Footprint in metres, along X and Y |
| `height`, `depth` | 0.2–20 | Above and below the ground in metres |
| `edge_radius` | 0 to a quarter of the smallest of `length`, `width`, `height + depth` | Rounding of the edges |
| `unevenness` | 0 to a quarter of `height` | Largest drop of the top below `height` |

One slot, `Block`. Lean is also limited to a quarter of the smaller footprint side, so narrow tall blocks have steeper faces. Rounding and cuts smaller than 0.01% of the longest side are left out.

## `assembly`

Joins the boxes and cylinders in `pieces` into one mesh, for props such as benches, shelves and tools. Pieces may overlap. There is no collision.

| Field | Type | Limits | Meaning |
|---|---|---|---|
| `type` | string | `assembly` | |
| `pieces` | list | 1–200 | The pieces below. |

Each piece:

| Field | Type | Limits | Meaning |
|---|---|---|---|
| `shape` | string | `box` or `cylinder` | |
| `size` | `[x, y, z]` | 0.002–5 m each | A cylinder stands along Z and is round: x = y is its diameter, z its length. |
| `position` | `[x, y, z]` | ±1000 m | The piece's centre. Default zero. |
| `rotation_degrees` | `[x, y, z]` | ±360 | Applied X, then Y, then Z, about the centre. Default zero. |
| `bevel` | number | 0 to half the smallest size | Chamfer on every edge of a box, or both rims of a cylinder. Default 0. |
| `segments` | integer | 3–128 | Cylinders only. Default 12. |
| `slot` | string | | Material slot name. |

Every piece is a closed mesh with outward normals. Sizes closer than 0.1 mm to a degenerate shape snap to it. UVs stay inside 0–1: each face starts at 0 at 1 UV unit = 1 m, and a face longer than 1 m is scaled down evenly to fit.
