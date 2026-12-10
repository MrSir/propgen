# Development

How to work on propgen itself: set up, check, test, and how CI, releases and this wiki are published. The design is on [Architecture](Architecture).

## Setup

```bash
git clone <propgen repository url> propgen
cd propgen
poetry install
```

This installs Typer and the `dev` group: `ruff`, `mypy`, `pytest`, `pytest-cov` and `pytest-mock`. Blender 5.0 or later is needed only for the Blender smoke tests and for trying `build`.

## Checks

```bash
poetry run ruff check
poetry run ruff format --check
poetry run mypy
```

| Tool | Configured in `pyproject.toml` |
|---|---|
| ruff | Python 3.11 target, 120-character lines, preview on. Rules `E`, `F`, `I`, `W`, `ARG`, `A`, `COM`, `C4`, `PIE`, `T20`, `PT`, ignoring `PT001` and `COM812`. `print` is allowed in `src/propgen/blender/`, and late imports in `blender/entry.py`. Covers `src/` and `tests/`. |
| mypy | Python 3.11, `disallow_untyped_defs`, `disallow_incomplete_defs`, `warn_unused_ignores`. Covers `src/` and `tests/`. `bpy`, `mathutils` and `numpy` have no stubs and are ignored. |

## Tests

```bash
poetry run pytest tests
```

On Windows, add `--basetemp <private folder>` if pytest can't use its default temp folder.

| Folder | What |
|---|---|
| `tests/unit/propgen/` | Unit tests. Mirrors `src/propgen/`: the tests for `services/primitives/tube.py` are in `tests/unit/propgen/services/primitives/test_tube.py`. Collaborators are mocked. The Blender adapters are tested here too, with a mock `bpy`. |
| `tests/integration/propgen/` | Integration tests, same mirror layout. Real readers, primitives and assembler on the example files; only the lowest level (such as `subprocess.run`) is mocked. |
| `tests/blender/` | The Blender smoke layer. Runs only inside Blender. |
| `tests/conftest.py` | Shared fixtures; also keeps `tests/blender` out of normal pytest runs. Check the `conftest.py` files from a test's folder up to `tests/` before adding a fixture. |
| `tests/constants.py` | Test-only constants, separate from production constants. |
| `tests/helpers.py` | Shared test helpers. |

### Blender smoke tests

A deliberately small layer: a headless build of the example crate and a re-import of the FBX files, checking object names, `UCX_` collision, material slots, triangle counts, sizes, UV spans and LODs. It fails on any `DeprecationWarning`, so propgen keeps to the Blender 5.0+ API.

Install pytest for Blender's own Python once, into a folder of your choice:

```bash
<blender python> -m pip install --target <folder> pytest
```

Then run:

```bash
<blender> -b --factory-startup --python-exit-code 1 --python tests/blender/run_blender_tests.py -- --site-packages <folder> [--basetemp <folder>] [--junitxml <file>]
```

Keep this layer small; new adapter behaviour is unit-tested with a mock `bpy` instead.

### Test rules

These come from `CLAUDE.md` and apply to every test:

- Tests are written in a different session from the code they test.
- All code that can be tested is tested.
- Tests use only this repository's fixtures (`examples/`, `tests/`), never a game's prop files.
- **Unit tests** mock the methods of collaborating classes. **Integration tests** mock only the lowest level.
- Plain pytest functions, no test classes and no `unittest`.
- Mock only with `mocker: pytest_mock.MockerFixture`, never with `monkeypatch`. Assign every `mocker.patch(...)` to a variable and assert on it. Use `mocker.MagicMock`, not `Mock` or `create_autospec`. Patch names where the module under test looks them up.
- Assertions are written `assert expected == actual`. Use `is` and `is not` for booleans and `None`. Compare floats with `pytest.approx`.
- Use `pytest.mark.parametrize` for cases that differ only in their inputs. Parametrized arguments come before fixtures and are type-hinted.
- Each test covers a single method.

Example:

```python
import pytest

from propgen.services.primitives.box import BoxPrimitive


@pytest.mark.parametrize(("size", "expected"), [((1.0, 1.0, 1.0), 12), ((2.0, 0.5, 0.1), 12)])
def test_shape_has_twelve_triangles(size: tuple[float, float, float], expected: int) -> None:
    assert expected == BoxPrimitive(size).shape().triangle_count
```

## Code rules

These come from `CLAUDE.md` and apply to production and test code alike:

- No comments or docstrings, and no file-name header comments.
- Early returns instead of deep nesting and `else`.
- Call short functions where they are needed instead of storing them in explanatory variables.
- Object-oriented, SOLID, one responsibility per method. Dependencies come in through constructors, and a `create_*` function wires the defaults.
- Every shared constant is defined once, in `src/propgen/constants.py` (generic values only). Numbers that describe one game's prop belong in that game's prop file.
- Every function is fully type-annotated.
- Import by full package path (`from propgen.services.mesh.mesh import Mesh`). Only `blender/entry.py` edits `sys.path`.
- `services/` never imports `bpy`, `mathutils` or `numpy`. Typer only in `cli/`. `blender/` modules import Blender only inside their `create_*` functions.
- Blender 5.0+ API only; no `Material.use_nodes`.
- Python 3.11 compatible: no `type X = …`, no PEP 695 generics.
- Geometry: metres, Z up, faces counter-clockwise from outside, UVs at 1 unit = 1 m with no per-prop scale, collision box and cylinder only.
- No game data and no paths into a game repository.

## Continuous integration

`.github/workflows/ci.yml` runs on pushes and pull requests to `main`, as five parallel jobs:

| Job | Command |
|---|---|
| `lint` | `poetry run ruff check` |
| `format` | `poetry run ruff format --check` |
| `typecheck` | `poetry run mypy` |
| `tests-unit` | `poetry run pytest ./tests/unit --cov=propgen …`, then upload coverage and test results to Codecov with the `unit` flag |
| `tests-integration` | `poetry run pytest ./tests/integration --cov=propgen …`, then upload with the `integration` flag |

Every job uses the composite action `.github/actions/setup-poetry`. It installs Python 3.14 and Poetry 2.3.3, restores `.venv` from a cache keyed on `poetry.lock` and `pyproject.toml`, and runs `poetry install` on a cache miss.

CI has no Blender, so the Blender smoke tests run locally only. Run them before a change to `src/propgen/blender/` reaches `main`.

`codecov.yml` sets coverage targets of 75 % for the `unit` flag and 65 % for the `integration` flag. The Codecov uploads need a `CODECOV_TOKEN` repository secret.

Two more workflows run on pushes to `main`:

- `release.yml` creates a GitHub release when the head commit message starts with `MAJOR`, `MINOR` or `PATCH`, bumping that part of the latest release tag (or of `0.0.0` when there is none), with generated notes.
- `wiki.yml` copies `wiki/` to the repository's GitHub wiki when `wiki/` or the workflow changes. It can also be started by hand (`workflow_dispatch`).

## Editing this wiki

The wiki's source is the `wiki/` folder of the repository. Edit the pages there, in the same change as the code they describe, and `wiki.yml` publishes them when the change reaches `main`. Edits made in GitHub's wiki editor are overwritten by the next publish.

- One Markdown file per page. The file name is the page name, with hyphens for spaces: `Parameter-Reference.md` is the page "Parameter Reference".
- Link between pages by page name, without `.md`: `[Builders](Builders)`, or `[Builders](Builders#boom_gate)` for a section.
- `_Sidebar.md` and `_Footer.md` are shown on every page. Add a new page to the sidebar.
- The GitHub wiki must have been created once (with any first page) before the workflow can push to it.

When you change the parameter format, a builder, an error message or a command, update the matching wiki page, the README and the skill in `.claude/skills/propgen/SKILL.md` together.

## Contributing

The maintainer handles version control. Changes reach games when the maintainer updates the submodule pointer in each game repository. See [Game Integration](Game-Integration#updating-propgen).
