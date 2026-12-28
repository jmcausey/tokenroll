"""Small, dependency-free English token and syllable helpers."""

from __future__ import annotations

import re

WORD_PATTERN = re.compile(r"[A-Za-z]+(?:['’-][A-Za-z]+)*")


def tokenize(text: str, min_length: int = 2) -> list[str]:
    """Return normalized word tokens, preserving apostrophes within words."""
    return [
        match.group(0).lower().replace("’", "'")
        for match in WORD_PATTERN.finditer(text)
        if len(match.group(0)) >= min_length
    ]


def estimate_syllables(word: str) -> int:
    """Estimate English syllables using vowel groups and common suffix rules."""
    cleaned = re.sub(r"[^a-z]", "", word.lower())
    if not cleaned:
        return 0
    groups = re.findall(r"[aeiouy]+", cleaned)
    count = len(groups)
    if cleaned.endswith("e") and count > 1 and not cleaned.endswith(("le", "ye")):
        count -= 1
    if cleaned.endswith("es") and count > 1 and not cleaned.endswith(("ses", "xes", "zes", "ches", "shes")):
        count -= 1
    return max(1, count)


def split_ideas(text: str) -> list[str]:
    """Split source text into sentence-sized idea candidates."""
    normalized = re.sub(r"\s+", " ", text).strip()
    if not normalized:
        return []
    parts = re.split(r"(?<=[.!?])\s+(?=[\"'“‘A-Z0-9])", normalized)
    return [part.strip() for part in parts if tokenize(part)]
