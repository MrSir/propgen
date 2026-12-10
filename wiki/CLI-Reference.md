# CLI Reference

propgen has two commands. Run them in propgen's Poetry environment:

```bash
poetry run propgen <command> [arguments]          # from the propgen folder
poetry -P <propgen folder> run propgen <command>  # from any other folder
```

`poetry run propgen --help` and `poetry run propgen <command> --help` print the same options as below.

## `report`

```
propgen report <params>
```

Reads one prop file, assembles the render mesh in Python and prints a summary. It needs no Blender and runs in well under a second.

| Argument | Meaning |
|---|---|
| `params` | The prop parameter JSON file. Required. |

Output:

```
ExampleCrate: 78 vertices, 84 triangles
  slot Planks: 24 triangles
  slot Handles: 60 triangles
  LOD0: ratio 1.00, about 84 triangles
  LOD1: ratio 0.50, about 42 triangles
  bounds 1.320 x 0.800 x 0.900 m
  collision shapes: 1
```

| Line | Meaning |
|---|---|
| `<name>: V vertices, T triangles` | The LOD0 render mesh. Vertices are counted per part, as the FBX will hold them. Triangles count every polygon of n corners as n − 2. |
| `slot <slot>: N triangles` | Triangles per material slot, in slot order. Slot order is the order each slot first appears in the parts. |
| `LOD<n>: ratio R, about N triangles` | One line per `lod_ratios` entry. The count is the LOD0 count × R, rounded. Blender's Decimate result differs by a few triangles. |
| `bounds X x Y x Z m` | The size of the render mesh's bounding box in metres. Collision is not included. |
| `collision shapes: N` | How many `UCX_` meshes the build will write. |

Use `report` to check a new file, to keep a prop under a triangle budget, and to read the size of a builder's output.

## `build`

```
propgen build --params <file> --out <folder> [--blender <exe>]
```

Checks the arguments and the prop file, then starts Blender in the background to build and export the FBX files.

| Option | Meaning |
|---|---|
| `--params` | The prop parameter JSON file. Required. Must exist. |
| `--out` | The folder for the FBX files. Required. Created if it does not exist; it must not be a file. |
| `--blender` | The Blender executable. Falls back to the `BLENDER_PATH` environment variable. |

The command Blender runs is:

```
<blender> -b --factory-startup --python-exit-code 1 --python <propgen>/src/propgen/blender/entry.py -- --params <file> --out <folder>
```

`-b` runs Blender with no window, `--factory-startup` ignores your preferences and add-ons, and `--python-exit-code 1` makes a Python error in the build script end Blender with exit code 1.

Files written, for a prop named `Crate` with `lod_ratios` `[1.0, 0.5]`:

```
<out>/Crate_LOD0.fbx    mesh "Crate" + UCX_Crate_00, UCX_Crate_01, …
<out>/Crate_LOD1.fbx    mesh "Crate_LOD1"
```

Existing files with the same names are overwritten. Other files in the folder are left alone, so when you remove a LOD ratio, delete its old FBX yourself. See [Output Files](Output-Files).

Blender prints its own log, ending with one `wrote <path>` line per file.

## Exit codes

| Code | When |
|---|---|
| 0 | Success. |
| 1 | An expected error: a bad prop file, a missing file, no Blender, or Blender failed. The message is printed as `error: <message>` on stderr. For `build`, a non-zero code from Blender is passed through. |
| 2 | Typer's usage errors, such as a missing option. A usage box is printed. |

Prop file errors start with the field's path, for example `error: parts[2].radius: 0.0 is outside [0.001, 1000.0]`. See [Troubleshooting](Troubleshooting).

## Environment variables

| Variable | Used by | Meaning |
|---|---|---|
| `BLENDER_PATH` | `build` | The Blender executable when `--blender` is not given. |
