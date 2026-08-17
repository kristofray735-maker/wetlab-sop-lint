"""Command-line interface for wetlab-sop-lint."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from .lint import lint_protocol


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="wetlab-sop-lint",
        description="Check a wet-lab SOP for missing execution-critical details.",
    )
    parser.add_argument("protocol", type=Path, help="Markdown or plain-text protocol file")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        text = args.protocol.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        print(f"Unable to read {args.protocol}: {exc}", file=sys.stderr)
        return 2

    report = lint_protocol(text)
    if args.json:
        print(json.dumps(report.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(f"SOP completeness score: {report.score}/100")
        if not report.findings:
            print("No missing completeness signals detected.")
        for item in report.findings:
            print(f"[{item.severity.upper()}] {item.rule_id}: {item.message}")
            print(f"  Fix: {item.suggestion}")

    return 0 if report.passed else 1


if __name__ == "__main__":
    raise SystemExit(main())

