# Primitives

Four shapes make every prop. Each is built in its own local space, then placed by the part's `origin` and `rotation_degrees` ([Parameter File](Parameter-File#conventions)). Every face winds counter-clockwise seen from outside, so normals point out, and every shape is closed unless a tube is left uncapped.

| Primitive | Local origin | Shading | Vertices | Triangles |
|---|---|---|---|---|
| `box` | centre | flat | 8 | 12 |
| `cylinder` | centre of the base | smooth sides, flat caps | 4 × segments | 4 × segments − 4 |
| `tube` | the path's own coordinates | smooth sides, flat caps | (points + 2) × segments when capped | 2 × segments × (points − 1) + caps |
| `MeshSpec` (builder-only, no JSON form) | positions and faces given by a builder, such as `boulder` or `assembly` | flat unless the builder sets it |
| `extrusion` | the profile's own coordinates | flat | 2 × profile points | 2 × points + 2 × (points − 2) |

"Flat" faces get one normal each; "smooth" faces share normals round the ring. The Blender adapter writes these as per-face smooth flags, and the FBX is exported with face smoothing, so engines keep the same shading.

## `box`

```json
{ "primitive": "box", "slot": "Planks", "size": [1.2, 0.8, 0.8], "origin": [0.0, 0.0, 0.4] }
```

Eight corners at ±size/2, six quads. Centred on its origin, so a box standing on the ground needs `origin` z = height / 2.

## `cylinder`

```json
{ "primitive": "cylinder", "slot": "Steel", "radius": 0.05, "height": 1.0, "segments": 12 }
```

A ring of `segments` corners at `radius` in local XY at z = 0, and the same ring at z = `height`. The first corner is on local +X. Sides are quads, smooth shaded. Caps are flat n-gons. The base sits on the origin, so a post on the ground needs no z offset.

To lay a cylinder along another axis, rotate it: `[0, 90, 0]` points it along +X, `[-90, 0, 0]` along +Y.

`radius` is the corners' radius, so with few segments the flat sides are a little inside it. 8 segments are enough for small handles, 12 to 16 for posts.

## `tube`

```json
{ "primitive": "tube", "slot": "Handles",
  "path": [[-0.65, -0.2, 0.55], [-0.7, 0.0, 0.6], [-0.65, 0.2, 0.55]],
  "radius": 0.02, "segments": 6 }
```

A ring at every path point, at right angles to the path's direction there. The direction at a point is halfway between the directions of the two segments that meet there, however long each one is, so bends are mitred halfway. Each ring is turned from the one before with the least twist (parallel transport), so long tubes do not corkscrew. With `capped` (the default) both ends get flat caps.

Use it for railings, handles, pipes and cables. For a sharp corner, add two points near the corner, each a little further from it than the tube's radius (closer folds the tube, and the file is rejected); for a smooth bend, add more points along an arc.

A tube's radius stays the same everywhere; at a sharp bend the ring is not widened, so a 90° corner is pinched. Keep bends to about 45° per point.

## `extrusion`

```json
{ "primitive": "extrusion", "slot": "Planks",
  "profile": [[-0.6, 0.0], [0.6, 0.0], [0.5, 0.1], [-0.5, 0.1]],
  "depth": 0.8, "origin": [0.0, 0.4, 0.8], "rotation_degrees": [90.0, 0.0, 0.0] }
```

The `profile` outline in local XY, pushed along +Z from 0 to `depth`. One quad per profile edge, flat shaded, and an n-gon cap at each end. Engines triangulate the caps, so a concave profile works as long as it does not cross itself.

Use it for anything with a constant cross-section: angle iron, I-beams, kerbs, sign plates, ramps. The example above is a lid plank chamfered on two sides, rotated so its depth runs along −Y.

## Choosing a primitive

| Want | Use |
|---|---|
| A plank, panel, block or plate | `box` |
| A post, drum, wheel or pipe stub | `cylinder` |
| A bent rail, handle or cable | `tube` |
| A beam, kerb, bracket or any profile | `extrusion` |
| A collision shape | `box` or `cylinder` only |

## Triangle budget

Props are low-poly. Round shapes cost the most: a 12-segment cylinder is 44 triangles, a box is 12. `propgen report` prints the total and the count per slot. Lower `segments` first, then merge small parts, then add LODs ([LODs and Collision](LODs-and-Collision)).
