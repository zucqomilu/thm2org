import pytest
from thm2org.task_media import extract_task_images


@pytest.mark.unit
def test_extract_task_images():
    html = """
    <p>Hello</p>
    <img src="https://example.com/img1.png">
    <img src="https://example.com/img2.jpg">
    """

    result = extract_task_images(html)

    assert result == [
        "https://example.com/img1.png",
        "https://example.com/img2.jpg",
    ]
