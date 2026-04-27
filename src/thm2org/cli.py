import typer
from urllib.parse import urlparse
from thm2org.core import process_room
from thm2org.auth import save_login_state


app = typer.Typer()


def is_valid_url(url: str) -> bool:
    parsed = urlparse(url)
    return parsed.scheme in ("http", "https") and parsed.netloc != ""


@app.command(help="Process a TryHackMe room and convert it to output format.")
def run(
    url: str = typer.Argument(..., help="TryHackMe room URL"),
    output: str = typer.Option(None, "--output", "-o"),
    format: str = typer.Option("org", "--format"),
    headless: bool = typer.Option(False, "--headless"),
    debug: bool = typer.Option(False, "--debug"),
):
    
    if not is_valid_url(url):
        typer.echo("Invalid URL")
        raise typer.Exit(code=1)

    try:
        process_room(url, output, format, headless, debug)

    except RuntimeError as e:
        if "Session expired" in str(e):
            typer.echo("Authentication failed. Run `thm2org login` to re-authenticate.")
        else:
            typer.echo(f"Error: {e}")
        raise typer.Exit(code=1)

    except Exception as e:
        typer.echo(f"Error: {e}")
        raise typer.Exit(code=1)

    typer.echo(f"URL: {url}")
    typer.echo(f"Output: {output}")
    typer.echo(f"Format: {format}")
    typer.echo(f"Headless: {headless}")


@app.command(help="Log in to TryHackMe and store session locally.")
def login():
    save_login_state()
    typer.echo("Session refreshed")


if __name__ == "__main__":
    app()
