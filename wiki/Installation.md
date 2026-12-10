# Installation

propgen is a Poetry-managed Python package with a pure-Python core. `propgen report` needs only Python. `propgen build` also needs Blender, which propgen starts in the background to make and export the meshes.

## Requirements

| Requirement | Version | Notes |
|---|---|---|
| Python | `>=3.14.10,<3.15` | Set in `pyproject.toml`. |
| Poetry | 2.x | CI uses 2.3.3. |
| Blender | 5.0 or later | Only for `propgen build`. propgen uses no API that was deprecated in 5.0. |
| OS | macOS, Linux, Windows | Anything that runs Python 3.14 and Blender. |

### Runtime Python packages

| Package | Why |
|---|---|
| `typer` | The command-line interface (`propgen` command). Used by `cli/` only. |

The core in `services/` uses only the standard library, so Blender's own Python can import it without installing anything.

### Development packages

Poetry installs these too, in the `dev` group: `ruff`, `mypy`, `pytest`, `pytest-cov`, `pytest-mock`. See [Development](Development).

## 1. Install Python 3.14 and Poetry

Install Python 3.14 any way you like, for example with [pyenv](https://github.com/pyenv/pyenv) or from python.org. Then install Poetry:

```bash
pipx install poetry
poetry --version
```

## 2. Install propgen

```bash
git clone <propgen repository url> propgen
cd propgen
poetry install
```

`poetry.toml` sets `virtualenvs.in-project = true`, so the environment is created in `./.venv`.

If Poetry picks the wrong interpreter, point it at Python 3.14 first:

```bash
poetry env use python3.14
poetry install
```

## 3. Install Blender

Install Blender 5.0 or later from blender.org, or your platform's package manager. propgen never opens Blender's window: it runs `blender -b --factory-startup`, so your Blender preferences and add-ons do not affect a build.

Tell propgen where Blender is, either per command with `--blender`, or once with an environment variable:

```bash
# macOS / Linux
export BLENDER_PATH=/Applications/Blender.app/Contents/MacOS/Blender

# Windows PowerShell
$env:BLENDER_PATH = 'C:\Program Files\Blender Foundation\Blender 5.0\blender.exe'
```

`--blender` wins over `BLENDER_PATH` when both are set.

## 4. Check that it works

`report` reads a prop file and prints its counts. It takes under a second and needs no Blender:

```bash
poetry run propgen report examples/example_crate.json
```

```
ExampleCrate: 78 vertices, 84 triangles
  slot Planks: 24 triangles
  slot Handles: 60 triangles
  LOD0: ratio 1.00, about 84 triangles
  LOD1: ratio 0.50, about 42 triangles
  bounds 1.320 x 0.800 x 0.900 m
  collision shapes: 1
```

Then build it. Blender starts, builds and exits in a few seconds:

```bash
poetry run propgen build --params examples/example_crate.json --out build/ExampleCrate
```

The last lines of Blender's output are:

```
wrote …/build/ExampleCrate/ExampleCrate_LOD0.fbx
wrote …/build/ExampleCrate/ExampleCrate_LOD1.fbx
```

Continue with the [Quick Start](Quick-Start).

## Running from another folder

From a game repository that holds propgen as a submodule, run it through `poetry -P`:

```bash
poetry -P tools/propgen install
poetry -P tools/propgen run propgen report path/to/Props/MyProp.json
```

`-P` (`--project`, Poetry 2.0+) uses propgen's environment without changing your current directory, so relative paths are resolved against the folder you are in. See [Game Integration](Game-Integration).

## Running inside Blender's or Unreal's Python

The code in `src/propgen/services/` and `src/propgen/blender/` stays Python 3.11 compatible, because Blender runs it with its bundled Python. `blender/entry.py` adds `src/` to `sys.path` itself, so Blender needs no packages installed. An engine-side script can import `services/` the same way, for example to read a prop file's slot names; see the [Python API](Python-API).
