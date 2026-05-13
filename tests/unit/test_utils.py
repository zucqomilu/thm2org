import json
import pytest

from thm2org.utils import dump_json


@pytest.mark.unit
def test_dump_json_writes_file(tmp_path):
    data = {
        "name": "test",
        "value": 123
    }

    output = tmp_path / "test.json"

    dump_json(data, str(output))

    assert output.exists()

    with open(output, encoding="utf-8") as f:
        result = json.load(f)

    assert result == data
