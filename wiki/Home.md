# propgen

propgen builds low-poly props for a real-time game from one JSON parameter file per prop, and exports them as FBX through headless Blender. One build produces:

- **A render mesh** made of simple parts: boxes, cylinders, tubes along a path and extruded profiles, each placed and rotated in the prop's own space.
- **Box-projected UVs** in world space at 1 UV unit = 1 m, so every prop shares one texel density and a tileable material looks the same size on all of them. No hand UV work.
- **Material slots**, one per slot name used by the parts. The engine maps each slot name to its own material.
- **Decimated LODs**: one FBX per extra LOD ratio, made with Blender's Decimate modifier.
- **Convex collision**: boxes and cylinders exported as `UCX_<name>_NN` meshes, the naming Unreal and other engines read as custom collision.
- **Builders** for props that are easier to describe by a few sizes than by a list of parts. For example, the `boom_gate` builder makes a barrier housing with a counterweight, a striped arm with its pivot at the origin, and a rest post; the `fence` builder makes the posts and spans that `RunLayout` places along a line.

```
<Prop>.json  ──►  propgen report  ──►  counts, bounds, LOD estimates (no Blender)
  parts or          │
  builder,          └► propgen build ──►  <Prop>_LOD0.fbx  (mesh + UCX_<Prop>_NN)
  collision,           (headless          <Prop>_LOD1.fbx …
  LOD ratios            Blender)
```

propgen is a generic tool. A game includes it as a git submodule and keeps its own prop files in the game repository. propgen never stores game data and never refers to a path inside a game repository. Every path is passed in as an argument.

## Where to start

| If you want to… | Read |
|---|---|
| Install propgen and Blender | [Installation](Installation) |
| Build your first prop in five minutes | [Quick Start](Quick-Start) |
| Look up a command or an option | [CLI Reference](CLI-Reference) |
| Understand the parameter file's conventions and sections | [Parameter File](Parameter-File) |
| Look up every field and limit | [Parameter Reference](Parameter-Reference) |
| See what each primitive's shape looks like | [Primitives](Primitives) |
| Build a prop from a few sizes instead of a list of parts | [Builders](Builders) |
| Make a common change, such as adding a LOD or a handle | [Prop Recipes](Prop-Recipes) |
| Understand what happens during a build | [How It Works](How-It-Works) |
| See how UVs are made and why there is no per-prop UV scale | [UVs and Texel Density](UVs-and-Texel-Density) |
| Understand LODs and collision | [LODs and Collision](LODs-and-Collision) |
| Know what is inside the FBX files | [Output Files](Output-Files) |
| Call propgen from Python | [Python API](Python-API) |
| Wire propgen into a game repository | [Game Integration](Game-Integration) |
| Fix an error message | [Troubleshooting](Troubleshooting) |
| Work on propgen itself | [Architecture](Architecture), [Development](Development) |

## Commands at a glance

```bash
# Check a prop file: counts per slot, LOD estimates, bounds, collision count
poetry run propgen report examples/example_crate.json

# Build it into FBX files through headless Blender
poetry run propgen build --params examples/example_crate.json --out build/ExampleCrate --blender /path/to/blender
```

## Dependencies at a glance

| Dependency | Needed for | Version |
|---|---|---|
| Python | Everything | 3.14 (`>=3.14.10,<3.15`) |
| Poetry | Installing and running propgen | 2.x |
| Typer | The command-line interface | `^0.29.3` (installed by Poetry) |
| Blender | `propgen build` only | 5.0 or later |

The core has no third-party runtime dependencies. The code stays Python 3.11 compatible, because Blender runs it with its own bundled Python.
