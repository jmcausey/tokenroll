"""Command-line interface for roller files and TokenRoll output."""

from __future__ import annotations

import argparse
import json
import sys

from tokenroll.rollerfile import load_rollers
from tokenroll.generator import create_project


def _render_text(result) -> str:
    lines = [
        f"ROLL: {result.name}",
        f"IDEAS: {len(result.ideas)}",
        f"TOKENS: {len(result.tokens)}",
        f"SYLLABLES: {result.syllable_count}",
        "",
        "IDEAS",
    ]
    lines.extend(f"- {idea.text}" for idea in result.ideas)
    lines.extend(["", "TOKENS"])
    lines.extend(
        f"- {token.text:<18} count={token.count:<3} syllables={token.syllables}"
        for token in result.tokens
    )
    return "\n".join(lines)


def _init_main(argv: list[str]) -> None:
    parser = argparse.ArgumentParser(prog="tokenroll init", description="Create a request and starter consumer folder.")
    parser.add_argument("name", help="new folder name")
    parser.add_argument("--url", required=True, help="HTTP(S) URL for the shared request")
    args = parser.parse_args(argv)
    try:
        folder = create_project(args.name, args.url)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(f"Created {folder}")
    print(f"Run: tokenroll {folder}/request.roller {folder}/source.roller")


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "init":
        _init_main(sys.argv[2:])
        return

    parser = argparse.ArgumentParser(
        prog="tokenroll",
        description="Retrieve source material and return structured ideas and tokens.",
    )
    parser.add_argument("roller_files", nargs="+", help="one or more .roller files; include shared request definitions")
    parser.add_argument("--token-scope", type=int, help="maximum unique token records")
    parser.add_argument("--syllable-scope", type=int, help="maximum cumulative estimated syllables")
    parser.add_argument("--format", choices=("json", "text"), default="text")
    parser.add_argument("--output", help="write output to a file instead of stdout")
    args = parser.parse_args()

    try:
        results = load_rollers(args.roller_files, token_scope=args.token_scope, syllable_scope=args.syllable_scope)
        if not results:
            parser.error("No consumer roller files were supplied.")
    except (OSError, ValueError, KeyError) as exc:
        parser.error(str(exc))

    if args.format == "json":
        rendered = json.dumps(
            results[0].to_dict() if len(results) == 1 else [result.to_dict() for result in results],
            indent=2, ensure_ascii=False,
        )
    else:
        rendered = "\n\n".join(_render_text(result) for result in results)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as stream:
            stream.write(rendered + "\n")
    else:
        print(rendered)


if __name__ == "__main__":
    main()
