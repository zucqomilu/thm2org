def extract_room(url, headless):
    _ = url, headless
    pass


def format_output(data, format):
    _ = data, format
    pass


def write_output(path, content):
    _ = path, content
    pass


def generate_filename(room_name, format):
    return f"{room_name}.{format}"


def process_room(url, output, format, headless):
    data = extract_room(url, headless)

    if data is None:
        raise ValueError("Extractor returned no data")

    result = format_output(data, format)

    if not output:
        output = generate_filename(data["room_name"], format)
    
    write_output(output, result)

    return result
