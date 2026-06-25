import logging
from pathlib import Path
from thm2org.extractor import extract_room
from thm2org.parser import parse_api
from thm2org.utils import dump_json
from thm2org.formatter import format_output
from thm2org.output import generate_filename, write_output
from thm2org.media import process_room_images, download_task_images


logger = logging.getLogger(__name__)


def process_room(url: str, output: str, headless: bool, debug: bool = False):
    logger.info("Starting room processing url=%s output=%s headless=%s debug=%s",
        url, output, headless, debug
    )
    
    raw = extract_room(url, headless)

    if raw is None:
        logger.error("Extractor returned no data for url=%s", url)
        raise ValueError("Extractor returned no data")
    
    if debug:
        logger.debug("Writing debug dump to debug_raw.json")
        dump_json(raw, "debug_raw.json")

    parsed = parse_api(raw)

    filename = generate_filename(parsed["room_name"])
    room_slug = filename.replace(".org", "")

    room_dir = Path(room_slug)

    if output:
        output_path = Path(output)

        if output_path.suffix != ".org":
            logger.info("Using output directory: %s", output_path)
            room_dir = output_path / room_slug
            org_path = room_dir / filename

        else:
            logger.info("Using explicit org file: %s", output_path)
            org_path = output_path
            room_dir = output_path.parent

    else:
        logger.info("Using default room directory: %s", room_dir)
        org_path = room_dir / filename

    room_dir.mkdir(parents=True, exist_ok=True)

    assets_dir = room_dir / "assets"
    logger.info("Processing room images into %s", assets_dir)

    process_room_images(parsed, assets_dir)

    parsed["icon"] = "assets/icon.png"
    parsed["hero_image"] = "assets/hero.png"

    tasks_dir = assets_dir / "tasks"
    logger.info("Downloading task images into %s", tasks_dir)

    download_task_images(parsed, tasks_dir)

    result = format_output(parsed)

    written = write_output(org_path, result)

    logger.info("Room processed successfully: %s", written)

    return written
