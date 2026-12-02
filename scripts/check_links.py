"""Check every relative link and anchor in the docs tree.

    python check_links.py

Exit 0 = every link resolves to an existing file and an existing heading anchor.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent

LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
HEADING_RE = re.compile(r"^#{1,6}\s+(.+?)\s*$")


def slug(text: str) -> str:
    """GitHub-style heading anchor."""
    text = text.strip().lower()
    text = re.sub(r"[`*_~]", "", text)
    text = re.sub(r"[^\w\s-]", "", text, flags=re.UNICODE)
    text = re.sub(r"\s+", "-", text)
    return text.strip("-")


def anchors_of(path: Path) -> set[str]:
    out: set[str] = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        match = HEADING_RE.match(line)
        if match:
            out.add(slug(match.group(1)))
    return out


def main() -> int:
    problems: list[str] = []
    checked = 0

    files = sorted(DOCS.rglob("*.md"))
    anchor_cache: dict[Path, set[str]] = {}

    for source in files:
        if ".git" in source.parts:
            continue
        text = source.read_text(encoding="utf-8")
        for label, target in LINK_RE.findall(text):
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            checked += 1
            file_part, _, anchor = target.partition("#")
            if file_part:
                dest = (source.parent / file_part).resolve()
            else:
                dest = source.resolve()
            if not dest.exists():
                problems.append(f"{source.relative_to(DOCS)} -> {target} (missing file)")
                continue
            if anchor:
                if dest not in anchor_cache:
                    anchor_cache[dest] = anchors_of(dest)
                if anchor not in anchor_cache[dest]:
                    problems.append(
                        f"{source.relative_to(DOCS)} -> {target} (missing anchor)")

    print(f"checked {checked} relative links across {len(files)} markdown files")
    if problems:
        for problem in problems:
            print("BROKEN", problem)
        return 1
    print("all relative links resolve")
    return 0


if __name__ == "__main__":
    sys.exit(main())
