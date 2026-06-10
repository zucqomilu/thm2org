import requests
import cairosvg
import logging
from pathlib import Path
from PIL import Image
from io import BytesIO
from thm2org.types import RoomDict


logger = logging.getLogger(__name__)


def download_and_process_image(
    url: str,
    output_path: Path,
    resize: tuple[int, int] | None = None,
    max_width: int | None = None,
) -> str:
    if not url:
        logger.warning("No image URL provided")
        return ""

    png_path = output_path.with_suffix(".png")

    if png_path.exists():
        logger.info("Using cached image: %s", png_path)
        return str(png_path)

    try:
        logger.info("Downloading image: %s", url)
        response = requests.get(url, timeout=10)
        response.raise_for_status()

    except requests.RequestException:
        logger.exception("Image download timed out: %s", url)
        return ""

    content_type = response.headers.get("Content-Type", "")

    # --- SVG handling ---
    if "svg" in content_type or url.endswith(".svg"):
        logger.info("Converting SVG to PNG: %s", url)
        png_path = output_path.with_suffix(".png")

        cairosvg.svg2png(bytestring=response.content, write_to=str(png_path))
        img = Image.open(png_path)

    else:
        img = Image.open(BytesIO(response.content))
        png_path = output_path.with_suffix(".png")

    # --- Resize logic ---
    if resize:
        logger.debug("Resizing image %s to %s", url, resize)
        img = img.resize(resize, Image.Resampling.LANCZOS)

    elif max_width:
        logger.debug("Resizing image %s to max width %d", url, max_width)
        w, h = img.size
        if w > max_width:
            ratio = max_width / w
            img = img.resize((int(w * ratio), int(h * ratio)), Image.Resampling.LANCZOS)

    img.save(png_path)
    logger.info("Saved image: %s", png_path)

    return str(png_path)


def process_room_images(room: RoomDict, output_dir: Path) -> dict:
    logger.info("Processing room images into %s", output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    icon_url = room.get("icon")
    hero_url = room.get("hero_image")

    result = {}

    if icon_url is not None:
        result["icon"] = download_and_process_image(
            icon_url,
            output_dir / "icon.png",
            resize=(90, 90),
        )
    else:
        result["icon"] = ""

    if hero_url is not None:
        result["hero_image"] = download_and_process_image(
            hero_url,
            output_dir / "hero.png",
            max_width=1900,
        )
    else:
        result["hero_image"] = ""

    logger.info("Finished processing room images")
    
    return result
