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

    image_paths = process_room_images(
        parsed,
        Path("assets") / generate_filename(parsed["room_name"]).replace(".org", "")
    )

    parsed.update(image_paths)

    result = format_output(parsed)

    if not output:
        output = generate_filename(parsed["room_name"])

    return write_output(output, result)
