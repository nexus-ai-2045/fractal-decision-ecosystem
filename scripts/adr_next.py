#!/usr/bin/env python3
"""Print the next repo-local FDE ADR filename."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

DECISIONS = Path(__file__).resolve().parents[1] / "decisions"
ADR_NAME = re.compile(r"ADR-(\d{4})-.+\.md")


def next_adr_filename(slug: str = "short-title", decisions_dir: Path = DECISIONS) -> str:
    # 場所の書き間違いで番号が 0001 に戻ると既存の ADR と衝突するので、無い場所は止める。
    if not decisions_dir.exists():
        raise FileNotFoundError(f"decisions directory not found: {decisions_dir}")
    if not decisions_dir.is_dir():
        raise NotADirectoryError(f"decisions path is not a directory: {decisions_dir}")
    names = [ADR_NAME.fullmatch(item.name) for item in decisions_dir.iterdir()]
    return f"ADR-{max((int(name[1]) for name in names if name), default=0) + 1:04d}-{slug}.md"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--decisions-dir",
        type=Path,
        default=DECISIONS,
        help="ADR directory to scan (default: repo-local decisions/)",
    )
    args = parser.parse_args(argv)
    try:
        print(next_adr_filename(decisions_dir=args.decisions_dir))
    except (FileNotFoundError, NotADirectoryError) as exc:
        print(f"adr_next: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
