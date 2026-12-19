# Python API

Everything the CLI does is available from Python, without Typer. Import by full package path. The services use only the standard library, so this works in propgen's Poetry environment, in Blender's Python and in Unreal's Python (3.11 or later) once `src/` is on `sys.path`.

## Read a prop file

```python
from propgen.services.params.prop_parameter_reader import create_prop_parameter_reader

parameters = create_prop_parameter_reader().read_file("examples/example_crate.json")
parameters.name          # 'ExampleCrate'
parameters.lod_ratios    # (1.0, 0.5)
len(parameters.parts)    # 4
```

`read(data)` takes an already-parsed JSON value instead of a path. Both raise `PropParameterError` (from `propgen.services.params.field_reader`) with `field_path` set to the failing field, for example `parts[1].radius`.

`create_prop_parameter_reader()` wires the reader with the builders. To use a reader with other builders, construct it yourself: `PropParameterReader(BuilderReader(...))`.

### The parameter types

All in `propgen.services.params.prop_parameters`, frozen dataclasses:

| Type | Fields |
|---|---|
| `PropParameters` | `name`, `lod_ratios`, `parts`, `collision` |
| `PartParameters` | `primitive`, `placement`, `slot`, `fit_uv`, `turn_uv` (both default `False`; only builders set `turn_uv`) |
| `CollisionParameters` | `primitive`, `placement` |
| `PropShapes` | `parts`, `collision`, what a builder returns |
| `BoxSpec` | `size` |
| `CylinderSpec` | `radius`, `height`, `segments` |
| `TubeSpec` | `path`, `radius`, `segments`, `capped` |
| `ExtrusionSpec` | `profile`, `depth` |

`Placement` (`propgen.services.geometry.placement`) has `origin`, `rotation_degrees` and `apply(point)`.

## Build parameters in code

You can skip the JSON:

```python
from propgen.services.geometry.placement import Placement
from propgen.services.params.prop_parameters import BoxSpec, PartParameters, PropParameters

parameters = PropParameters(
    name="Plinth",
    lod_ratios=(1.0,),
    parts=(PartParameters(BoxSpec((1.0, 1.0, 0.3)), Placement(origin=(0.0, 0.0, 0.15)), "Stone"),),
    collision=(),
)
```

No checks run on parameters made this way; the reader is where data is validated.

## Assemble the mesh

```python
from propgen.services.assembly.prop_assembler import create_prop_assembler

assembler = create_prop_assembler()
mesh = assembler.mesh(parameters)
mesh.triangle_count       # 84
mesh.slots                # ('Planks', 'Handles')
mesh.vertices[0]          # (x, y, z) in metres
mesh.faces[0]             # vertex indices, counter-clockwise from outside
mesh.face_slots[0]        # index into mesh.slots
mesh.face_uvs[0]          # one (u, v) per face corner
mesh.smooth[0]            # smooth flag

hulls = assembler.collision(parameters)   # tuple of placed Shape, one per collision entry
```

`Shape` (`propgen.services.mesh.shape`) has `positions`, `faces`, `smooth`, `triangle_count`, `placed(placement)` and `face_points(index)`.

## Run a builder directly

```python
from propgen.services.builders.boom_gate_builder import BoomGateBuilder
from propgen.services.builders.boom_gate_parameters import BoomGateParameters

shapes = BoomGateBuilder(
    BoomGateParameters(
        piece="arm", arm_length=6.0, arm_height=1.0, arm_thickness=0.1, band_length=0.5,
        housing_size=0.4, rest_post_size=0.16, footing_height=0.15,
    )
).build()
len(shapes.parts)        # 12 bands
```

`BoomGateParameters` also gives the derived values `band_count`, `hinge_offset` (the pivot's Y in the housing's space), `hub_radius`, `cabinet_top` and `arm_underside`. Use `hinge_offset` to place the arm in a level from the same sizes.

## Lay a fence run

```python
from propgen.services.layout.run_layout import RunLayout

run = RunLayout(2.5, 0.775, 3, lambda x, y: 0.1 * x).layout(((0.0, 0.0), (10.0, 0.0)))
len(run.posts), len(run.spans)    # (5, 4)
```

The arguments are the span length, the pivot height (the mean of `rail_heights`), the number of span variants and the ground height at `(x, y)`. See [Builders](Builders#laying-a-run) for the transforms. Bad input raises `PropParameterError`.

## Print a report

```python
from propgen.services.review.prop_report import create_prop_report

print(create_prop_report().format(parameters))
```

## Build FBX files

Building needs Blender. From Python outside Blender, run the CLI's launcher:

```python
from pathlib import Path
from propgen.services.build.blender_launcher import create_blender_launcher
from propgen.services.build.build_request import BuildRequestValidator

request = BuildRequestValidator().validate(Path("examples/example_crate.json"), Path("build/ExampleCrate"))
exit_code = create_blender_launcher().launch(Path("/path/to/blender"), request)
```

Inside a running Blender, call the command directly:

```python
from propgen.blender.build_prop_command import create_build_prop_command

written = create_build_prop_command().run(request)   # list of FBX paths
```

It resets the scene to an empty factory scene first, so do not run it in a Blender session whose scene you want to keep.
