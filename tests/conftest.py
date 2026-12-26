from pathlib import Path

import custom_components
import pytest

custom_components.__path__ = [str(Path(__file__).parents[1] / "custom_components")]


@pytest.fixture(autouse=True)
def _enable(enable_custom_integrations):
    yield


@pytest.fixture
def mock_bluetooth_adapters():
    """Sem Bluetooth nos testes."""
    yield
