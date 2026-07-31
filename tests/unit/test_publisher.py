import pytest
from unittest.mock import call, patch

from medium.constants import H1, H2, PARAGRAPH, CODE, BOLD, ITALIC, QUOTE, LINK, UL, OL, IMAGE
from medium.publisher import (
    insert_block,
    publish,
    insert_paragraph,
    insert_link,
    insert_heading,
    insert_code_block,
    insert_quote,
    insert_unordered_list,
    insert_numbered_list,
    insert_image,
    upload_image,
    insert_image_alt_text
)


# ------------------------------------------------------------------
# Heading tests
# ------------------------------------------------------------------


@pytest.mark.unit
@patch("medium.publisher.press_enter")
@patch("medium.publisher.ctrl_alt")
@patch("medium.publisher.paste")
def test_insert_h1(mock_paste, mock_ctrl_alt, mock_press_enter):
    insert_heading({
        "type": H1,
        "content": "My Title",
    }, "1")

    mock_paste.assert_called_once_with("My Title")
    mock_ctrl_alt.assert_called_once_with("1")
    mock_press_enter.assert_called_once()


@pytest.mark.unit
@patch("medium.publisher.press_enter")
@patch("medium.publisher.ctrl_alt")
@patch("medium.publisher.paste")
def test_insert_h2(mock_paste, mock_ctrl_alt, mock_press_enter):
    insert_heading({
        "type": H2,
        "content": "Enumeration",
    }, "2")

    mock_paste.assert_called_once_with("Enumeration")
    mock_ctrl_alt.assert_called_once_with("2")
    mock_press_enter.assert_called_once()


# ------------------------------------------------------------------
# Paragraph tests
# ------------------------------------------------------------------


@pytest.mark.unit
@patch("medium.publisher.press_enter")
@patch("medium.publisher.press_end")
@patch("medium.publisher.ctrl_alt")
@patch("medium.publisher.paste")
def test_insert_block_paragraph(mock_paste, mock_ctrl_alt, mock_press_enter, mock_press_end):
    insert_paragraph({
        "type": PARAGRAPH,
        "content": "Paragraph",
        "formats": [],
    })
    
    mock_paste.assert_called_once_with("Paragraph")
    mock_ctrl_alt.assert_not_called()
    mock_press_end.assert_called_once()
    mock_press_enter.assert_called_once()


@pytest.mark.unit
@patch("medium.publisher.press_enter")
@patch("medium.publisher.press_end")
@patch("medium.publisher.press_backtick")
@patch("medium.publisher.shift_right")
@patch("medium.publisher.press_right")
@patch("medium.publisher.press_home")
@patch("medium.publisher.paste")
def test_insert_paragraph_code(mock_paste, mock_press_home, mock_press_right, mock_shift_right, mock_press_backtick, mock_press_end, mock_press_enter):
    _ = mock_press_enter
    insert_paragraph({
        "type": PARAGRAPH,
        "content": "Use nmap.",
        "formats": [
            {
                "type": CODE,
                "start": 4,
                "end": 8,
            }
        ],
    })

    mock_paste.assert_called_once_with("Use nmap.")
    mock_press_home.assert_called_once()
    mock_press_right.assert_called_once_with(4)
    mock_shift_right.assert_called_once_with(4)
    mock_press_backtick.assert_called_once()
    mock_press_end.assert_called_once()


@pytest.mark.unit
@patch("medium.publisher.press_enter")
@patch("medium.publisher.press_end")
@patch("medium.publisher.press_backtick")
@patch("medium.publisher.ctrl_b")
@patch("medium.publisher.ctrl_i")
@patch("medium.publisher.shift_right")
@patch("medium.publisher.press_right")
@patch("medium.publisher.press_home")
@patch("medium.publisher.paste")
def test_insert_paragraph_multiple_formats(mock_paste, mock_press_home, mock_press_right, mock_shift_right, mock_ctrl_b, mock_ctrl_i, mock_press_backtick, mock_press_end, mock_press_enter):
    _ = mock_press_enter
    insert_paragraph({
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
    })

    mock_paste.assert_called_once_with("bold italic code")
    assert mock_press_home.call_count == 3
    assert mock_press_right.call_args_list == [call(0), call(5), call(12)]
    assert mock_shift_right.call_args_list == [call(4), call(6), call(4)]
    mock_ctrl_b.assert_called_once()
    mock_ctrl_i.assert_called_once()
    mock_press_backtick.assert_called_once()
    mock_press_end.assert_called_once()


@pytest.mark.unit
@patch("medium.publisher.press_enter")
@patch("medium.publisher.insert_link")
@patch("medium.publisher.press_backtick")
@patch("medium.publisher.ctrl_i")
@patch("medium.publisher.ctrl_b")
@patch("medium.publisher.shift_right")
@patch("medium.publisher.press_right")
@patch("medium.publisher.press_home")
@patch("medium.publisher.press_end")
@patch("medium.publisher.paste")
def test_insert_paragraph_format_order(mock_paste, mock_press_end, mock_press_home, mock_press_right, mock_shift_right, mock_ctrl_b, mock_ctrl_i, mock_press_backtick, mock_insert_link, mock_press_enter):
    _ = mock_paste, mock_press_end, mock_press_home, mock_press_right, mock_shift_right, mock_press_enter
    block = {
        "type": PARAGRAPH,
        "content": "bold code italic link",
        "formats": [
            {
                "type": BOLD,
                "start": 0,
                "end": 4,
            },
            {
                "type": CODE,
                "start": 5,
                "end": 9,
            },
            {
                "type": ITALIC,
                "start": 10,
                "end": 16,
            },
            {
                "type": LINK,
                "start": 17,
                "end": 21,
                "url": "https://example.com",
            },
        ],
    }

    operations = []

    mock_ctrl_b.side_effect = lambda: operations.append("bold")
    mock_press_backtick.side_effect = lambda: operations.append("code")
    mock_ctrl_i.side_effect = lambda: operations.append("italic")
    mock_insert_link.side_effect = lambda _: operations.append("link")

    insert_paragraph(block)

    assert operations == [
        "bold",
        "code",
        "italic",
        "link",
    ]


@pytest.mark.unit
@patch("medium.publisher.press_enter")
@patch("medium.publisher.press_end")
@patch("medium.publisher.ctrl_i")
@patch("medium.publisher.shift_right")
@patch("medium.publisher.press_right")
@patch("medium.publisher.press_home")
@patch("medium.publisher.paste")
def test_insert_paragraph_italic(mock_paste, mock_press_home, mock_press_right, mock_shift_right, mock_ctrl_i, mock_press_end, mock_press_enter):
    _ = mock_press_enter
    insert_paragraph({
        "type": PARAGRAPH,
        "content": "This is italic.",
        "formats": [
            {
                "type": ITALIC,
                "start": 8,
                "end": 14,
            }
        ],
    })

    mock_paste.assert_called_once_with("This is italic.")
    mock_press_home.assert_called_once()
    mock_press_right.assert_called_once_with(8)
    mock_shift_right.assert_called_once_with(6)
    mock_ctrl_i.assert_called_once()
    mock_press_end.assert_called_once()


@pytest.mark.unit
@patch("medium.publisher.press_enter")
@patch("medium.publisher.insert_link")
@patch("medium.publisher.paste")
@patch("medium.publisher.press_end")
@patch("medium.publisher.press_home")
@patch("medium.publisher.press_right")
@patch("medium.publisher.shift_right")
def test_insert_paragraph_link(mock_shift_right, mock_press_right, mock_press_home, mock_press_end, mock_paste, mock_insert_link, mock_press_enter):
    insert_paragraph({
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
    })

    mock_paste.assert_called_once_with("Visit TryHackMe.")
    mock_press_home.assert_called_once()
    mock_press_right.assert_called_once_with(6)
    mock_shift_right.assert_called_once_with(9)
    mock_insert_link.assert_called_once_with("https://tryhackme.com")
    mock_press_end.assert_called_once()
    mock_press_enter.assert_called_once()


# ------------------------------------------------------------------
# Link tests
# ------------------------------------------------------------------


@pytest.mark.unit
@patch("medium.publisher.press_enter")
@patch("medium.publisher.paste")
@patch("medium.publisher.ctrl_k")
def test_insert_link(mock_ctrl_k, mock_paste, mock_press_enter):
    insert_link("https://tryhackme.com")

    mock_ctrl_k.assert_called_once()
    mock_paste.assert_called_once_with("https://tryhackme.com")
    mock_press_enter.assert_called_once()


# ------------------------------------------------------------------
# Quote tests
# ------------------------------------------------------------------

@pytest.mark.unit
@patch("medium.publisher.press_enter")
@patch("medium.publisher.ctrl_alt")
@patch("medium.publisher.paste")
def test_insert_quote(mock_paste, mock_ctrl_alt, mock_press_enter):
    insert_quote({
        "type": QUOTE,
        "content": "This is a quote.",
    })

    mock_paste.assert_called_once_with("This is a quote.")
    mock_ctrl_alt.assert_called_once_with("5")
    mock_press_enter.assert_called_once()


# ------------------------------------------------------------------
# Code block tests
# ------------------------------------------------------------------


@pytest.mark.unit
@patch("medium.publisher.press_down")
@patch("medium.publisher.press_enter")
@patch("medium.publisher.paste")
@patch("medium.publisher.start_code_block")
def test_insert_code_block(mock_start, mock_paste, mock_press_enter, mock_press_down):
    insert_code_block({
        "type": CODE,
        "content": 'print("Hello")',
    })

    mock_start.assert_called_once()
    mock_paste.assert_called_once_with('print("Hello")')
    mock_press_down.assert_called_once()
    mock_press_enter.assert_not_called()


# ------------------------------------------------------------------
# UL tests
# ------------------------------------------------------------------


@pytest.mark.unit
@patch("medium.publisher.press_backspace")
@patch("medium.publisher.press_enter")
@patch("medium.publisher.format_paragraph")
@patch("medium.publisher.paste")
@patch("medium.publisher.type_bullet")
def test_insert_unordered_list(mock_type_bullet, mock_paste, mock_format_paragraph, mock_press_enter, mock_press_backspace):
    block = {
        "type": UL,
        "items": [
            {
                "content": "First",
                "formats": [],
            },
            {
                "content": "Second",
                "formats": [],
            },
        ],
    }

    insert_unordered_list(block)

    mock_type_bullet.assert_called_once()

    assert mock_paste.call_args_list == [
        call("First"),
        call("Second"),
    ]

    assert mock_format_paragraph.call_args_list == [
        call(block["items"][0]),
        call(block["items"][1]),
    ]

    assert mock_press_enter.call_count == 2

    mock_press_backspace.assert_called_once()


# ------------------------------------------------------------------
# OL tests
# ------------------------------------------------------------------


@pytest.mark.unit
@patch("medium.publisher.format_paragraph")
@patch("medium.publisher.press_backspace")
@patch("medium.publisher.press_enter")
@patch("medium.publisher.type_numbered_item")
@patch("medium.publisher.paste")
def test_insert_numbered_list(mock_paste, mock_type_numbered_item, mock_press_enter, mock_press_backspace, mock_format_paragraph):
    _ = mock_format_paragraph
    block = {
        "type": OL,
        "items": [
            {
                "content": "First item",
                "formats": [],
            },
            {
                "content": "Second item",
                "formats": [],
            },
            {
                "content": "Third item",
                "formats": [],
            },
        ],
    }

    insert_numbered_list(block)

    mock_type_numbered_item.assert_called_once()

    assert mock_paste.call_args_list == [
        call("First item"),
        call("Second item"),
        call("Third item"),
    ]

    assert mock_press_enter.call_count == 3
    mock_press_backspace.assert_called_once()


# ------------------------------------------------------------------
# Image tests
# ------------------------------------------------------------------


@patch("medium.publisher.press_page_down")
@patch("medium.publisher.insert_image_alt_text")
@patch("medium.publisher.insert_image_caption")
@patch("medium.publisher.upload_image")
def test_insert_image(
    mock_upload,
    mock_caption,
    mock_alt,
    mock_page_down,
):
    block = {
        "path": "assets/hero.png",
        "caption": "Hero caption",
        "alt": "Hero alt text",
    }

    insert_image(block)

    mock_upload.assert_called_once_with("assets/hero.png")
    mock_caption.assert_called_once_with("Hero caption")
    mock_alt.assert_called_once_with("Hero alt text")
    mock_page_down.assert_called_once()


@patch("medium.publisher.press_page_down")
@patch("medium.publisher.insert_image_alt_text")
@patch("medium.publisher.insert_image_caption")
@patch("medium.publisher.upload_image")
def test_insert_image_without_caption(
    mock_upload,
    mock_caption,
    mock_alt,
    mock_page_down,
):
    block = {
        "path": "assets/hero.png",
        "caption": "",
        "alt": "Hero alt",
    }

    insert_image(block)

    mock_upload.assert_called_once()
    mock_caption.assert_not_called()
    mock_alt.assert_called_once()
    mock_page_down.assert_called_once()


@patch("medium.publisher.press_page_down")
@patch("medium.publisher.insert_image_alt_text")
@patch("medium.publisher.insert_image_caption")
@patch("medium.publisher.upload_image")
def test_insert_image_without_alt(
    mock_upload,
    mock_caption,
    mock_alt,
    mock_page_down,
):
    block = {
        "path": "assets/hero.png",
        "caption": "Hero caption",
        "alt": "",
    }

    insert_image(block)

    mock_upload.assert_called_once()
    mock_caption.assert_called_once()
    mock_alt.assert_not_called()
    mock_page_down.assert_called_once()


@patch("medium.publisher.wait_for_ui")
@patch("medium.publisher.press_enter")
@patch("medium.publisher.paste")
@patch("medium.publisher.ctrl_l")
@patch("medium.publisher.click_camera")
@patch("medium.publisher.click_plus")
def test_upload_image(
    mock_click_plus,
    mock_click_camera,
    mock_ctrl_l,
    mock_paste,
    mock_press_enter,
    mock_wait_for_ui,
):
    operations = []

    mock_wait_for_ui.side_effect = lambda: operations.append(("wait",))
    mock_click_plus.side_effect = lambda: operations.append(("plus",))
    mock_click_camera.side_effect = lambda: operations.append(("camera",))
    mock_ctrl_l.side_effect = lambda: operations.append(("ctrl_l",))
    mock_paste.side_effect = lambda path: operations.append(("paste", path))
    mock_press_enter.side_effect = lambda: operations.append(("enter",))

    upload_image("assets/hero.png")

    assert operations == [
        ("wait",),
        ("plus",),
        ("wait",),
        ("camera",),
        ("wait",),
        ("ctrl_l",),
        ("paste", "assets/hero.png"),
        ("enter",),
        ("wait",),
    ]


@patch("medium.publisher.press_enter")
@patch("medium.publisher.paste")
@patch("medium.publisher.click_alt_text")
@patch("medium.publisher.wait_for_ui")
@patch("medium.publisher.press_down")
@patch("medium.publisher.press_up")
def test_insert_image_alt_text(
    mock_press_up,
    mock_press_down,
    mock_wait_for_ui,
    mock_click_alt_text,
    mock_paste,
    mock_press_enter,
):
    operations = []

    mock_press_up.side_effect = lambda: operations.append(("up",))
    mock_press_down.side_effect = lambda: operations.append(("down",))
    mock_wait_for_ui.side_effect = lambda: operations.append(("wait",))
    mock_click_alt_text.side_effect = lambda: operations.append(("alt_text",))
    mock_paste.side_effect = lambda text: operations.append(("paste", text))
    mock_press_enter.side_effect = lambda: operations.append(("enter",))

    insert_image_alt_text("Hero alt text")

    assert operations == [
        ("up",),
        ("down",),
        ("wait",),
        ("alt_text",),
        ("wait",),
        ("paste", "Hero alt text"),
        ("enter",),
    ]


# ------------------------------------------------------------------
# Dispatchers tests
# ------------------------------------------------------------------


@patch("medium.publisher.insert_heading")
def test_insert_block_dispatches_h1(mock_insert):
    block = {"type": H1, "content": "Title"}

    insert_block(block)

    mock_insert.assert_called_once_with(block, "1")


@patch("medium.publisher.insert_heading")
def test_insert_block_dispatches_h2(mock_insert):
    block = {"type": H2, "content": "Heading"}

    insert_block(block)

    mock_insert.assert_called_once_with(block, "2")


@patch("medium.publisher.insert_paragraph")
def test_insert_block_dispatches_paragraph(mock_insert):
    block = {
        "type": PARAGRAPH,
        "content": "Paragraph",
        "formats": [],
    }

    insert_block(block)

    mock_insert.assert_called_once_with(block)


@patch("medium.publisher.insert_quote")
def test_insert_block_dispatches_quote(mock_insert):
    block = {
        "type": QUOTE,
        "content": "Quote",
    }

    insert_block(block)

    mock_insert.assert_called_once_with(block)


@pytest.mark.unit
@patch("medium.publisher.insert_code_block")
def test_insert_block_dispatches_code(mock_insert):
    block = {
        "type": CODE,
        "content": "print()",
    }

    insert_block(block)

    mock_insert.assert_called_once_with(block)


@pytest.mark.unit
@patch("medium.publisher.insert_unordered_list")
def test_insert_block_dispatches_unordered_list(mock_insert):
    block = {
        "type": UL,
        "items": [],
    }

    insert_block(block)

    mock_insert.assert_called_once_with(block)


@pytest.mark.unit
@patch("medium.publisher.insert_numbered_list")
def test_insert_block_dispatches_ol(mock_insert):
    block = {
        "type": OL,
        "items": [
            {
                "content": "First item",
                "formats": [],
            },
        ],
    }

    insert_block(block)

    mock_insert.assert_called_once_with(block)


@patch("medium.publisher.insert_image")
def test_insert_block_dispatches_image(mock_insert_image):
    block = {
        "type": IMAGE,
        "path": "assets/hero.png",
        "caption": "Caption",
        "alt": "Alt text",
    }

    insert_block(block)

    mock_insert_image.assert_called_once_with(block)


# ------------------------------------------------------------------
# Publish tests
# ------------------------------------------------------------------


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
