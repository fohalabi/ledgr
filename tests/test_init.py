from typer.testing import CliRunner

from ledgr.cli import EXIT_ERROR, app
from ledgr.config import load_config
from ledgr.starter import STARTER_CONFIG

runner = CliRunner()

ENV = {
    "PAYSTACK_RESTRICTED_KEY": "rk_test_123",
    "LEDGR_DATABASE_URL": "postgresql://ro@localhost/app",
    "SLACK_WEBHOOK_URL": "https://hooks.slack.com/services/x",
}


def test_init_writes_starter(tmp_path):
    path = tmp_path / "ledgr.yaml"
    result = runner.invoke(app, ["init", "--config", str(path)])
    assert result.exit_code == 0
    assert path.read_text(encoding="utf-8") == STARTER_CONFIG


def test_init_refuses_to_overwrite(tmp_path):
    path = tmp_path / "ledgr.yaml"
    path.write_text("mine", encoding="utf-8")
    result = runner.invoke(app, ["init", "--config", str(path)])
    assert result.exit_code == EXIT_ERROR
    assert path.read_text(encoding="utf-8") == "mine"


def test_init_force_overwrites(tmp_path):
    path = tmp_path / "ledgr.yaml"
    path.write_text("mine", encoding="utf-8")
    result = runner.invoke(app, ["init", "--config", str(path), "--force"])
    assert result.exit_code == 0
    assert path.read_text(encoding="utf-8") == STARTER_CONFIG


def test_starter_config_is_valid(tmp_path):
    # The template must load cleanly once its variables are set.
    path = tmp_path / "ledgr.yaml"
    path.write_text(STARTER_CONFIG, encoding="utf-8")
    config = load_config(path, ENV)
    assert [rule.type for rule in config.rules] == ["missing", "mismatch", "duplicate"]
