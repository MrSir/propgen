# propgen

Builds low-poly props from a parameter file: boxes, cylinders, tubes along a path and extruded profiles, with box-projected UVs at 1 UV unit = 1 m, decimated LODs and `UCX_` collision. Exports FBX through headless Blender.

Agents: load the propgen skill in [`.claude/skills/propgen/SKILL.md`](.claude/skills/propgen/SKILL.md).

## Install
Python 3.14 and Poetry:

```
poetry install
```

Building meshes also needs Blender 5.0 or later. Pass its executable with `--blender` or set `BLENDER_PATH`.

## Commands
```
poetry run propgen report <prop.json>
poetry run propgen build --params <prop.json> --out <folder> [--blender <blender executable>]
```

- `report` prints vertex, triangle and slot counts, LOD estimates and bounds, without Blender.
- `build` writes `<name>_LOD0.fbx` (with `UCX_<name>_NN` collision) and one FBX per further LOD into `--out`.

Errors print `error: <message>` and exit with 1. Typer's own usage errors exit with 2. `build` otherwise returns Blender's exit code.

Example:

```
poetry run propgen report examples/example_crate.json
poetry run propgen build --params examples/example_crate.json --out build/ExampleCrate --blender /path/to/blender
```

The parameter file format is in the [skill](.claude/skills/propgen/SKILL.md#parameter-file).
