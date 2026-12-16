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
| `cut_face` | A quarry rock face in three pieces: straight, inside corner and outside corner. |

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

## `cut_face`

A quarry rock face, one bench high, to tile side by side. One mesh per file, slot `Rock`, origin at the wall's base centre, front facing -Y. The surface is a displaced grid with horizontal bedding ledges, vertical drill half-pipes, leaning faces and smooth fracture noise, all seeded: the same seed gives the same mesh. It is open (no back or sides) and meant to sit against the wall it hides. Left and right edges are ragged and reach `edge_margin` past `width / 2` so neighbours overlap. Collision is a row of boxes about `collision_width` long, as deep as the face's mean relief.

| Field | Type | Meaning |
|---|---|---|
| `type` | string | `cut_face` |
| `piece` | string | `straight`, `in_corner` or `out_corner` |
| `seed` | integer | 0 to 2147483647 |
| `width`, `height` | number | Size in metres; `height` is exact. |
| `depth` | number | Greatest relief of the face from its back plane. |
| `edge_margin` | number | 0.1 to 10 m of overlap on each side. |
| `lean` | number | -0.5 to 0.5; positive leans the face back with height. |
| `bedding_spacing` | number | Bed height, at most `height`. |
| `drill_spacing` | number | Distance between drill lines. |
| `fracture` | number | 0 to 2; strength of bed steps and noise. |
| `corner_degrees` | number | 10 to 120; the bend of a corner piece, ignored for `straight`. |
| `collision_width` | number | Length of one collision box. |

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

## Adding a builder

A builder is a generic shape family, not one game's prop: its sizes come from the file, never from propgen. To add one:

1. Add its constants (`type` name, field names, slot names, proportions) to `src/propgen/constants.py`, and its `type` to `BUILDER_TYPES`.
2. Add a parameters dataclass and a reader in `src/propgen/services/builders/`. The reader takes the builder's `FieldReader`, rejects unknown fields and checks every rule that would otherwise give a broken shape, with the field path in the message.
3. Add a builder class whose constructor takes the parameters and whose `build()` returns `PropShapes(parts, collision)` made of the existing primitives.
4. Dispatch to it from `BuilderReader.read` and wire it in `create_builder_reader`.
5. Add an example file to `examples/`, tests, and a section on this page.

See [Architecture](Architecture#builders).
