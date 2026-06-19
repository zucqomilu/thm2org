from bs4 import BeautifulSoup


def extract_task_images(html: str) -> list[str]:
    soup = BeautifulSoup(html, "html.parser")

    images = []

    for img in soup.find_all("img"):
        src = img.get("src")
        if src:
            images.append(src)

    return images
