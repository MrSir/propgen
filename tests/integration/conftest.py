from pathlib import Path

import pytest

from tests.constants import EXAMPLE_CRATE_FILE_NAME, EXAMPLES_FOLDER


@pytest.fixture
def example_crate_path() -> Path:
    return Path(__file__).resolve().parents[2] / EXAMPLES_FOLDER / EXAMPLE_CRATE_FILE_NAME
