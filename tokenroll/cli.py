"""Command-line interface for troll files and TokenRoll output."""

from __future__ import annotations

import argparse
import json
import sys

from tokenroll.trollfile import load_roll


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="tokenroll",
        description="Retrieve source material and return structured ideas and tokens.",
    )
    parser.add_argument("troll_file", help="TOML configuration file with a .roll extension")
    parser.add_argument("--token-scope", type=int, help="maximum unique token records")
    parser.add_argument("--syllable-scope", type=int, help="maximum cumulative estimated syllables")
    parser.add_argument("--format", choices=("json", "text"), default="text")
    parser.add_argument("--output", help="write output to a file instead of stdout")
    args = parser.parse_args()

    try:
        result = load_roll(
            args.troll_file,
            token_scope=args.token_scope,
            syllable_scope=args.syllable_scope,
        )
    except (OSError, ValueError, KeyError) as exc:
        parser.error(str(exc))

    if args.format == "json":
        rendered = json.dumps(result.to_dict(), indent=2, ensure_ascii=False)
    else:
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
        rendered = "\n".join(lines)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as stream:
            stream.write(rendered + "\n")
    else:
        print(rendered)


if __name__ == "__main__":
    main()
