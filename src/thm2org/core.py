from pathlib import Path
from thm2org.extractor import extract_room
from thm2org.parser import parse_api
from thm2org.utils import dump_json


def format_output(data, format):
    _ = data, format
    pass


def write_output(path, content) -> str:
    path = Path(path)

    path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(path, "w") as f:
        f.write(content)

    return str(path)


def generate_filename(room_name, format):
    return f"{room_name}.{format}"


def process_room(url: str, output: str, format: str, headless: bool, debug: bool = False):
    raw = extract_room(url, headless)

    if raw is None:
        raise ValueError("Extractor returned no data")

    if debug:
        dump_json(raw, "debug_raw.json")

    parsed = parse_api(raw)

    result = format_output(parsed, format)

    if not output:
        output = generate_filename(parsed["room_name"], format)
    
    output_path = write_output(output, result)

    return output_path
