from pathlib import Path


def write_output(path, content) -> str:
    path = Path(path)

    path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(path, "w") as f:
        f.write(content)

    return str(path)


def generate_filename(room_name):
    return f"{room_name}.org"
