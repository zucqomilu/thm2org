import requests
import cairosvg
import logging
from pathlib import Path
from PIL import Image
from io import BytesIO
from thm2org.types import RoomDict


logger = logging.getLogger(__name__)


def convert_svg_to_png(svg_bytes: bytes) -> bytes:
    png_bytes = cairosvg.svg2png(bytestring=svg_bytes)

    if png_bytes is None:
        raise ValueError("SVG conversion failed")

    return png_bytes


def download_task_images(parsed: RoomDict, output_dir: Path):
    for task_index, task in enumerate(parsed["tasks"], start=1):
        local_images = []

        for image_index, url in enumerate(task.get("images", []), start=1):
            relative_path = f"assets/tasks/task{task_index}_img{image_index}.png"
            absolute_path = output_dir / f"task{task_index}_img{image_index}.png"

            saved_path = download_and_process_image(url, absolute_path)

            if saved_path:
                local_images.append(relative_path)

        task["local_images"] = local_images


def download_and_process_image(
    url: str,
    output_path: Path,
    resize: tuple[int, int] | None = None,
    max_width: int | None = None,
) -> str:
    if not url:
        logger.warning("No image URL provided")
        return ""

    if url.startswith("/"):
        url = f"https://tryhackme.com{url}"

    png_path = output_path.with_suffix(".png")

    if png_path.exists():
        logger.info("Using cached image: %s", png_path)
        return str(png_path)

    try:
        logger.info("Downloading image: %s", url)
        response = requests.get(url, timeout=30)
        response.raise_for_status()

    except requests.RequestException:
        logger.exception("Image download timed out: %s", url)
        return ""

    content_type = response.headers.get("Content-Type", "").lower()

    # --- SVG handling ---
    try:
        png_path.parent.mkdir(parents=True, exist_ok=True)

        is_svg = (
            "svg" in content_type
            or url.lower().endswith(".svg")
            or response.content.lstrip().startswith(b"<svg")
        )

        if is_svg:
            try:
                logger.info("Converting SVG to PNG: %s", url)
                png_bytes = convert_svg_to_png(response.content)
                img = Image.open(BytesIO(png_bytes))
            except Exception as e:
                logger.exception("SVG conversion failed for %s: %s", url, e)
                return ""

        else:
            img = Image.open(BytesIO(response.content))

        img = img.convert("RGBA")

        # --- Resize logic ---
        if resize:
            img = img.resize(
                resize,
                Image.Resampling.LANCZOS
            )

        elif max_width:
            w, h = img.size

            if w > max_width:
                ratio = max_width / w
                new_size = (
                    int(w * ratio),
                    int(h * ratio),
                )

                img = img.resize(new_size, Image.Resampling.LANCZOS)

        img.save(png_path, format="PNG")
        logger.info("Saved image: %s", png_path)

        return str(png_path)

    except Exception as e:
        logger.exception("Image processing failed: %s", e)
        return ""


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
