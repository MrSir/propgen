# LODs and Collision

## LODs

`lod_ratios` lists one Decimate ratio per level of detail:

```json
"lod_ratios": [1.0, 0.5, 0.25]
```

| Rule | Why |
|---|---|
| 1 to 4 ratios | LOD0 plus up to three more. |
| The first is `1.0` | LOD0 is the full-detail mesh. |
| Each is smaller than the one before | Every LOD has fewer triangles. |
| Each is at least 0.01 | Below that Decimate removes nearly everything. |

### How a LOD is made

For each ratio after the first, the Blender adapter:

1. Adds a Decimate modifier (Collapse mode, Blender's default) to the LOD0 object with that ratio.
2. Evaluates the object and copies the result into a new mesh named `<name>_LOD<n>`.
3. Removes the modifier, so LOD0 and the next LOD start from the same mesh.

Each LOD is made from LOD0, not from the LOD before it. The slots, UVs and smooth flags carry over; Decimate merges vertices and interpolates the UVs it keeps. Every LOD is exported on its own as `<name>_LOD<n>.fbx`.

`propgen report` estimates each LOD's triangles as LOD0 × ratio. Collapse decimation lands within a few triangles of that.

### When LODs help

- **Round shapes** decimate well: cylinders and tubes with many segments lose rings and look the same from far away.
- **Box-only props** do not: a box has 12 triangles and nothing to remove, and Decimate may collapse thin boxes into slivers. Use a single LOD, `[1.0]`, and let the engine cull the prop by distance.
- A prop under about 200 triangles rarely needs LODs at all.

The engine decides when to switch LODs (Unreal: screen sizes per LOD). propgen only makes the meshes.

## Collision

`collision` lists convex shapes, `box` or `cylinder` only, each with a placement:

```json
"collision": [
  { "primitive": "box", "size": [0.6, 0.6, 0.15], "origin": [0.0, 0.0, 0.075] },
  { "primitive": "cylinder", "radius": 0.09, "height": 0.94, "segments": 8, "origin": [0.0, 0.0, 0.1] }
]
```

Each becomes a mesh named `UCX_<name>_NN` (`NN` from `00`) in `<name>_LOD0.fbx`, beside the render mesh. `UCX_` followed by the render mesh's name is the FBX convention Unreal, and other engines that follow it, read as one convex hull of custom collision. A cylinder hull is the convex hull of its rings, so it is exact for a cylinder.

| Rule | Why |
|---|---|
| Box and cylinder only | A convex hull of a tube or a concave extrusion would not match it. Cover those with boxes. |
| 0 to 32 shapes | More hulls cost more physics time for little gain. |
| No `slot`, no UVs | Collision is never drawn. |

Collision is written only in LOD0's FBX. LODs share LOD0's collision in the engine.

### Good collision

- Cover what a player or vehicle can hit, not every detail. A crate is one box; a handle needs nothing.
- Keep shapes slightly inside thin parts rather than outside, so objects do not float on air.
- Use fewer segments than the render mesh: 8 for a post.
- Leave `collision` out for decorative props that nothing touches. The engine then has no collision for the mesh unless it generates one itself.

Builders write their own collision; see [Builders](Builders).
