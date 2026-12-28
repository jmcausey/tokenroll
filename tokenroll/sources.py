"""Source adapters for local text and simple HTML pages."""

from __future__ import annotations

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
        elif tag.lower() in {"p", "div", "article", "section", "li", "h1", "h2", "h3", "br"}:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() in self.ignored and self.depth:
            self.depth -= 1
        elif tag.lower() in {"p", "div", "article", "section", "li"}:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if not self.depth and data.strip():
            self.parts.append(data.strip())


def read_text_file(location: str | Path) -> tuple[str, str]:
    path = Path(location).expanduser()
    return path.read_text(encoding="utf-8"), str(path.resolve())


def read_url(url: str, timeout: int = 20) -> tuple[str, str]:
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
    if content_type == "text/html":
        parser = _ReadableText()
        parser.feed(decoded)
        decoded = " ".join(parser.parts)
    return decoded, url
