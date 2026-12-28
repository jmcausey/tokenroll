"""Source adapters for local text and simple HTML pages."""

from __future__ import annotations

import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen


class _ReadableText(HTMLParser):
    """Extract visible text while skipping common non-content elements."""

    ignored = {"script", "style", "noscript", "svg", "nav", "footer", "header"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.depth = 0
        self.parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() in self.ignored:
            self.depth += 1
        elif tag.lower() in {"p", "div", "article", "section", "li", "h1", "h2", "h3", "h4", "h5", "br"}:
            self.parts.append("\\n")

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() in self.ignored and self.depth:
            self.depth -= 1
        elif tag.lower() in {"p", "div", "article", "section", "li"}:
            self.parts.append("\\n")

    def handle_data(self, data: str) -> None:
        if not self.depth and data.strip():
            self.parts.append(data.strip())
            self.parts.append(" ")


def normalize_page_text(text: str, content_type: str) -> str:
    if content_type == "text/html":
        parser = _ReadableText()
        parser.feed(text)
        text = "".join(parser.parts)
    return re.sub(r"\\s+", " ", text).strip()


def extract_section(text: str, *, section: str, start_after: str, stop_before: str) -> str:
    """Extract text between two literal markers, without site-specific rules."""
    normalized = re.sub(r"\\s+", " ", text)
    lowered = normalized.casefold()
    start = lowered.find(start_after.casefold())
    if start < 0:
        raise ValueError(f"Could not find the start marker for URL section {section!r}: {start_after!r}")
    start += len(start_after)
    end = lowered.find(stop_before.casefold(), start)
    if end < 0:
        raise ValueError(f"Could not find the end marker for URL section {section!r}: {stop_before!r}")
    extracted = normalized[start:end].strip()
    if not extracted:
        raise ValueError(f"URL section {section!r} was empty.")
    return extracted


def read_text_file(location: str | Path) -> tuple[str, str]:
    path = Path(location).expanduser()
    return path.read_text(encoding="utf-8"), str(path.resolve())


def read_url_page(url: str, timeout: int = 20) -> tuple[str, str]:
    """Fetch and normalize a page, returning its final URL after redirects."""
    if not url.lower().startswith(("http://", "https://")):
        raise ValueError("URL sources must use http:// or https://")
    request = Request(url, headers={"User-Agent": "tokenroll/0.1 (+https://github.com/jmcausey/tokenroll)"})
    with urlopen(request, timeout=timeout) as response:
        content_type = response.headers.get_content_type()
        if content_type not in {"text/html", "text/plain"}:
            raise ValueError(f"Unsupported URL content type: {content_type}")
        raw = response.read(5_000_001)
        if len(raw) > 5_000_000:
            raise ValueError("Source exceeds the 5 MB retrieval limit.")
        charset = response.headers.get_content_charset() or "utf-8"
        decoded = raw.decode(charset, errors="replace")
        final_url = response.geturl()
    return normalize_page_text(decoded, content_type), final_url


def read_url(
    url: str,
    timeout: int = 20,
    *,
    section: str | None = None,
    start_after: str | None = None,
    stop_before: str | None = None,
) -> tuple[str, str]:
    """Retrieve a URL and optionally extract a section between text markers."""
    if section is not None and (not start_after or not stop_before):
        raise ValueError("URL section extraction requires both start_after and stop_before markers.")
    if section is None and (start_after is not None or stop_before is not None):
        raise ValueError("URL section markers require a section name.")
    text, source_ref = read_url_page(url, timeout)
    if section is not None:
        text = extract_section(text, section=section, start_after=start_after or "", stop_before=stop_before or "")
        source_ref = f"{source_ref}#section={section}"
    return text, source_ref


# Backwards-compatible private alias used by existing tests.
_extract_section = extract_section
