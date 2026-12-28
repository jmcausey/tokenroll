"""Parse declarative TOML-based .roller configuration files."""

from __future__ import annotations

import tomllib
from pathlib import Path
from typing import Any

from tokenroll.models import TokenRoll
from tokenroll.roller import TokenRoller
from tokenroll.sources import read_text_file, read_url


def parse_roller_file(path: str | Path) -> dict[str, Any]:
    """Load and validate a roller file without executing arbitrary code."""
    roller_path = Path(path).expanduser().resolve()
    with roller_path.open("rb") as stream:
        config = tomllib.load(stream)

    source = config.get("source", {})
    if source.get("type") not in {"text", "url"}:
        raise ValueError("Roller file [source].type must be 'text' or 'url'.")
    if not source.get("location"):
        raise ValueError("Roller file [source].location is required.")

    roll = config.get("roll", {})
    for key in ("token_scope", "syllable_scope", "min_token_length"):
        if key in roll and (not isinstance(roll[key], int) or isinstance(roll[key], bool) or roll[key] < 1):
            raise ValueError(f"[roll].{key} must be a positive integer.")

    if source["type"] == "text":
        source["location"] = str((roller_path.parent / source["location"]).resolve())
    if source["type"] == "url":
        section = source.get("section")
        start_after = source.get("start_after")
        stop_before = source.get("stop_before")
        if section is not None and (
            not isinstance(section, str) or not section.strip()
            or not isinstance(start_after, str) or not start_after.strip()
            or not isinstance(stop_before, str) or not stop_before.strip()
        ):
            raise ValueError(
                "URL section extraction requires non-empty [source].section, "
                "[source].start_after, and [source].stop_before strings."
            )
        if section is None and (start_after is not None or stop_before is not None):
            raise ValueError("[source].start_after and stop_before require [source].section.")
    return config


def load_roller(
    path: str | Path,
    *,
    token_scope: int | None = None,
    syllable_scope: int | None = None,
) -> TokenRoll:
    """Execute a roller file and return its TokenRoll data object."""
    config = parse_roller_file(path)
    roll_config = config.get("roll", {})
    source_config = config["source"]

    if source_config["type"] == "text":
        text, source_ref = read_text_file(source_config["location"])
    else:
        text, source_ref = read_url(
            source_config["location"],
            section=source_config.get("section"),
            start_after=source_config.get("start_after"),
            stop_before=source_config.get("stop_before"),
        )

    effective_token_scope = token_scope if token_scope is not None else roll_config.get("token_scope")
    effective_syllable_scope = syllable_scope if syllable_scope is not None else roll_config.get("syllable_scope")

    return TokenRoller().roll_text(
        text,
        name=roll_config.get("name", Path(path).stem),
        source=source_ref,
        token_scope=effective_token_scope,
        syllable_scope=effective_syllable_scope,
        min_token_length=roll_config.get("min_token_length", 2),
        stop_words=roll_config.get("stop_words", []),
    )
