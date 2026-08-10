import re
import logging
import typer

from thm2org.core import process_room
from thm2org.auth import save_login_state
from medium.publisher import publish

logger = logging.getLogger(__name__)


app = typer.Typer()


def is_valid_room_name(room: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z0-9_-]+", room))


@app.command(help="Process a TryHackMe room and convert it to output format.")
def run(
    room: str = typer.Argument(..., help="TryHackMe room URL"),
    output: str = typer.Option(None, "--output", "-o"),
    headless: bool = typer.Option(False, "--headless"),
    debug: bool = typer.Option(False, "--debug"),
):
    if not is_valid_room_name(room):
        logger.warning("Invalid room name supplied: %s", room)
        typer.echo("Invalid room name")
        raise typer.Exit(code=1)

    url = f"https://tryhackme.com/room/{room}"

    try:
        logger.info("Processing room url=%s output=%s headless=%s debug=%s", url, output, headless, debug)
        process_room(url, output, headless, debug)

    except RuntimeError as e:
        if "Session expired" in str(e):
            logger.error("Authentication failed: session expired")
            typer.echo("Authentication failed. Run `thm2org login` to re-authenticate.")
        else:
            logger.error("Runtime error: %s", str(e))
            typer.echo(f"Error: {e}")
        raise typer.Exit(code=1)

    except Exception as e:
        logger.exception("Unexpected application error")
        typer.echo(f"Error: {e}")
        raise typer.Exit(code=1)

    typer.echo(f"Room: {room}")
    typer.echo(f"URL: {url}")
    typer.echo(f"Output: {output}")
    typer.echo(f"Headless: {headless}")


@app.command(help="Log in to TryHackMe and store session locally.")
def login():
    logger.info("Starting login flow")

    try:
        save_login_state()
        typer.echo("Session refreshed")
        logger.info("Session refreshed")

    except Exception as e:
        typer.echo(f"Error: {e}")
        raise typer.Exit(code=1)


@app.command()
def medium(markdown_file: str):
    publish(markdown_file)

if __name__ == "__main__": # pragma: no cover
    app()
