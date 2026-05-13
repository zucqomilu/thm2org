import pytest
import importlib
import thm2org.config as config


@pytest.mark.unit
def test_config_defaults(monkeypatch):
    monkeypatch.delenv("HEADLESS", raising=False)
    monkeypatch.delenv("OUTPUT_DIR", raising=False)

    importlib.reload(config)

    assert config.HEADLESS is True
    assert config.OUTPUT_DIR == "output/"
