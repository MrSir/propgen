# propgen — agent instructions

propgen builds low-poly props (boxes, cylinders, tubes along a path, extruded profiles) with box-projected UVs from a prop parameter file, and exports them with decimated LODs and `UCX_` collision as FBX through headless Blender. It needs Blender 5.0 or later.

It is a generic tool. A game uses it as a git submodule at `tools/propgen` and keeps its own prop parameter files in the game repo. Game data never goes in this repo, and nothing here may point at a path inside a game repo; paths always arrive as arguments.

## Never change git state
Do not run any git command that changes the repository, the index, or the working tree (stage, commit, branch, checkout, merge, rebase, push, pull, fetch, stash, reset, restore, clean, tag). Read-only commands (`git status`, `git diff`, `git log`, `git show`, `git blame`) are allowed. The developer handles version control, then updates the submodule pointer in the game repo.

## Layout
```
src/propgen/
  cli/app.py          Typer CLI, a thin adapter (build, report)
  constants.py        every shared constant, defined once
  services/<name>/    pure-Python core, grouped by domain
  blender/            Blender adapters; entry.py is the script Blender runs
examples/             generic sample prop files
wiki/                 the GitHub wiki's source, published by .github/workflows/wiki.yml
.github/              CI (ci.yml), release.yml, wiki.yml and the setup-poetry action
tests/
  constants.py          test-only constants
  conftest.py           keeps tests/blender out of normal pytest runs
  unit/propgen/         mirrors src/propgen/
  integration/propgen/  mirrors src/propgen/
  blender/              headless-Blender smoke tests and their runner
```
- Import by full package path (`from propgen.services.<name>.<module> import ...`). Only `blender/entry.py` edits `sys.path`, because Blender's bundled Python cannot see the Poetry environment.
- `services/` never imports `bpy`, `mathutils` or `numpy`.
- A `blender/` adapter takes `bpy`, `mathutils.Vector`, `numpy`, `tempfile` and its collaborators through its constructor, typed `Any` where the module has no stubs. Only its `create_*` factory imports the real Blender modules, inside the function, so every `propgen.blender` module imports without Blender.
- Use only Blender 5.0+ API. Do not use `Material.use_nodes` (deprecated in 5.0, removed in 6.0); a material always has a `node_tree`.
- `propgen build` runs in the Poetry environment, checks its arguments, then starts Blender with `blender/entry.py`. `--blender` falls back to `BLENDER_PATH`; a missing or unstartable Blender raises `BlenderLaunchError`, printed as `error: ...` with exit code 1.

## Geometry rules
- Units are metres, Z up. Every face winds counter-clockwise seen from outside, so its normal points out.
- UVs are box-projected in world space after a part is placed, at `UV_METRES_PER_UNIT` (1 UV unit = 1 m), so every prop shares one texel density. Never add per-prop UV scales. The one exception is a part with `fit_uv`, which `FitProjector` maps onto 0–1 over its own bounds (X to U, Z to V, +Y-facing faces mirrored) for a face that shows one image, such as a sign board. A part a builder marks `turn_uv` keeps the box projection, turned a quarter turn so V runs along a part lying along X.
- Collision shapes are convex, exported as `UCX_<Name>_NN`. A parameter file may only write box and cylinder; a builder may also emit a convex mesh (`MeshSpec`), as `boulder` does.
## Python versions
- The Poetry environment is Python 3.14 (`>=3.14.10,<3.15`), managed with Poetry.
- `services/` and `blender/` also run inside Blender's and Unreal's bundled Pythons (3.11 in Blender 5.0 and in Unreal), so all code stays Python 3.11 compatible: no `type X = ...` statements and no PEP 695 generics. ruff and mypy target 3.11.
- The core has no third-party runtime dependencies. Typer is used only by `cli/`.

## Code rules
- Never add comments or docstrings. Never put a comment naming the file or module at the top of a file.
- Use early returns instead of deep nesting and `else`.
- If a function call is short, call it where it is needed instead of storing it in an explanatory variable.
- Object-oriented design, SOLID. Every method has a single responsibility. Pass dependencies in through constructors; a `create_*` factory function wires the defaults.
- Define each constant once, in `src/propgen/constants.py`, holding only generic values. Numbers that describe one game's prop go in that game's prop parameter file. Test constants go in the tests' own constants module, separate from production constants.
- Every function is fully type-annotated; `poetry run mypy src tests` passes.
- `poetry run ruff check` and `poetry run ruff format --check` pass.
- These rules apply to test code too.

## Test rules
- Never write tests in the same session as the code they test.
- All code that can be tested is tested.
- Everything is tested with pytest in the Poetry environment: `poetry run pytest tests`. On Windows, add `--basetemp` pointing at a private folder if pytest cannot use its default temp folder.
- `blender/` adapters are unit-tested like the core: pass a `mocker.MagicMock` for `bpy` (and `Vector`, `numpy`, `tempfile`, collaborators) to the constructor. No test in `tests/unit` or `tests/integration` needs Blender.
- `tests/blender/` is a deliberate smoke layer of headless-Blender tests: an end-to-end build of an example prop and its FBX output (collision and material slots). They run only inside Blender, through `tests/blender/run_blender_tests.py`, and fail on any `DeprecationWarning`. `tests/conftest.py` keeps them out of `poetry run pytest tests`. Keep the layer small: do not add new adapter coverage there.
- Run the smoke layer with `<blender> -b --factory-startup --python-exit-code 1 --python tests/blender/run_blender_tests.py -- --site-packages <folder> [--basetemp <folder>] [--junitxml <file>]`, where `<folder>` holds pytest installed for Blender's Python (`<blender python> -m pip install --target <folder> pytest`).
- Tests use only this repo's fixtures (`examples/`, `tests/` fixtures), never a game's data.
- The `tests/unit` and `tests/integration` trees mirror `src/propgen`. 
  - **Unit tests** mock everything outside the method or function under test: every function, class and method it calls from another module, whether slow or fast. Only plain data stays real (constants, dataclasses that hold values, NumPy, `tmp_path` files). A module with many collaborators has one fixture that patches all of them. A unit test that takes over 1 s has something unmocked. It never builds a prop.
  - **Integration tests** mock only the lowest level. An expensive result is built once per run, in a session-scoped `conftest.py` fixture that every test shares.
- Write plain pytest functions. Do not use test classes or `unittest`. Mock only with `mocker: pytest_mock.MockerFixture`, never with `monkeypatch`. Assign every `mocker.patch(...)` to a variable and assert on it. Use `mocker.MagicMock`, not `Mock` or `create_autospec`. For properties, use `mocker.patch("full.path.Class.prop", new_callable=mocker.PropertyMock)`. Patch names where the module under test looks them up.
- Before writing new fixtures, check the `conftest.py` files from the test's directory up to `tests/` and reuse what is there.
- Write assertions as `assert expected == actual`. Use `is`/`is not` for booleans and `None`. Use `assert_called_once()` when the call has no arguments.
- Use `pytest.mark.parametrize` for cases that differ only in their inputs. Only the values that change go in the parametrize list. Parametrized arguments come before fixtures and must be type-hinted.
- Each test covers a single method.