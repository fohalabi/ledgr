"""Command-line interface for Ledgr."""

import typer

from ledgr import __version__

app = typer.Typer(
    name="ledgr",
    help="Payment integrity monitoring for developers.",
    no_args_is_help=True,
)


def _version_callback(value: bool) -> None:
    if value:
        typer.echo(f"ledgr {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: bool = typer.Option(
        False,
        "--version",
        "-V",
        help="Show the version and exit.",
        callback=_version_callback,
        is_eager=True,
    ),
) -> None:
    """Payment integrity monitoring for developers."""
