"""Parse declarative TOML-based .roller configuration files."""

from __future__ import annotations

import tomllib
from pathlib import Path
from typing import Any, Iterable

from tokenroll.models import TokenRoll
from tokenroll.roller import TokenRoller
from tokenroll.sources import extract_section, read_text_file, read_url, read_url_page


def parse_roller_file(path: str | Path) -> dict[str, Any]:
    """Load and validate a roller file or a reusable request definition."""
    roller_path = Path(path).expanduser().resolve()
    with roller_path.open("rb") as stream:
        config = tomllib.load(stream)

    if "request" in config:
        if "source" in config or "roll" in config:
            raise ValueError("A request-definition .roller cannot also contain [source] or [roll].")
        request = config["request"]
        if not isinstance(request.get("name"), str) or not request["name"].strip():
            raise ValueError("[request].name is required.")
        if request.get("type") != "url" or not request.get("location"):
            raise ValueError("Request definitions currently require type = 'url' and a location.")
        return config

    source = config.get("source", {})
    if source.get("type") not in {"text", "url", "request"}:
        raise ValueError("Roller file [source].type must be 'text', 'url', or 'request'.")
    if source["type"] == "request":
        if not isinstance(source.get("name"), str) or not source["name"].strip():
            raise ValueError("[source].name is required when type = 'request'.")
    elif not source.get("location"):
        raise ValueError("Roller file [source].location is required.")

    roll = config.get("roll", {})
    for key in ("token_scope", "syllable_scope", "min_token_length"):
        if key in roll and (not isinstance(roll[key], int) or isinstance(roll[key], bool) or roll[key] < 1):
            raise ValueError(f"[roll].{key} must be a positive integer.")

    if source["type"] == "text":
        source["location"] = str((roller_path.parent / source["location"]).resolve())
    if source["type"] in {"url", "request"}:
        section = source.get("section")
        start_after = source.get("start_after")
        stop_before = source.get("stop_before")
        if section is not None and (
            not isinstance(section, str) or not section.strip()
            or not isinstance(start_after, str) or not start_after.strip()
            or not isinstance(stop_before, str) or not stop_before.strip()
        ):
            raise ValueError(
                "Section extraction requires non-empty [source].section, "
                "[source].start_after, and [source].stop_before strings."
            )
        if section is None and (start_after is not None or stop_before is not None):
            raise ValueError("[source].start_after and stop_before require [source].section.")
    return config


def _roll_from_text(config: dict[str, Any], path: str | Path, text: str, source_ref: str,
                    token_scope: int | None, syllable_scope: int | None,
                    url: str | None = None) -> TokenRoll:
    roll_config = config.get("roll", {})
    return TokenRoller().roll_text(
        text,
        name=roll_config.get("name", Path(path).stem),
        source=source_ref,
        url=url,
        token_scope=token_scope if token_scope is not None else roll_config.get("token_scope"),
        syllable_scope=syllable_scope if syllable_scope is not None else roll_config.get("syllable_scope"),
        min_token_length=roll_config.get("min_token_length", 2),
        stop_words=roll_config.get("stop_words", []),
    )


def load_rollers(
    paths: Iterable[str | Path],
    *,
    token_scope: int | None = None,
    syllable_scope: int | None = None,
) -> list[TokenRoll]:
    """Load request definitions and consumers, fetching each named request once."""
    parsed = [(Path(path), parse_roller_file(path)) for path in paths]
    requests: dict[str, dict[str, str]] = {}
    for path, config in parsed:
        if "request" in config:
            request = config["request"]
            name = request["name"]
            if name in requests:
                raise ValueError(f"Duplicate request definition: {name!r}")
            requests[name] = request

    fetched: dict[str, tuple[str, str]] = {}
    results: list[TokenRoll] = []
    for path, config in parsed:
        if "request" in config:
            continue
        source = config["source"]
        url: str | None = None
        if source["type"] == "text":
            text, source_ref = read_text_file(source["location"])
        elif source["type"] == "url":
            text, url = read_url_page(source["location"])
            source_ref = url
            if source.get("section") is not None:
                text = extract_section(
                    text, section=source["section"],
                    start_after=source["start_after"], stop_before=source["stop_before"],
                )
                source_ref = f"{url}#section={source['section']}"
        else:
            request_name = source["name"]
            if request_name not in requests:
                raise ValueError(f"Request {request_name!r} is not defined in the supplied .roller files.")
            if request_name not in fetched:
                request = requests[request_name]
                fetched[request_name] = read_url_page(request["location"])
            text, url = fetched[request_name]
            source_ref = url
            if source.get("section") is not None:
                text = extract_section(
                    text, section=source["section"],
                    start_after=source["start_after"], stop_before=source["stop_before"],
                )
                source_ref = f"{url}#section={source['section']}"
        results.append(_roll_from_text(config, path, text, source_ref, token_scope, syllable_scope, url))
    return results


def load_roller(
    path: str | Path,
    *,
    token_scope: int | None = None,
    syllable_scope: int | None = None,
) -> TokenRoll:
    """Execute one independent roller file and return its TokenRoll."""
    results = load_rollers([path], token_scope=token_scope, syllable_scope=syllable_scope)
    if not results:
        raise ValueError("The supplied file defines a request; provide one or more consumer .roller files too.")
    return results[0]
