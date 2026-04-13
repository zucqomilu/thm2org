# cli.py
import typer

app = typer.Typer()

@app.command()
def run(url: str):
    print(f"Processing: {url}")

if __name__ == "__main__":
    app()
