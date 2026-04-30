from thm2org.extractor import extract_room
from thm2org.parser import parse_api
from thm2org.utils import dump_json
from thm2org.formatter import format_output
from thm2org.output import generate_filename, write_output


def process_room(url: str, output: str, headless: bool, debug: bool = False):
    raw = extract_room(url, headless)

    if raw is None:
        raise ValueError("Extractor returned no data")
    
    if debug:
        dump_json(raw, "debug_raw.json")

    parsed = parse_api(raw)
    print("PARSED:", parsed)
    result = format_output(parsed)

    if not output:
        output = generate_filename(parsed["room_name"])

    output_path = write_output(output, result)

    return output_path
