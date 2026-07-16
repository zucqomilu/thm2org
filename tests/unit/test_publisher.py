import pytest
from unittest.mock import call, patch

from medium.constants import H1, H2, PARAGRAPH, CODE, BOLD, ITALIC, QUOTE, LINK
from medium.publisher import insert_block, publish, insert_paragraph, insert_link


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
@patch("medium.publisher.ctrl_i")
@patch("medium.publisher.shift_right")
@patch("medium.publisher.press_right")
@patch("medium.publisher.press_home")
@patch("medium.publisher.paste")
def test_insert_paragraph_multiple_formats(mock_paste, mock_press_home, mock_press_right, mock_shift_right, mock_ctrl_b, mock_ctrl_i, mock_press_backtick, mock_press_end):
    block = {
        "type": PARAGRAPH,
        "content": "bold italic code",
        "formats": [
            {
                "type": BOLD,
                "start": 0,
                "end": 4,
            },
            {
                "type": ITALIC,
                "start": 5,
                "end": 11,
            },
            {
                "type": CODE,
                "start": 12,
                "end": 16,
            },
        ],
    }

    insert_paragraph(block)

    mock_paste.assert_called_once_with("bold italic code")

    assert mock_press_home.call_count == 3

    assert mock_press_right.call_args_list == [
        call(0),
        call(5),
        call(12),
    ]

    assert mock_shift_right.call_args_list == [
        call(4),
        call(6),
        call(4),
    ]

    mock_ctrl_b.assert_called_once()
    mock_ctrl_i.assert_called_once()
    mock_press_backtick.assert_called_once()
    mock_press_end.assert_called_once()


@pytest.mark.unit
@patch("medium.publisher.press_end")
@patch("medium.publisher.ctrl_i")
@patch("medium.publisher.shift_right")
@patch("medium.publisher.press_right")
@patch("medium.publisher.press_home")
@patch("medium.publisher.paste")
def test_insert_paragraph_italic(mock_paste, mock_press_home, mock_press_right, mock_shift_right, mock_ctrl_i, mock_press_end,
):
    block = {
        "type": PARAGRAPH,
        "content": "This is italic.",
        "formats": [
            {
                "type": ITALIC,
                "start": 8,
                "end": 14,
            }
        ],
    }

    insert_paragraph(block)

    mock_paste.assert_called_once_with("This is italic.")
    mock_press_home.assert_called_once()
    mock_press_right.assert_called_once_with(8)
    mock_shift_right.assert_called_once_with(6)
    mock_ctrl_i.assert_called_once()
    mock_press_end.assert_called_once()


@pytest.mark.unit
@patch("medium.publisher.press_enter")
@patch("medium.publisher.ctrl_alt")
@patch("medium.publisher.paste")
def test_insert_quote(mock_paste, mock_ctrl_alt, mock_press_enter):
    block = {
        "type": QUOTE,
        "content": "This is a quote.",
    }

    insert_block(block)

    mock_paste.assert_called_once_with("This is a quote.")
    mock_ctrl_alt.assert_called_once_with("5")
    mock_press_enter.assert_called_once()


@pytest.mark.unit
@patch("medium.publisher.press_enter")
@patch("medium.publisher.insert_link")
@patch("medium.publisher.paste")
@patch("medium.publisher.press_end")
@patch("medium.publisher.press_home")
@patch("medium.publisher.press_right")
@patch("medium.publisher.shift_right")
def test_insert_paragraph_link(mock_shift_right, mock_press_right, mock_press_home, mock_press_end, mock_paste, mock_insert_link, mock_press_enter):
    block = {
        "type": PARAGRAPH,
        "content": "Visit TryHackMe.",
        "formats": [
            {
                "type": LINK,
                "start": 6,
                "end": 15,
                "url": "https://tryhackme.com",
            }
        ],
    }

    insert_block(block)

    mock_paste.assert_called_once_with("Visit TryHackMe.")

    mock_press_home.assert_called_once()
    mock_press_right.assert_called_once_with(6)
    mock_shift_right.assert_called_once_with(9)

    mock_insert_link.assert_called_once_with(
        "https://tryhackme.com"
    )

    mock_press_end.assert_called_once()
    mock_press_enter.assert_called_once()


@pytest.mark.unit
@patch("medium.publisher.press_enter")
@patch("medium.publisher.paste")
@patch("medium.publisher.ctrl_k")
def test_insert_link(mock_ctrl_k, mock_paste, mock_press_enter):
    insert_link("https://tryhackme.com")

    mock_ctrl_k.assert_called_once()
    mock_paste.assert_called_once_with(
        "https://tryhackme.com"
    )
    mock_press_enter.assert_called_once()
