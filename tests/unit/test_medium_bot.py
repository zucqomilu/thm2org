from unittest.mock import patch

from medium.constants import H1, H2, PARAGRAPH
from medium.medium_bot import format_heading, publish


@patch("medium.medium_bot.delete_chars")
@patch("medium.medium_bot.press_home")
@patch("medium.medium_bot.ctrl_alt")
def test_format_h1(mock_ctrl_alt, mock_press_home, mock_delete_chars):
    block = {
        "type": H1,
        "content": "Title",
    }

    format_heading(block)

    mock_ctrl_alt.assert_called_once_with("1")
    mock_press_home.assert_called_once()
    mock_delete_chars.assert_called_once_with(2)


@patch("medium.medium_bot.delete_chars")
@patch("medium.medium_bot.press_home")
@patch("medium.medium_bot.ctrl_alt")
def test_format_h2(mock_ctrl_alt, mock_press_home, mock_delete_chars):
    block = {
        "type": H2,
        "content": "Enumeration",
    }

    format_heading(block)

    mock_ctrl_alt.assert_called_once_with("2")
    mock_press_home.assert_called_once()
    mock_delete_chars.assert_called_once_with(3)


@patch("medium.medium_bot.delete_chars")
@patch("medium.medium_bot.press_home")
@patch("medium.medium_bot.ctrl_alt")
def test_format_paragraph(mock_ctrl_alt, mock_press_home, mock_delete_chars):
    block = {
        "type": PARAGRAPH,
        "content": "Hello",
    }

    format_heading(block)

    mock_ctrl_alt.assert_not_called()
    mock_press_home.assert_not_called()
    mock_delete_chars.assert_not_called()


@patch("medium.medium_bot.press_down")
@patch("medium.medium_bot.wait_for_user")
@patch("medium.medium_bot.format_heading")
@patch("pathlib.Path.read_text")
def test_publish(mock_read_text, mock_format_heading, mock_wait, mock_press_down):
    mock_read_text.return_value = """# Title
Paragraph
## Heading
"""

    publish("article.md")

    mock_wait.assert_called_once()

    assert mock_format_heading.call_count == 3

    assert mock_press_down.call_count == 3


@patch("medium.medium_bot.delete_chars")
@patch("medium.medium_bot.press_home")
@patch("medium.medium_bot.ctrl_alt")
def test_format_heading_unknown_type(
    mock_ctrl_alt,
    mock_press_home,
    mock_delete_chars,
):
    format_heading(
        {
            "type": "unknown",
            "content": "",
        }
    )

    mock_ctrl_alt.assert_not_called()
    mock_press_home.assert_not_called()
    mock_delete_chars.assert_not_called()
