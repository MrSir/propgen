# Parameter File

One prop is one JSON file. This page covers the file's conventions and sections; every field and limit is on [Parameter Reference](Parameter-Reference).

## A whole file

```json
{
  "format_version": 1,
  "name": "ExampleCrate",
  "lod_ratios": [1.0, 0.5],
  "parts": [
    { "primitive": "box", "slot": "Planks", "size": [1.2, 0.8, 0.8], "origin": [0.0, 0.0, 0.4] },
    {
      "primitive": "tube", "slot": "Handles",
      "path": [[-0.65, -0.2, 0.55], [-0.7, 0.0, 0.6], [-0.65, 0.2, 0.55]],
      "radius": 0.02, "segments": 6
    }
  ],
  "collision": [
    { "primitive": "box", "size": [1.2, 0.8, 0.9], "origin": [0.0, 0.0, 0.45] }
  ],
  "game": { "anything": "the game wants" }
}
```

## Sections

| Field | Required | Meaning |
|---|---|---|
| `format_version` | yes | Must be `1`. |
| `name` | yes | Names the mesh, the FBX files and the collision meshes. Letters and digits, starting with a letter. |
| `lod_ratios` | no | Decimate ratios, one FBX each. Default `[1.0]`, a single LOD. |
| `parts` | one of `parts` or `builder` | The shapes that make the render mesh. |
| `collision` | no, and not with `builder` | Convex shapes for collision. |
| `builder` | one of `parts` or `builder` | A builder that makes the parts and collision from a few sizes. See [Builders](Builders). |
| `game` | no | Free data for the calling project. propgen never reads it. |

Any other top-level field is an error, so a misspelt field is caught instead of ignored.

## Conventions

- **Strict JSON.** No comments, no trailing commas. Numbers may be written as `1` or `1.0`. `true` is not a number.
- **Metres, Z up.** Every size and position is in metres. +Z is up; the prop's origin is usually the point where it stands on the ground, which is also the pivot an engine places it by.
- **Right-handed axes**, like Blender. Facing +X with Z up, +Y is to the left. See [Output Files](Output-Files#axes-and-units) for how engines convert this.
- **Placement.** Every part and collision shape can have an `origin` `[x, y, z]` and a `rotation_degrees` `[x, y, z]`. The shape is made in its local space, rotated about X, then Y, then Z (Blender's XYZ Euler order), then moved to `origin`. Both default to zero.
- **Slots.** Each part names a material `slot`. Parts with the same slot share a material. The slot names become the FBX's material names, which the engine maps to its own materials. Slot order in the mesh is the order each slot first appears.
- **Parts are not merged.** Each part is its own closed piece of mesh. Parts may overlap or touch; propgen does not weld vertices or remove hidden faces.
- **One file per mesh.** A prop that must move in pieces, like a barrier arm, is several files, one per mesh. A builder can make each piece from the same sizes.

## `parts`

1 to 256 parts. Each has a `primitive`, a `slot`, that primitive's fields and optionally a placement:

```json
{ "primitive": "cylinder", "slot": "Steel", "radius": 0.05, "height": 1.0, "segments": 12,
  "origin": [0.0, 0.0, 0.1], "rotation_degrees": [0.0, 90.0, 0.0] }
```

| `primitive` | Fields |
|---|---|
| `box` | `size` |
| `cylinder` | `radius`, `height`, `segments` |
| `tube` | `path`, `radius`, `segments`, `capped` |
| `extrusion` | `profile`, `depth` |

[Primitives](Primitives) shows each local shape, where its origin is and how its faces are shaded.

## `collision`

0 to 32 shapes, `box` or `cylinder` only, with the same fields and placement as a part but no `slot`. Each becomes one convex `UCX_<name>_NN` mesh. Leave the section out, or empty, for a prop with no collision. See [LODs and Collision](LODs-and-Collision).

## `lod_ratios`

1 to 4 numbers between 0.01 and 1.0. The first must be `1.0`, the full-detail LOD0, and each must be smaller than the one before. `[1.0, 0.5, 0.25]` writes three FBX files. See [LODs and Collision](LODs-and-Collision).

## `builder`

An object with a `type` and that builder's fields. It replaces `parts` and `collision`; a file with both is an error.

```json
"builder": { "type": "boom_gate", "piece": "arm", "arm_length": 6.0, "arm_height": 1.0, … }
```

See [Builders](Builders).

## `game`

Anything the game wants to keep beside the prop, for example which engine material each slot gets. propgen checks only that it is valid JSON. This keeps a prop's description and its engine mapping in one file without propgen knowing about the engine.

## Format version

`format_version` is checked right after the top-level field names. A file written for a newer propgen fails with `format_version: 2 is outside [1, 1]`; update propgen. Adding optional fields, such as `builder`, does not change the version.
