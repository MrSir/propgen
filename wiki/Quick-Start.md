# Quick Start

Five minutes from an empty file to an FBX with LODs and collision. It assumes you have done the [Installation](Installation) and set `BLENDER_PATH`.

## 1. Write a prop file

Save this as `build/Bollard.json`. It is a steel bollard: a concrete base, a post, a cap and a reflective band, with one cylinder for collision.

```json
{
  "format_version": 1,
  "name": "Bollard",
  "lod_ratios": [1.0, 0.5],
  "parts": [
    { "primitive": "box", "slot": "Concrete", "size": [0.4, 0.4, 0.1], "origin": [0.0, 0.0, 0.05] },
    { "primitive": "cylinder", "slot": "Steel", "radius": 0.08, "height": 0.9, "segments": 16, "origin": [0.0, 0.0, 0.1] },
    { "primitive": "cylinder", "slot": "Steel", "radius": 0.09, "height": 0.04, "segments": 16, "origin": [0.0, 0.0, 1.0] },
    { "primitive": "cylinder", "slot": "Band", "radius": 0.082, "height": 0.08, "segments": 16, "origin": [0.0, 0.0, 0.8] }
  ],
  "collision": [
    { "primitive": "box", "size": [0.4, 0.4, 0.1], "origin": [0.0, 0.0, 0.05] },
    { "primitive": "cylinder", "radius": 0.09, "height": 0.94, "segments": 8, "origin": [0.0, 0.0, 0.1] }
  ]
}
```

Things to notice:

- Units are metres and Z is up. The prop's origin is where it stands on the ground.
- A box is centred on its `origin`; a cylinder's base sits on its `origin`.
- Parts with the same `slot` share a material. This prop has three slots: `Concrete`, `Steel` and `Band`.
- The band is slightly wider than the post so it shows. Parts are not merged; overlapping is fine.

## 2. Check it

```bash
poetry run propgen report build/Bollard.json
```

```
Bollard: 200 vertices, 192 triangles
  slot Concrete: 12 triangles
  slot Steel: 120 triangles
  slot Band: 60 triangles
  LOD0: ratio 1.00, about 192 triangles
  LOD1: ratio 0.50, about 96 triangles
  bounds 0.400 x 0.400 x 1.040 m
  collision shapes: 2
```

`report` reads the file with every check `build` does, so fix any `error:` here first. The [Troubleshooting](Troubleshooting) page lists every message.

## 3. Build it

```bash
poetry run propgen build --params build/Bollard.json --out build/Bollard
```

This writes two files:

| File | Holds |
|---|---|
| `build/Bollard/Bollard_LOD0.fbx` | The mesh `Bollard`, plus `UCX_Bollard_00` and `UCX_Bollard_01` |
| `build/Bollard/Bollard_LOD1.fbx` | The mesh `Bollard_LOD1`, decimated to about half the triangles |

## 4. Import it

In Unreal, import `Bollard_LOD0.fbx` as a static mesh. The `UCX_` meshes become its simple collision, and its three material slots are named `Concrete`, `Steel` and `Band`. Add `Bollard_LOD1.fbx` as LOD 1. [Game Integration](Game-Integration) shows how to script this.

Assign a material to each slot. The UVs are in metres, so a tileable texture that covers 2 m looks 2 m wide on every prop: see [UVs and Texel Density](UVs-and-Texel-Density).

## 5. Try a builder

Some props are easier to describe by a few sizes. The `boom_gate` builder makes a road barrier in three pieces. Build the example arm:

```bash
poetry run propgen report examples/example_boom_gate_arm.json
poetry run propgen build --params examples/example_boom_gate_arm.json --out build/BoomGateArm
```

See [Builders](Builders) for the fields and how the three pieces fit together.

## Next steps

- Every field and limit: [Parameter Reference](Parameter-Reference).
- Shapes of the primitives: [Primitives](Primitives).
- Common changes: [Prop Recipes](Prop-Recipes).
