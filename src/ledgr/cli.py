"""Command-line interface for Ledgr."""

from pathlib import Path

import typer

from ledgr import __version__
from ledgr.config import DEFAULT_CONFIG_PATH
from ledgr.starter import STARTER_CONFIG

app = typer.Typer(
    name="ledgr",
    help="Payment integrity monitoring for developers.",
    no_args_is_help=True,
)

# Exit codes shared by every command, as documented in the README.
EXIT_OK = 0
EXIT_INCIDENTS = 1
EXIT_ERROR = 2


def _version_callback(value: bool) -> None:
    # Eager option: runs before any command and exits straight away.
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


@app.command()
def init(
    path: Path = typer.Option(
        DEFAULT_CONFIG_PATH,
        "--config",
        "-c",
        help="Where to write the config file.",
    ),
    force: bool = typer.Option(
        False,
        "--force",
        help="Overwrite the file if it already exists.",
    ),
) -> None:
    """Write a starter config file."""
    # Never overwrite a config someone has already edited unless asked to.
    if path.exists() and not force:
        typer.echo(f"{path} already exists. Use --force to overwrite it.", err=True)
        raise typer.Exit(EXIT_ERROR)

    path.write_text(STARTER_CONFIG, encoding="utf-8")

    typer.echo(f"Created {path}")
    typer.echo("")
    typer.echo("Next steps:")
    typer.echo("  1. Set PAYSTACK_RESTRICTED_KEY, LEDGR_DATABASE_URL and SLACK_WEBHOOK_URL")
    typer.echo(f"  2. Edit the rules in {path} to match your tables")
    typer.echo("  3. Run: ledgr check")
