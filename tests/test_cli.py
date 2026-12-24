from typer.testing import CliRunner

from ledgr import __version__
from ledgr.cli import app

runner = CliRunner()


def test_version():
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert result.stdout.strip() == f"ledgr {__version__}"
