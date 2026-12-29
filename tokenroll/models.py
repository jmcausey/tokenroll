"""Serializable data contracts returned by tokenroll."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(slots=True)
class Idea:
    """A sentence-sized or otherwise meaningful unit extracted from a source."""

    text: str
    tokens: list[str] = field(default_factory=list)
    source: str = ""
    id: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class Token:
    """A normalized lexical item and basic corpus statistics."""

    text: str
    count: int = 1
    syllables: int = 0
    ideas: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class TokenRoll:
    """The complete output object shared with downstream applications."""

    name: str
    ideas: list[Idea] = field(default_factory=list)
    tokens: list[Token] = field(default_factory=list)
    sources: list[str] = field(default_factory=list)
    url: str | None = None
    syllable_count: int = 0
    metadata: dict[str, Any] = field(default_factory=dict)
    schema_version: str = "1.0"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TokenRoll":
        return cls(
            name=data["name"],
            ideas=[Idea(**item) for item in data.get("ideas", [])],
            tokens=[Token(**item) for item in data.get("tokens", [])],
            sources=data.get("sources", []),
            url=data.get("url"),
            syllable_count=data.get("syllable_count", 0),
            metadata=data.get("metadata", {}),
            schema_version=data.get("schema_version", "1.0"),
        )
