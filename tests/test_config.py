from datetime import timedelta

import pytest

from ledgr.config import ConfigError, expand_env, load_config, parse_duration

VALID = """
provider:
  paystack:
    key: ${PAYSTACK_KEY}
    lookback: 12h
database:
  url: ${DB_URL}
rules:
  - name: deposit-credited
    type: missing
    sql: select amount from wallet_credits where reference = :reference
"""

ENV = {"PAYSTACK_KEY": "rk_test_123", "DB_URL": "postgresql://ro@localhost/app"}


def write(tmp_path, text):
    path = tmp_path / "ledgr.yaml"
    path.write_text(text, encoding="utf-8")
    return path


def test_loads_valid_config(tmp_path):
    config = load_config(write(tmp_path, VALID), ENV)
    assert config.provider.paystack.key == "rk_test_123"
    assert config.provider.paystack.lookback == timedelta(hours=12)
    assert config.database.url == "postgresql://ro@localhost/app"
    assert config.timing.delayed_after == timedelta(minutes=5)
    assert config.timing.missing_after == timedelta(minutes=15)
    assert config.rules[0].type == "missing"


def test_missing_file(tmp_path):
    with pytest.raises(ConfigError, match="not found"):
        load_config(tmp_path / "nope.yaml", ENV)


def test_missing_env_var(tmp_path):
    with pytest.raises(ConfigError, match="DB_URL"):
        load_config(write(tmp_path, VALID), {"PAYSTACK_KEY": "x"})


def test_unknown_rule_type(tmp_path):
    text = VALID.replace("type: missing", "type: magic")
    with pytest.raises(ConfigError, match="rules.0.type"):
        load_config(write(tmp_path, text), ENV)


def test_sql_needs_reference(tmp_path):
    text = VALID.replace("= :reference", "= 'x'")
    with pytest.raises(ConfigError, match=":reference"):
        load_config(write(tmp_path, text), ENV)


def test_unknown_key_rejected(tmp_path):
    with pytest.raises(ConfigError, match="surprise"):
        load_config(write(tmp_path, VALID + "surprise: true\n"), ENV)


def test_unknown_key_suggests_fix(tmp_path):
    text = VALID + "timing:\n  misssing_after: 30m\n"
    with pytest.raises(ConfigError, match="did you mean 'missing_after'"):
        load_config(write(tmp_path, text), ENV)


def test_unknown_key_in_rule_suggests_fix(tmp_path):
    text = VALID.replace("    type: missing", "    tpye: missing\n    type: missing")
    with pytest.raises(ConfigError, match="rules.0.tpye: unknown key; did you mean 'type'"):
        load_config(write(tmp_path, text), ENV)


def test_timing_order(tmp_path):
    text = VALID + "timing:\n  delayed_after: 20m\n  missing_after: 10m\n"
    with pytest.raises(ConfigError, match="missing_after"):
        load_config(write(tmp_path, text), ENV)


def test_duplicate_rule_names(tmp_path):
    rule = "  - name: deposit-credited\n    type: duplicate\n    sql: select id from t where reference = :reference\n"
    with pytest.raises(ConfigError, match="unique"):
        load_config(write(tmp_path, VALID + rule), ENV)


@pytest.mark.parametrize(
    "text,expected",
    [("30s", timedelta(seconds=30)), ("5m", timedelta(minutes=5)), ("24h", timedelta(hours=24)), ("7d", timedelta(days=7))],
)
def test_parse_duration(text, expected):
    assert parse_duration(text) == expected


@pytest.mark.parametrize("text", ["5", "5x", "-5m", "0m", "five minutes"])
def test_parse_duration_invalid(text):
    with pytest.raises(ValueError):
        parse_duration(text)


def test_expand_env_leaves_plain_text():
    assert expand_env("no vars here", {}) == "no vars here"


def test_env_in_comments_is_ignored(tmp_path):
    text = "# set ${NOT_SET} before running\n" + VALID
    assert load_config(write(tmp_path, text), ENV).database.url == ENV["DB_URL"]


def test_env_value_cannot_break_yaml(tmp_path):
    env = {**ENV, "DB_URL": "x\nrules: []"}
    assert load_config(write(tmp_path, VALID), env).database.url == "x\nrules: []"
