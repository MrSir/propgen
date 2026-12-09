from unittest.mock import MagicMock

import pytest
import pytest_mock


@pytest.fixture
def bpy(mocker: pytest_mock.MockerFixture) -> MagicMock:
    return mocker.MagicMock()
