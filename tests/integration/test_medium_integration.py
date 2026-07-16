import pytest
from unittest.mock import patch

from medium.publisher import publish


@pytest.mark.integration
@patch("medium.publisher.wait_for_user")
@patch("medium.publisher.press_enter")
@patch("medium.publisher.ctrl_alt")
@patch("medium.publisher.paste")
def test_publish_integration(mock_paste, mock_ctrl_alt, mock_press_enter, mock_wait_for_user, tmp_path):
    markdown = tmp_path / "article.md"

    markdown.write_text(
        "# My Title\n\n"
        "This is a paragraph.\n\n"
        "## Enumeration\n\n"
        "Another paragraph.\n"
        "> This is a quote.\n",
        encoding="utf-8",
    )

    operations = []

    mock_paste.side_effect = lambda text: operations.append(("paste", text))

    mock_ctrl_alt.side_effect = lambda number: operations.append(("heading", number))

    mock_press_enter.side_effect = lambda: operations.append(("enter",))

    publish(str(markdown))

    mock_wait_for_user.assert_called_once()

    assert operations == [
        ("paste", "My Title"),
        ("heading", "1"),
        ("enter",),

        ("paste", "This is a paragraph."),
        ("enter",),

        ("paste", "Enumeration"),
        ("heading", "2"),
        ("enter",),

        ("paste", "Another paragraph."),
        ("enter",),

        ("paste", "This is a quote."),
        ("heading", "5"),
        ("enter",),
    ]
