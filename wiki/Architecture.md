# Architecture

How propgen's code is laid out and why. How to work on it is on [Development](Development); the build's steps are on [How It Works](How-It-Works).

## Principles

- **Generic tool, no game data.** propgen knows primitives, builders and FBX. Every number that describes one game's prop is in that game's prop file. Every path arrives as an argument.
- **Pure core, thin adapters.** All rules live in `services/`, plain Python with no `bpy`, `mathutils` or `numpy`. The CLI and the Blender modules only translate between the outside world and the core.
- **Validate where data enters.** The parameter reader checks every field once; everything after it trusts the frozen dataclasses it returns.
- **Complete objects.** Collaborators come in through constructors. A `create_*` function next to each class wires the defaults. No setters, no globals.
- **Python 3.11 compatible.** Blender runs the same core with its bundled Python.

## Layout

```
src/propgen/
  constants.py                 every shared constant, defined once (generic values only)
  cli/
    app.py                     Typer CLI: build, report
  services/
    geometry/
      vector_math.py           Vector2/Vector3 helpers, polygon_normal, signed_area, DegenerateVectorError
      placement.py             Placement: origin + XYZ Euler rotation
    mesh/
      shape.py                 Shape: positions, faces, smooth flags; placed()
      mesh.py                  Mesh (the assembled prop) and MeshAccumulator
    primitives/
      box.py, cylinder.py, tube.py, tube_path.py, extrusion.py, ring.py
      primitive_factory.py     spec → Shape
    uv/
      box_projector.py         per-face box projection at UV_METRES_PER_UNIT
    params/
      field_reader.py          FieldReader (typed, path-aware JSON access), PropParameterError
      prop_parameters.py       frozen dataclasses: PropParameters, PartParameters, specs, PropShapes
      prop_parameter_reader.py PropParameterReader, create_prop_parameter_reader
    builders/
      builder_reader.py        BuilderReader: dispatches on builder.type
      boom_gate_parameters.py  BoomGateParameters and its derived sizes
      boom_gate_parameter_reader.py  reads and checks boom_gate fields
      boom_gate_builder.py     BoomGateBuilder: parameters → PropShapes
      sign_parameters.py       SignParameters
      sign_parameter_reader.py reads and checks sign fields
      sign_builder.py          SignBuilder: parameters → PropShapes
      fence_parameters.py      FenceParameters
      fence_parameter_reader.py  reads and checks fence fields
      fence_builder.py         FenceBuilder: parameters → PropShapes
    layout/
      run_layout.py            RunLayout: polyline and ground height → post and span transforms
    assembly/
      prop_assembler.py        PropParameters → Mesh, collision Shapes
    review/
      prop_report.py           the report text
    build/
      build_request.py         BuildRequest, BuildRequestValidator
      blender_launcher.py      BlenderLauncher: the Blender command line
  blender/
    entry.py                   the script Blender runs; sets sys.path, parses args, prints errors
    build_prop_command.py      BuildPropCommand: read → assemble → objects → LODs → export
    scene_reset.py             empty factory scene
    material_slots.py          one shared material per slot name
    mesh_object_builder.py     Mesh / Shape → Blender objects, UVs, smooth flags
    lod_maker.py               Decimate into a new mesh, modifier removed after
    fbx_exporter.py            select and export one FBX
examples/                      generic sample prop files
tests/                         unit, integration and Blender smoke tests
wiki/                          this wiki's source
```

## Data flow

```
JSON ──FieldReader──► PropParameterReader ──► PropParameters
                             │                     │
                       BuilderReader          PropAssembler ── PrimitiveFactory ── Shape ── Placement
                     (builder → PropShapes)        │                                   BoxProjector
                                                   ▼
                                                  Mesh ──► PropReport (CLI report)
                                                   │
                                                   └──► BuildPropCommand (inside Blender) ──► FBX
```

## Key types

| Type | Module | Role |
|---|---|---|
| `FieldReader` | `services/params/field_reader.py` | Wraps one JSON value and its path. Typed getters (`number`, `integer`, `vector`, `items`, `child`, …) check type, range and finiteness, and raise `PropParameterError` with the full field path. |
| `PropParameterReader` | `services/params/prop_parameter_reader.py` | The only place prop files are validated. Takes a `BuilderReader`. |
| `PropParameters` and specs | `services/params/prop_parameters.py` | Frozen, validated input for everything after the reader. |
| `Shape` | `services/mesh/shape.py` | One primitive's geometry; `placed()` returns a moved copy. |
| `Mesh` | `services/mesh/mesh.py` | The whole render mesh with per-face slots, UVs and smooth flags. |
| `PropAssembler` | `services/assembly/prop_assembler.py` | Parameters → `Mesh` and collision shapes. |
| `BuildPropCommand` | `blender/build_prop_command.py` | The Blender side of a build. |

## Builders

A builder turns a few sizes into the same `PropShapes` (parts and collision) a hand-written file would list, using only the existing primitives. Everything downstream of the reader is unchanged by builders.

- `BuilderReader.read(fields)` reads `builder.type` and dispatches. It is the only place that knows the builder types.
- Each builder has a parameters dataclass (with any derived sizes as properties), a reader that validates its fields with paths like `builder.arm_height`, and a builder class constructed with its parameters, whose `build()` returns `PropShapes`.
- Proportions that are not fields (`BOOM_GATE_*`) are generic constants in `constants.py`.

This keeps builders out of the CLI, the assembler and the Blender adapter, and lets a game describe a family of props by a few sizes without propgen holding the game's numbers.

## The Blender boundary

`services/` never imports Blender. `blender/` modules take `bpy` through their constructors and import it only inside their `create_*` functions, so every module imports outside Blender and is unit-tested with a mock `bpy`. `entry.py` is the only file that edits `sys.path`, because Blender's Python cannot see the Poetry environment.

`propgen build` reads the prop file in the Poetry environment first, so errors appear before Blender starts, then reads it again inside Blender. Both runs use the same code, so they always agree.

## Constants

`src/propgen/constants.py` holds every shared constant: format version, field names, limits, primitive and builder names, slot names of builders, generic proportions, file and object name patterns, and Blender arguments. Values that describe a specific prop never go there.
