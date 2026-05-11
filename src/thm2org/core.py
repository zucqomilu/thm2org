from pathlib import Path
from thm2org.extractor import extract_room
from thm2org.parser import parse_api
from thm2org.utils import dump_json
from thm2org.formatter import format_output
from thm2org.output import generate_filename, write_output
from thm2org.media import process_room_images


def process_room(url: str, output: str, headless: bool, debug: bool = False):
    raw = extract_room(url, headless)

    if raw is None:
        raise ValueError("Extractor returned no data")
    
    if debug:
        dump_json(raw, "debug_raw.json")

    parsed = parse_api(raw)

    filename = generate_filename(parsed["room_name"])
    room_slug = filename.replace(".org", "")

    room_dir = Path(room_slug)
    room_dir.mkdir(parents=True, exist_ok=True)

    assets_dir = room_dir / "assets"

    process_room_images(parsed, assets_dir)

    parsed["icon"] = "assets/icon.png"
    parsed["hero_image"] = "assets/hero.png"

    result = format_output(parsed)

    org_path = room_dir / filename

    if output:
        org_path = Path(output)

    return write_output(org_path, result)
