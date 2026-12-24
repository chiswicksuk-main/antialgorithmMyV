#!/usr/bin/env python3
"""Validate or refresh the generated Claude Code skill from canonical files."""
import argparse
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
MIRROR = ROOT / ".claude" / "skills" / "antialgorithm"


def expected_files():
    paths = [ROOT / "SKILL.md", ROOT / "LICENSE"]
    for name in ("scripts", "references"):
        paths.extend(p for p in (ROOT / name).rglob("*")
                     if p.is_file() and p.suffix in {".py", ".md", ".toml", ".txt"}
                     and "__pycache__" not in p.parts)
    return {p.relative_to(ROOT): p for p in paths}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="copy canonical files to the mirror")
    args = parser.parse_args()
    expected = expected_files()
    errors = []
    for relative, src in expected.items():
        dest = MIRROR / relative
        if args.write:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dest)
        if not dest.is_file() or src.read_bytes() != dest.read_bytes():
            errors.append(f"missing or different: {relative}")
    if MIRROR.exists():
        for path in MIRROR.rglob("*"):
            if path.is_file() and path.suffix not in {".pyc", ".pyo"} and "__pycache__" not in path.parts:
                if path.relative_to(MIRROR) not in expected:
                    errors.append(f"unexpected mirror file: {path.relative_to(MIRROR)} (review/remove manually)")
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"mirror matches {len(expected)} canonical files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
