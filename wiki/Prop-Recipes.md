# Prop Recipes

Common changes to a prop file, each as a small before-and-after. Check every change with `propgen report` before building.

## Stand a prop on the ground

A box is centred on its origin, a cylinder's base is at its origin. For a prop whose origin is the ground point:

```json
{ "primitive": "box", "slot": "Body", "size": [1.0, 0.6, 0.8], "origin": [0.0, 0.0, 0.4] }
{ "primitive": "cylinder", "slot": "Post", "radius": 0.05, "height": 1.2 }
```

`report`'s bounds show the total size; the lowest point should be z = 0. A footing can go a few centimetres below 0 so the prop sits into uneven ground.

## Add a LOD

```json
"lod_ratios": [1.0]
```
becomes
```json
"lod_ratios": [1.0, 0.5, 0.25]
```

Two more FBX files are written. Decimating a box-only prop saves little and can collapse thin parts, so add LODs to props with round shapes first. See [LODs and Collision](LODs-and-Collision).

## Lay a cylinder on its side

A cylinder runs along local +Z. Rotate it:

| Direction | `rotation_degrees` |
|---|---|
| along +X | `[0, 90, 0]` |
| along +Y | `[-90, 0, 0]` |
| along −X | `[0, -90, 0]` |

```json
{ "primitive": "cylinder", "slot": "Pipe", "radius": 0.1, "height": 2.0,
  "rotation_degrees": [0.0, 90.0, 0.0], "origin": [-1.0, 0.0, 0.1] }
```

The base moves to `origin`, so this pipe runs from x = −1 to x = +1 and rests on the ground.

## Add a handle or rail

Use a `tube` with three or more points. Points are in the part's space, so a handle on a crate's side:

```json
{ "primitive": "tube", "slot": "Handles", "radius": 0.02, "segments": 6,
  "path": [[-0.65, -0.2, 0.55], [-0.7, 0.0, 0.6], [-0.65, 0.2, 0.55]] }
```

For a long rail with posts, use one tube along the top and a cylinder per post. For a rail that ends in the ground, leave the tube `capped` and let the ends sink below z = 0.

## Make a beam, kerb or bracket

Draw the cross-section as a counter-clockwise `profile` in XY, then rotate the extrusion so its depth runs where you want:

```json
{ "primitive": "extrusion", "slot": "Steel", "depth": 3.0,
  "profile": [[0.0, 0.0], [0.1, 0.0], [0.1, 0.01], [0.01, 0.01], [0.01, 0.1], [0.0, 0.1]],
  "rotation_degrees": [0.0, 90.0, 0.0] }
```

This is a 100 × 100 × 10 mm angle iron, 3 m long along +X. If `report` says `must run counter-clockwise`, reverse the points.

## Use two materials on one shape

A part has one slot. Split the shape into parts, each with its own slot: a striped pole is several short cylinders, a sign is a thin box for the face and a thicker box for the frame. Parts may touch.

## Give a prop collision

Add the fewest boxes and cylinders that cover where something can hit:

```json
"collision": [
  { "primitive": "box", "size": [1.2, 0.8, 0.9], "origin": [0.0, 0.0, 0.45] }
]
```

A handle or thin rail usually needs no collision of its own. Cylinders for collision can use fewer segments (8) than the render mesh. See [LODs and Collision](LODs-and-Collision#collision).

## Reuse sizes across pieces

When several meshes must fit together, such as a barrier's housing, arm and rest post, use a builder so every piece is made from the same sizes. See [Builders](Builders).

## Keep a prop under a triangle budget

`report` prints triangles per slot. In order:

1. Lower `segments` on cylinders and tubes. 8 is fine for anything thinner than 10 cm.
2. Merge parts that are never seen apart into one box.
3. Remove faces nobody sees by shortening parts that run into each other.
4. Add LODs.

## Map slots to engine materials

Keep the mapping in the file's `game` section, which propgen ignores:

```json
"game": { "material_instances": { "Planks": "MI_Wood", "Handles": "MI_RustyMetal" } }
```

The game's import script reads it. See [Game Integration](Game-Integration).
