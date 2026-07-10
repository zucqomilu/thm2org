import pytest
from unittest.mock import patch

from medium.keyboard import wait_for_user


@pytest.mark.unit
@patch("medium.keyboard.sleep")
def test_wait_for_user(mock_sleep):
    wait_for_user(3)

    mock_sleep.assert_called_once_with(3)
