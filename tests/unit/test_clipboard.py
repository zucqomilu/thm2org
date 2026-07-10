import pytest
from unittest.mock import patch

from medium.clipboard import paste


@pytest.mark.unit
@patch("medium.clipboard.ctrl_v")
@patch("pyperclip.copy")
def test_paste(
    mock_copy,
    mock_ctrl_v,
):
    paste("Hello")

    mock_copy.assert_called_once_with("Hello")
    mock_ctrl_v.assert_called_once()
