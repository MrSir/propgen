---
name: propgen
description: propgen low-poly prop generator. Use when writing or changing a prop parameter file, building a prop, or changing or testing propgen itself.
---

# propgen

propgen turns one prop parameter file into FBX files: a LOD0 mesh with its `UCX_` collision, plus decimated LOD1..3, through headless Blender. Paths to a game's prop files and to Blender always arrive as arguments: read the calling project's own skill for them.

## Parameter file

One JSON file per prop. `format_version` must be `1`; any top-level field not listed below is an error.

| Field | Meaning |
|---|---|
| `name` | Letters and digits, starting with a letter. Names the mesh, the FBX files and the collision. |
| `lod_ratios` | Optional, default `[1.0]`. 1–4 decimate ratios, first `1.0`, each smaller than the last. One FBX per entry. |
| `parts` | 1–256 shapes that make the render mesh. Each has `primitive`, `slot` and the primitive's fields. |
| `collision` | Optional, 0–32 convex shapes (`box` or `cylinder` only), no `slot`. |
| `builder` | Instead of `parts` and `collision` (a file with both is an error): `{"type": ..., ...}`, which makes them from a few sizes. See [Builders](#builders). |
| `game` | Free data for the calling project; propgen never reads it. |

A part may add `"fit_uv": true`: its faces map onto 0–1 over the part's X and Z bounds (back faces mirrored) instead of box projection, for a face that shows one image.

Every part and collision shape may add `origin` `[x, y, z]` and `rotation_degrees` `[x, y, z]` (applied X, then Y, then Z, like Blender's XYZ Euler), both default zero. Units are metres, Z up.

| `primitive` | Fields | Local shape |
|---|---|---|
| `box` | `size` `[x, y, z]` | Centred on the origin. |
| `cylinder` | `radius`, `height`, `segments` (3–128, default 12) | Base at the origin, along +Z; smooth sides, flat caps. |
| `tube` | `path` (2–256 points), `radius`, `segments`, `capped` (default `true`) | A ring at every path point; no two neighbouring points closer than 1 mm, no turn back of about 169° or more, and no radius so large that the tube folds at a bend. |
| `extrusion` | `profile` (3–256 `[x, y]` points, counter-clockwise, neighbours at least 1 mm apart, first point not repeated at the end), `depth` | Profile in XY, extruded along +Z from 0 to `depth`. |

`slot` names a material slot. Parts with the same slot share it; the slot names become the FBX material names, which the importing engine maps to its own materials.

UVs are box-projected in world space after placement at 1 UV unit = 1 m, so a material's tiling works out the same on every prop. Scale a texture in the material, never in the prop. The `fence` builder turns its rails' UVs a quarter turn (`turn_uv`, builders only), so texture V runs along both posts and rails.

## Builders

A builder makes `parts` and `collision` from a few sizes. Run `report` to see what it made. Its slot names are fixed by the builder, except `assembly`'s.

`assembly`: 1–200 boxes and cylinders listed in `pieces`, for furniture and tools. Each piece has `shape` (`box` or `cylinder`), `size` `[x, y, z]` (0.002–5 m; a cylinder is round, so x = y is its diameter and z its length), `slot`, and optionally `position` and `rotation_degrees` (of the piece's centre, default zero), `bevel` (chamfer width, 0 to half the smallest size, default 0) and, for a cylinder, `segments`. Every piece is a closed mesh and may overlap others. No collision. UVs stay inside 0–1: each face starts at 0, at 1 UV unit = 1 m, and a face longer than 1 m is scaled down evenly to fit.

`sign`: one file per piece, all with the same sizes. Fields: `piece` (`board_rectangle`, `board_triangle`, `post_single`, `post_double`), `board_width`, `board_height`, `board_thickness`, `board_bend` (≤ 0.25 × `board_width`), `post_height`, `post_radius`, `post_spacing` (≥ 2 × `post_radius` for the double post). Boards have the slot `Face` with `fit_uv`, origin bottom centre, front facing -Y; posts have the slot `Post`.

`boom_gate`: one file per piece, all with the same sizes. Fields: `piece` (`housing`, `arm`, `rest_post`), `arm_length`, `arm_height`, `arm_thickness`, `band_length` (≤ `arm_length`, at most 256 bands), `housing_size`, `rest_post_size` (≥ `arm_thickness` + 0.04), `footing_height` (below the arm's underside).

| Piece | Origin | Slots |
|---|---|---|
| `housing` | ground under the cabinet | `Footing`, `Housing`, `Mechanism` |
| `arm` | the pivot; the arm runs along +X for `arm_length`, raised by −90° about Y | `BandRed`, `BandWhite` |
| `rest_post` | ground under the arm's centre line | `Footing`, `Post` |

`boulder`: one angular rock per file. Fields: `seed`, `size` (the longest extent, m), `flatness` (0–0.7, how much lower than wide), `points` (8–32 random points whose convex hull is the start shape), `cuts` (0–12 random plane cuts), `bevel` (0–0.05 of `size`, edge chamfer), `noise` (0–0.08 of `size`, in-or-out move of points inside a facet), `subdivisions` (0–3). One slot `Rock`, origin at the base centre, one convex hull collision taken before bevel and noise.

`fence`: one file per piece. Fields: `piece` (`post`, `span`), `span_length`, `post_height`, `post_radius`, `post_segments`, `rail_radius`, `rail_segments`, `rail_heights`, `end_overlap`, `sag`, `lean`, `post_embed`. A post (slot `Post`) has its origin on the ground and reaches `post_embed` below it; a span (slot `Rail`) has its origin on the ground under the start post's centre and runs along +X for `span_length`. `services/layout/run_layout.py` places both along a polyline (see the wiki's `Builders` page).

`kicker`: `height` (0.1–10), `lip_angle` (5–80°), `width` (0.1–10). A circular arc from level ground up to `lip_angle` at `height`, vertical back, rising towards +X, origin at the centre of the footprint. Slot `Kicker`; one convex wedge hull per 3.5° of arc or less.

`quarry_block`: `seed`, `length`, `width` (footprint), `height` (above ground), `depth` (below), all four 0.2–20, `edge_radius` (0 to a quarter of the smallest side), `unevenness` (0 to a quarter of `height`). Faces lean in at 85–90°, the top is cut down by at most `unevenness`, and the one collision hull is the convex mesh itself. Slot `Block`, origin on the ground.

The arm's pivot is at `(0, housing_size / 2 + 1.5 × arm_thickness, arm_height)` in the housing's space (`BoomGateParameters.hinge_offset` is its Y). The full description is in the wiki's `Builders` page.

## Commands

From another folder (a game repo holding propgen as a submodule) use `poetry -P <propgen folder> run propgen <command>`, which keeps relative paths working.

- `report <prop.json>`: vertex, triangle and per-slot counts, approximate LOD triangles, bounds and collision count, without Blender. Check a new file here first.
- `build --params <prop.json> --out <folder> [--blender <exe>]`: writes `<name>_LOD0.fbx` (mesh plus `UCX_<name>_NN`) and `<name>_LOD<n>.fbx` for each further ratio into the folder. `--blender` falls back to `BLENDER_PATH`.

Errors print `error: <file>: <field path>: <problem>` and exit with 1.

## Changing propgen

Follow [`CLAUDE.md`](../../../CLAUDE.md): code, geometry and test rules, constants once in `src/propgen/constants.py`, generic values only, no game data and no game paths. A new primitive gets a class in `services/primitives/`, a spec in `services/params/prop_parameters.py`, reader support and a branch in `PrimitiveFactory`. A new builder gets its parameters, reader and builder class in `services/builders/`, its constants in `constants.py` and a branch in `BuilderReader`. Update `wiki/` (published by `.github/workflows/wiki.yml`), the README and this skill in the same change. Never change git state; the developer commits here, then updates the submodule pointer in the game repo.

## Tests

- `poetry run pytest tests` runs the unit and integration tests without Blender. On Windows add `--basetemp <private folder>` if pytest cannot use its default temp folder.
- `poetry run ruff check`, `poetry run ruff format --check` and `poetry run mypy src tests` must pass.
- The Blender smoke layer in `tests/blender/` runs only inside Blender: `<blender> -b --factory-startup --python-exit-code 1 --python tests/blender/run_blender_tests.py -- --site-packages <folder>`, where `<folder>` holds pytest installed for Blender's Python.
