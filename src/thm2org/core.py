from pathlib import Path

def extract_room(url, headless):
    _ = url, headless
    pass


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


def process_room(url, output, format, headless):
    data = extract_room(url, headless)

    if data is None:
        raise ValueError("Extractor returned no data")

    result = format_output(data, format)

    if not output:
        output = generate_filename(data["room_name"], format)
    
    output_path = write_output(output, result)

    return output_path
