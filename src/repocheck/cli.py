"""Command-line interface for repocheck."""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict

from . import __version__
from .checks import run_checks, score


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="repocheck",
        description="Audit a repository for open-source health files.",
    )
    p.add_argument("path", nargs="?", default=".", help="repository directory (default: .)")
    p.add_argument("--json", action="store_true", help="print machine-readable JSON")
    p.add_argument("--min-score", type=int, default=0, metavar="N",
                   help="exit with code 1 if the score is below N (useful in CI)")
    p.add_argument("--version", action="version", version=f"repocheck {__version__}")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        results = run_checks(args.path)
    except NotADirectoryError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    total = score(results)
    if args.json:
        print(json.dumps({"score": total, "checks": [asdict(r) for r in results]}, indent=2))
    else:
        for r in results:
            print(f"[{'PASS' if r.passed else 'FAIL'}] {r.title}")
            if not r.passed:
                print(f"       -> {r.hint}")
        print(f"\nScore: {total}/100")
    return 1 if total < args.min_score else 0


if __name__ == "__main__":
    sys.exit(main())
