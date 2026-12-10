# Game Integration

How a game repository uses propgen: as a git submodule, with its own prop files, a build wrapper and an engine import script.

## Layout in a game repository

```
<game repo>/
  tools/propgen/                 propgen as a git submodule
  <game data folder>/Props/
    Crate.json                   one prop file per mesh, in propgen's format
    Crate/                       build output: Crate_LOD0.fbx, Crate_LOD1.fbx, …
    BoomGateHousing.json
    BoomGateArm.json
    BoomGateRestPost.json
  Scripts/
    Build-Prop.*                 wrapper: runs propgen build for one prop
    <engine>/import_props.py     engine-side import of the FBX files
```

The prop files and their FBX output are game data and live in the game repository. propgen holds only the generator, its examples and its tests.

## Adding propgen

```bash
git submodule add <propgen repository url> tools/propgen
poetry -P tools/propgen install
```

The submodule pins one propgen commit, so a game always rebuilds its props with the version that made them.

## Running it from the game repository

`poetry -P` runs propgen in its own environment while keeping your current directory, so paths stay relative to the game repository:

```bash
poetry -P tools/propgen run propgen report Props/Crate.json
poetry -P tools/propgen run propgen build --params Props/Crate.json --out Props/Crate --blender <blender>
```

A small wrapper script keeps the paths in one place. For example, in PowerShell:

```powershell
param([Parameter(Mandatory = $true)][string]$Prop, [string]$BlenderPath = $env:BLENDER_PATH)
$PropsRoot = Join-Path $PSScriptRoot '..\Props'
& poetry -C (Join-Path $PSScriptRoot '..\tools\propgen') run propgen build `
  --params (Join-Path $PropsRoot "$Prop.json") --out (Join-Path $PropsRoot $Prop) --blender $BlenderPath
exit $LASTEXITCODE
```

## The `game` section

propgen ignores the top-level `game` field, so a prop file can carry what the engine needs beside the geometry. A common use is the material for each slot:

```json
"game": {
  "material_instances": { "Planks": "MI_Wood", "Handles": "MI_RustyMetal" }
}
```

The game's import script reads it and fails when a slot has no material. Keep the slot names stable: they are the link between the prop file and the engine's materials.

## Importing into Unreal

What the FBX gives an Unreal static mesh import:

| FBX | Unreal |
|---|---|
| `<name>` in `<name>_LOD0.fbx` | The static mesh, LOD 0. |
| `UCX_<name>_NN` | Simple collision, one convex element each. Keep the import's collision option on, or Unreal drops `UCX_` meshes. |
| `<name>_LOD<n>.fbx` | Import as LOD n of the same mesh. Set a screen size per LOD. |
| Material slots | One slot per propgen slot, named after it. Assign the game's material by slot name. |
| Metres | Centimetres; sizes come out right without extra scale. |

A scripted import in Unreal's editor Python follows this order:

1. Read the prop file's `name` and `game` section (plain `json`, or propgen's reader with `src/` on `sys.path`).
2. Import `<name>_LOD0.fbx` as a static mesh with collision import on.
3. Import each further `<name>_LOD<n>.fbx` as LOD n.
4. Set each material slot from the `game` section; fail on a missing slot.
5. Check that the mesh has as many convex collision elements as the prop file has collision shapes.
6. Save.

Nanite can stay off for props this small; their LODs do the work.

## Placing multi-piece props

A builder's pieces are separate meshes with their own origins. Place them from the same sizes the files use. For the boom gate, the arm's pivot is at `(0, housing_size / 2 + 1.5 × arm_thickness, arm_height)` from the housing's origin, in propgen's frame; in Unreal, flip the sign of Y and multiply by 100. See [Builders](Builders#putting-the-pieces-together).

## Testing a game's props

Tests that read the game's own prop files belong in the game repository, not in propgen. Useful checks:

- every prop file reads with `create_prop_parameter_reader()` and is named after its file;
- every slot of the assembled mesh has exactly one material in the `game` section;
- every prop that should block has collision;
- triangle counts stay under the game's budget;
- the pieces of a multi-piece prop share their sizes.

propgen's own tests use only its `examples/` and test fixtures.

## Updating propgen

```bash
cd tools/propgen
git fetch
git checkout <tag or commit>
cd ../..
poetry -P tools/propgen install
```

Then rebuild the props, re-import them, check them in the engine, and commit the new submodule pointer together with the rebuilt FBX files. Release notes on GitHub list what changed between versions.
