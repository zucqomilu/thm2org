import pytest
from unittest.mock import patch

from medium.publisher import publish
from medium.constants import IMAGE


@pytest.mark.integration
@patch("medium.publisher.insert_image")
@patch("medium.publisher.type_numbered_item")
@patch("medium.publisher.type_bullet")
@patch("medium.publisher.press_backspace")
@patch("medium.publisher.press_home")
@patch("medium.publisher.press_right")
@patch("medium.publisher.shift_right")
@patch("medium.publisher.press_end")
@patch("medium.publisher.wait_for_user")
@patch("medium.publisher.press_enter")
@patch("medium.publisher.ctrl_alt")
@patch("medium.publisher.paste")
def test_publish_integration(mock_paste, mock_ctrl_alt, mock_press_enter, mock_wait_for_user, mock_press_end, mock_shift_right,
                             mock_press_right, mock_press_home, mock_press_backspace, mock_type_bullet, mock_type_numbered_item, mock_insert_image, tmp_path):
    _ = mock_press_end, mock_shift_right, mock_press_right, mock_press_home
    markdown = tmp_path / "article.md"

    markdown.write_text(
        "# My Title\n\n"
        "This is a paragraph.\n\n"
        "## Enumeration\n\n"
        "Another paragraph.\n"
        "> This is a quote.\n"
        "- First unordered item\n"
        "- Second unordered item\n"
        "\n"
        "1. First numbered item\n"
        "2. Second numbered item\n"
        '![Hero alt](assets/hero.png "Hero caption")\n\n'
        "Paragraph after image.\n",
        encoding="utf-8",
    )

    operations = []

    mock_paste.side_effect = lambda text: operations.append(("paste", text))
    mock_ctrl_alt.side_effect = lambda number: operations.append(("heading", number))
    mock_press_enter.side_effect = lambda: operations.append(("enter",))
    mock_type_bullet.side_effect = lambda: operations.append(("bullet",))
    mock_press_backspace.side_effect = lambda: operations.append(("backspace",))
    mock_type_numbered_item.side_effect = lambda: operations.append(("numbered_item",))
    mock_insert_image.side_effect = lambda block: operations.append(("image", block))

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

        ("bullet",),
        
        ("paste", "First unordered item"),
        ("enter",),

        ("paste", "Second unordered item"),
        ("enter",),

        ("backspace",),

        ("numbered_item",),
        ("paste", "First numbered item"),
        ("enter",),

        ("paste", "Second numbered item"),
        ("enter",),

        ("backspace",),

        (
            "image",
            {
                "type": IMAGE,
                "path": str(tmp_path / "assets" / "hero.png"),
                "caption": "Hero caption",
                "alt": "Hero alt",
            },
        ),

        ("paste", "Paragraph after image."),
        ("enter",),
    ]
