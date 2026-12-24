"""Load and validate the Ledgr configuration file."""

from __future__ import annotations

import difflib
import os
import re
from datetime import timedelta
from pathlib import Path
from typing import Literal, Optional

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator

DEFAULT_CONFIG_PATH = Path("ledgr.yaml")

_ENV_PATTERN = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}")
_DURATION_PATTERN = re.compile(r"^(\d+)([smhd])$")
_DURATION_UNITS = {"s": "seconds", "m": "minutes", "h": "hours", "d": "days"}


class ConfigError(Exception):
    """Raised when the configuration file is missing or invalid."""


def parse_duration(value: object) -> timedelta:
    """Parse a duration such as '30s', '5m', '24h' or '7d'."""
    if isinstance(value, timedelta):
        return value
    match = _DURATION_PATTERN.match(str(value).strip())
    if not match:
        raise ValueError(f"invalid duration {value!r}; use a number and a unit, e.g. 5m, 24h")
    amount, unit = match.groups()
    duration = timedelta(**{_DURATION_UNITS[unit]: int(amount)})
    if duration <= timedelta(0):
        raise ValueError("duration must be greater than zero")
    return duration


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid")


class PaystackConfig(_Model):
    key: str = Field(min_length=1)
    lookback: timedelta = timedelta(hours=24)

    _parse_lookback = field_validator("lookback", mode="before")(parse_duration)


class ProviderConfig(_Model):
    paystack: PaystackConfig


class DatabaseConfig(_Model):
    url: str = Field(min_length=1)


class TimingConfig(_Model):
    delayed_after: timedelta = timedelta(minutes=5)
    missing_after: timedelta = timedelta(minutes=15)

    _parse = field_validator("delayed_after", "missing_after", mode="before")(parse_duration)

    @model_validator(mode="after")
    def _check_order(self) -> "TimingConfig":
        if self.missing_after <= self.delayed_after:
            raise ValueError("missing_after must be longer than delayed_after")
        return self


class RuleConfig(_Model):
    name: str = Field(min_length=1)
    type: Literal["missing", "mismatch", "duplicate"]
    sql: str = Field(min_length=1)

    @field_validator("sql")
    @classmethod
    def _needs_reference(cls, value: str) -> str:
        if ":reference" not in value:
            raise ValueError("sql must use the :reference parameter")
        return value


class AlertsConfig(_Model):
    slack: Optional[str] = None
    webhook: Optional[str] = None
    email: Optional[str] = None


class Config(_Model):
    provider: ProviderConfig
    database: DatabaseConfig
    timing: TimingConfig = TimingConfig()
    rules: list[RuleConfig] = Field(min_length=1)
    alerts: AlertsConfig = AlertsConfig()

    @field_validator("rules")
    @classmethod
    def _unique_names(cls, rules: list[RuleConfig]) -> list[RuleConfig]:
        names = [rule.name for rule in rules]
        duplicates = sorted({name for name in names if names.count(name) > 1})
        if duplicates:
            raise ValueError(f"rule names must be unique: {', '.join(duplicates)}")
        return rules


def expand_env(text: str, env: Optional[dict[str, str]] = None) -> str:
    """Replace ${VAR} with environment values. Missing variables are an error."""
    env = os.environ if env is None else env
    missing: list[str] = []

    def replace(match: re.Match[str]) -> str:
        name = match.group(1)
        if name not in env:
            missing.append(name)
            return ""
        return env[name]

    expanded = _ENV_PATTERN.sub(replace, text)
    if missing:
        names = ", ".join(sorted(set(missing)))
        raise ConfigError(f"missing environment variables: {names}")
    return expanded


def _suggest(loc: tuple) -> str:
    """Return a 'did you mean' hint for an unknown key, or an empty string."""
    model: type[BaseModel] = Config
    for part in loc[:-1]:
        if isinstance(part, int):
            continue
        field = model.model_fields.get(part)
        if field is None:
            return ""
        annotation = field.annotation
        for candidate in (annotation, *getattr(annotation, "__args__", ())):
            if isinstance(candidate, type) and issubclass(candidate, BaseModel):
                model = candidate
                break
        else:
            return ""
    matches = difflib.get_close_matches(str(loc[-1]), list(model.model_fields), n=1)
    return f"; did you mean '{matches[0]}'?" if matches else ""


def load_config(path: Path = DEFAULT_CONFIG_PATH, env: Optional[dict[str, str]] = None) -> Config:
    """Read, expand and validate a configuration file."""
    path = Path(path)
    if not path.is_file():
        raise ConfigError(f"config file not found: {path}")

    try:
        data = yaml.safe_load(expand_env(path.read_text(encoding="utf-8"), env))
    except yaml.YAMLError as exc:
        raise ConfigError(f"invalid YAML in {path}: {exc}") from exc

    if not isinstance(data, dict):
        raise ConfigError(f"{path} must contain a YAML mapping")

    try:
        return Config.model_validate(data)
    except ValidationError as exc:
        lines = []
        for error in exc.errors():
            location = ".".join(str(part) for part in error["loc"]) or "config"
            message = error["msg"]
            if error["type"] == "extra_forbidden":
                message = "unknown key" + _suggest(error["loc"])
            lines.append(f"  {location}: {message}")
        raise ConfigError(f"invalid config in {path}:\n" + "\n".join(lines)) from exc
