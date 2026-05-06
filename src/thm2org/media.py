import requests
from pathlib import Path
from PIL import Image
from io import BytesIO
import cairosvg

from thm2org.types import RoomDict


def download_and_process_image(
    url: str,
    output_path: Path,
    resize: tuple[int, int] | None = None,
    max_width: int | None = None,
) -> str:
    if not url:
        return ""

    png_path = output_path.with_suffix(".png")

    if png_path.exists():
        return str(png_path)

    response = requests.get(url, timeout=10)
    response.raise_for_status()

    content_type = response.headers.get("Content-Type", "")

    # --- SVG handling ---
    if "svg" in content_type or url.endswith(".svg"):
        png_path = output_path.with_suffix(".png")

        cairosvg.svg2png(bytestring=response.content, write_to=str(png_path))
        img = Image.open(png_path)

    else:
        img = Image.open(BytesIO(response.content))
        png_path = output_path.with_suffix(".png")

    # --- Resize logic ---
    if resize:
        img = img.resize(resize, Image.Resampling.LANCZOS)

    elif max_width:
        w, h = img.size
        if w > max_width:
            ratio = max_width / w
            img = img.resize((int(w * ratio), int(h * ratio)), Image.Resampling.LANCZOS)

    img.save(png_path)

    return str(png_path)


def process_room_images(room: RoomDict, output_dir: Path) -> dict:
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
        
    return result
