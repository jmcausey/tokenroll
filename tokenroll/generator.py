"""Create starter request/consumer roller projects."""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import urlparse


def create_project(name: str, url: str, *, parent: str | Path = ".") -> Path:
    """Create a self-contained request project in *parent*."""
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", name):
        raise ValueError("Project name must contain only letters, numbers, hyphens, and underscores.")
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("URL must be an absolute HTTP or HTTPS URL.")

    folder = Path(parent).expanduser() / name
    if folder.exists():
        raise FileExistsError(f"Destination already exists: {folder}")
    folder.mkdir(parents=True)

    request_name = name.replace("_", "-")
    (folder / "request.roller").write_text(
        f'[request]\nname = "{request_name}"\ntype = "url"\nlocation = "{url}"\n',
        encoding="utf-8",
    )
    (folder / "source.roller").write_text(
        f'[roll]\nname = "{request_name}"\nmin_token_length = 2\n\n'
        f'[source]\ntype = "request"\nname = "{request_name}"\n',
        encoding="utf-8",
    )
    (folder / "README.md").write_text(
        f"# {name}\n\n"
        "A TokenRoll request and starter consumer.\n\n"
        "## Run\n\n"
        "```bash\n"
        f"tokenroll {name}/request.roller {name}/source.roller\n"
        "```\n\n"
        "## Customize\n\n"
        "- Edit `request.roller` to change the URL or request name.\n"
        "- Copy `source.roller` to create additional consumers of the same request.\n"
        "- Add `section`, `start_after`, and `stop_before` to a consumer's "
        "`[source]` table to extract a section of the fetched page.\n",
        encoding="utf-8",
    )
    return folder
