# How It Works

What happens between a prop file and its FBX files. The code layout is on [Architecture](Architecture).

```
prop.json
   │  1. read and check          PropParameterReader (+ BuilderReader)
   ▼
PropParameters  (name, LOD ratios, parts, collision)
   │  2. make each shape         PrimitiveFactory
   │  3. place it                Placement
   │  4. project its UVs         BoxProjector
   │  5. join the parts          MeshAccumulator
   ▼
Mesh  (vertices, faces, slots, UVs, smooth flags)          ── propgen report stops here
   │  6. start Blender           BlenderLauncher → blender -b … entry.py
   │  7. build objects           MeshObjectBuilder, MaterialSlots
   │  8. make LODs               LodMaker (Decimate)
   │  9. export                  FbxExporter
   ▼
<name>_LOD0.fbx (+ UCX_), <name>_LOD1.fbx, …
```

## 1. Read and check

`PropParameterReader` reads the JSON and checks it completely before anything is built: unknown fields, the format version, the name, LOD ratios, every primitive's fields and limits, path and profile points that repeat, paths that turn back or fold the tube, and profiles that are clockwise or have no area. The first problem stops the read with a `PropParameterError` naming the field's path, such as `parts[3].profile`.

If the file has a `builder`, the `BuilderReader` reads its fields, checks them and runs the builder, which returns the parts and collision shapes a hand-written file would have listed. From here on both kinds of file are the same.

The result is a frozen `PropParameters`: the name, the LOD ratios, and tuples of parts and collision shapes, each a primitive spec plus a `Placement`.

## 2. Make each shape

`PrimitiveFactory` turns each spec into a `Shape`: positions, polygon faces and a smooth flag per face, in the primitive's local space. See [Primitives](Primitives).

## 3. Place it

`Placement` rotates every position about X, then Y, then Z, by `rotation_degrees`, then adds `origin`.

## 4. Project its UVs

`BoxProjector` gives every face its own UVs, from the face's placed positions: it picks the axis the face's normal points along most and projects onto the plane across it, at 1 UV unit = 1 m. Because this happens after placement, a rotated part still gets world-aligned UVs. See [UVs and Texel Density](UVs-and-Texel-Density).

## 5. Join the parts

`MeshAccumulator` appends each placed shape to one mesh: its positions, its faces (renumbered), its face UVs, its smooth flags and its slot. A slot gets an index the first time a part uses it. Vertices are not welded, so every part stays a closed piece.

`propgen report` stops here and prints the counts.

## 6. Start Blender

`propgen build` checks that the prop file exists and that `--out` is a folder or can be one, reads the prop file once (so errors appear before Blender starts), then runs:

```
<blender> -b --factory-startup --python-exit-code 1 --python src/propgen/blender/entry.py -- --params <file> --out <folder>
```

`entry.py` adds `src/` to Blender's `sys.path` and runs steps 1 to 5 again inside Blender, so the mesh Blender builds is exactly the one `report` counted.

## 7. Build objects

In an empty factory scene, `MeshObjectBuilder` creates one mesh object named after the prop, from the vertices and faces. It adds one material per slot (named after the slot, created once and shared), sets each face's material index and smooth flag, and writes the face-corner UVs into a layer named `UVMap`.

Each collision shape becomes its own object, `UCX_<name>_00`, `UCX_<name>_01`, …, with only positions and faces: no materials and no UVs.

## 8. Make LODs

For each LOD ratio after the first, `LodMaker` adds a Decimate modifier to the LOD0 object, evaluates it into a new mesh named `<name>_LOD<n>`, and removes the modifier again, so LOD0 is never changed. See [LODs and Collision](LODs-and-Collision).

## 9. Export

`FbxExporter` selects the objects for one file and exports only them, meshes only, with face smoothing and no embedded textures:

| File | Objects |
|---|---|
| `<name>_LOD0.fbx` | `<name>` and every `UCX_<name>_NN` |
| `<name>_LOD<n>.fbx` | `<name>_LOD<n>` |

`entry.py` prints `wrote <path>` for each and exits with 0. Any error ends Blender with exit code 1, which `propgen build` passes on. See [Output Files](Output-Files).

## Determinism

There is no randomness. The same prop file and propgen version always give the same mesh, UVs and FBX contents.
