import logging
import re
from pathlib import Path


logger = logging.getLogger(__name__)


def write_output(path: Path, content: str) -> str:
    path = Path(path)

    logger.info("Writing output file: %s", path)

    path.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)

    except OSError as e:
        logger.error("Failed writing output file %s: %s", path, e)
        raise

    logger.info("Successfully wrote output file: %s", path)

    return str(path)


def generate_filename(room_name: str) -> str:
    safe = room_name.lower()
    safe = re.sub(r"[^a-z0-9]+", "_", safe).strip("_")

    filename = f"{safe}.org"

    logger.info("Generated filename '%s' from room '%s'", filename, room_name)

    return filename
