import pytest
import importlib
import thm2org.config as config

from pathlib import Path
from thm2org.config import STORAGE_STATE

@pytest.mark.unit
def test_config_defaults(monkeypatch):
    monkeypatch.delenv("HEADLESS", raising=False)
    monkeypatch.delenv("OUTPUT_DIR", raising=False)

    importlib.reload(config)

    assert config.HEADLESS is True
    assert config.OUTPUT_DIR == "output/"


def test_storage_state_is_in_user_config_dir():
    assert STORAGE_STATE.parent == Path.home() / ".config" / "thm2org"
    assert STORAGE_STATE.name == "storage_state.json"
