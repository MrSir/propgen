# Output Files

`propgen build` writes one binary FBX per LOD into `--out`.

## Files and objects

For a prop named `Crate` with `lod_ratios` `[1.0, 0.5]` and two collision shapes:

| File | Object | What |
|---|---|---|
| `Crate_LOD0.fbx` | `Crate` | The full-detail render mesh. |
| | `UCX_Crate_00` | The first collision shape, a convex mesh. |
| | `UCX_Crate_01` | The second collision shape. |
| `Crate_LOD1.fbx` | `Crate_LOD1` | The render mesh decimated to about half. |

Nothing else is in the files: no cameras, lights, armatures, empties or textures.

`--out` is created if missing. Files with these names are overwritten; other files in the folder are left alone. When you remove a LOD or rename a prop, delete the stale files yourself.

## The render mesh

| Property | Value |
|---|---|
| Vertices | One set per part, not welded across parts. |
| Faces | Quads and n-gons as the primitives make them (box sides, cylinder caps, extrusion caps). The engine triangulates on import. |
| Normals | Not stored as custom normals. Each face has a smooth flag, exported with face smoothing (`mesh_smooth_type="FACE"`), so engines rebuild flat boxes and smooth cylinders the same way. |
| UVs | One layer, `UVMap`, box-projected at 1 UV unit = 1 m. See [UVs and Texel Density](UVs-and-Texel-Density). |
| Materials | One per slot, named after the slot, in the order slots first appear. They carry no textures or settings; the engine assigns its own material by name or by slot index. |

## Collision meshes

`UCX_<name>_NN`, numbered from `00` in the order of the `collision` list. Positions and faces only: no materials, no UVs. They are in LOD0's file only. See [LODs and Collision](LODs-and-Collision#collision).

## Axes and units

propgen works in metres with Z up and right-handed axes, which is Blender's own frame. The export uses Blender's FBX exporter defaults, which write the file in FBX's Y-up frame with a unit scale, so importers convert it back:

| Importer | What you get |
|---|---|
| Blender (re-import) | Exactly the propgen frame and sizes. |
| Unreal | Centimetres (1 m becomes 100 uu), Z up. Unreal's frame is left-handed, so the importer mirrors one axis: a part at +Y in the prop file ends up at −Y in Unreal, and X and Z keep their directions. |

The prop's origin is the mesh's pivot in every engine.

## Reading the files back

To check a build, re-import an FBX in Blender (File ▸ Import ▸ FBX) and look at the objects, their material slots and the UV editor. propgen's own Blender smoke test does the same headless: it reimports the example crate and checks names, material slots, triangle counts, sizes and UV spans. See [Development](Development#blender-smoke-tests).
