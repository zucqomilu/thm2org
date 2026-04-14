import typer
from urllib.parse import urlparse

app = typer.Typer()


def is_valid_url(url: str) -> bool:
    parsed = urlparse(url)
    return parsed.scheme in ("http", "https") and parsed.netloc != ""


def process_room(url, output, format, headless):
    _ = url, output, format, headless
    pass


@app.command()
def run(
    url: str = typer.Argument(..., help="TryHackMe room URL"),
    output: str = typer.Option(None, "--output", "-o"),
    format: str = typer.Option("org", "--format"),
    headless: bool = typer.Option(False, "--headless")):
    
    if not is_valid_url(url):
        typer.echo("Invalid URL")
        raise typer.Exit(code=1)

    try:
        process_room(url, output, format, headless)
    except Exception as e:
        typer.echo(f"Error: {e}")
        raise typer.Exit(code=1)

    typer.echo(f"URL: {url}")
    typer.echo(f"Output: {output}")
    typer.echo(f"Format: {format}")
    typer.echo(f"Headless: {headless}")


if __name__ == "__main__":
    app()
