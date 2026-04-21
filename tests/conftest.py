import json
from pathlib import Path
import pytest


@pytest.fixture
def load_fixture():
    def _load(name: str):
        path = Path(__file__).parent / "fixtures" / name
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return _load
