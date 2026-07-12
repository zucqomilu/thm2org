import pytest
from unittest.mock import call, patch

from medium.constants import H1, H2, PARAGRAPH, CODE, BOLD
from medium.publisher import insert_block, publish, insert_paragraph


@pytest.mark.unit
@patch("medium.publisher.press_enter")
@patch("medium.publisher.ctrl_alt")
@patch("medium.publisher.paste")
def test_insert_h1(mock_paste, mock_ctrl_alt, mock_press_enter):
    block = {
        "type": H1,
        "content": "My Title",
    }

    insert_block(block)

    mock_paste.assert_called_once_with("My Title")
    mock_ctrl_alt.assert_called_once_with("1")
    mock_press_enter.assert_called_once()


@pytest.mark.unit
@patch("medium.publisher.press_enter")
@patch("medium.publisher.ctrl_alt")
@patch("medium.publisher.paste")
def test_insert_h2(mock_paste, mock_ctrl_alt, mock_press_enter):
    block = {
        "type": H2,
        "content": "Enumeration",
    }

    insert_block(block)

    mock_paste.assert_called_once_with("Enumeration")
    mock_ctrl_alt.assert_called_once_with("2")
    mock_press_enter.assert_called_once()


@pytest.mark.unit
@patch("medium.publisher.press_enter")
@patch("medium.publisher.ctrl_alt")
@patch("medium.publisher.paste")
def test_insert_block_paragraph(mock_paste, mock_ctrl_alt, mock_press_enter):
    block = {
        "type": PARAGRAPH,
        "content": "Paragraph",
        "formats": [],
    }

    insert_block(block)

    mock_paste.assert_called_once_with("Paragraph")
    mock_ctrl_alt.assert_not_called()
    mock_press_enter.assert_called_once()


@pytest.mark.unit
@patch("medium.publisher.insert_block")
@patch("medium.publisher.wait_for_user")
@patch("pathlib.Path.read_text")
def test_publish(mock_read_text, mock_wait_for_user, mock_insert_block):
    mock_read_text.return_value = """# Title

Paragraph

## Heading
"""

    publish("article.md")

    mock_wait_for_user.assert_called_once()

    assert mock_insert_block.call_count == 3

    mock_insert_block.assert_has_calls(
        [
            call({"type": "h1", "content": "Title"}),
            call({
                "type": "paragraph",
                "content": "Paragraph",
                "formats": [],
            }),
            call({"type": "h2", "content": "Heading"}),
        ]
    )


@pytest.mark.unit
@patch("medium.publisher.press_end")
@patch("medium.publisher.press_backtick")
@patch("medium.publisher.shift_right")
@patch("medium.publisher.press_right")
@patch("medium.publisher.press_home")
@patch("medium.publisher.paste")
def test_insert_paragraph_code(mock_paste, mock_press_home, mock_press_right, mock_shift_right, mock_press_backtick, mock_press_end):
    block = {
        "type": PARAGRAPH,
        "content": "Use nmap.",
        "formats": [
            {
                "type": CODE,
                "start": 4,
                "end": 8,
            }
        ],
    }

    insert_paragraph(block)

    mock_paste.assert_called_once_with("Use nmap.")
    mock_press_home.assert_called_once()
    mock_press_right.assert_called_once_with(4)
    mock_shift_right.assert_called_once_with(4)
    mock_press_backtick.assert_called_once()
    mock_press_end.assert_called_once()


@pytest.mark.unit
@patch("medium.publisher.press_end")
@patch("medium.publisher.press_backtick")
@patch("medium.publisher.ctrl_b")
@patch("medium.publisher.shift_right")
@patch("medium.publisher.press_right")
@patch("medium.publisher.press_home")
@patch("medium.publisher.paste")
def test_insert_paragraph_multiple_formats(mock_paste, mock_press_home, mock_press_right, mock_shift_right, mock_ctrl_b, mock_press_backtick, mock_press_end):
    block = {
        "type": PARAGRAPH,
        "content": "This has bold and code.",
        "formats": [
            {
                "type": BOLD,
                "start": 9,
                "end": 13,
            },
            {
                "type": CODE,
                "start": 18,
                "end": 22,
            },
        ],
    }

    insert_paragraph(block)

    mock_paste.assert_called_once_with("This has bold and code.")

    assert mock_press_home.call_count == 2

    assert mock_press_right.call_args_list == [
        call(9),
        call(18),
    ]

    assert mock_shift_right.call_args_list == [
        call(4),
        call(4),
    ]

    mock_ctrl_b.assert_called_once()
    mock_press_backtick.assert_called_once()
    mock_press_end.assert_called_once()
