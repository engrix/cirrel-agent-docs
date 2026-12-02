"""Check that every English page and its Indonesian counterpart carry the same
heading skeleton.

A translation that silently drops a section is worse than no translation, because
the index promises parity. Run from anywhere:

    python scripts/check_heading_parity.py

Exit 0 = every pair has the same number of headings.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent

PAIRS = [
    ("01-what-is-cirrel.md", "01-apa-itu-cirrel.md"),
    ("02-getting-started.md", "02-mulai-pakai.md"),
    ("03-features.md", "03-fitur.md"),
    ("04-capabilities.md", "04-kemampuan.md"),
    ("05-plans-and-billing.md", "05-paket-dan-billing.md"),
    ("06-limits.md", "06-batas.md"),
    ("07-architecture.md", "07-arsitektur.md"),
    ("08-faq.md", "08-faq.md"),
]


def headings(path: Path) -> list[str]:
    return [
        line.strip()
        for line in path.read_text(encoding="utf-8").splitlines()
        if re.match(r"^#{1,3} ", line)
    ]


def main() -> int:
    ok = True
    for en_name, id_name in PAIRS:
        en = headings(DOCS / "docs" / "en" / en_name)
        idn = headings(DOCS / "docs" / "id" / id_name)
        same = len(en) == len(idn)
        ok = ok and same
        status = "OK" if same else "MISMATCH"
        print(f"{en_name:26} {len(en):2}  |  {id_name:26} {len(idn):2}  {status}")
        if not same:
            for i in range(max(len(en), len(idn))):
                a = en[i] if i < len(en) else "(missing)"
                b = idn[i] if i < len(idn) else "(missing)"
                print(f"    {i + 1}: EN {a}")
                print(f"    {i + 1}: ID {b}")
    print("\nheading parity:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
