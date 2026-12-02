"""Verify the factual claims in cirrel-agent-docs against the real product code.

Run from anywhere; it imports the product repo by path so no install is needed.

    python verify_claims.py

Exit code 0 = every checked claim matches. Non-zero = a claim drifted and the
matching document must be updated.

Each check prints OK/FAIL with the value it actually read, so a failure tells you
which number to fix instead of just "mismatch".
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

PRODUCT = Path(r"D:\freelance\templates\telegram-agent\cirrel-agent")
DOCS = Path(r"D:\cirrel-agent-docs")

sys.path.insert(0, str(PRODUCT / "backend" / "src"))

failures: list[str] = []
checks = 0


def check(label: str, actual, expected) -> None:
    global checks
    checks += 1
    if actual == expected:
        print(f"OK   {label}: {actual}")
    else:
        print(f"FAIL {label}: actual={actual!r} expected={expected!r}")
        failures.append(label)


def main() -> int:
    # ---- live product values -------------------------------------------------
    from cirrel import branding
    from cirrel.billing import entitlements as ent
    from cirrel.billing import subscription as sub
    from cirrel.config import limits, tier_config
    from cirrel.tools import _registry as registry
    from cirrel.tools import groups as grp

    check("branding.BOT_HANDLE", branding.BOT_HANDLE, "@cirrelbot")
    check("branding.SUPPORT_HANDLE", branding.SUPPORT_HANDLE, "@engrix")
    check("branding.PRODUCT_NAME", branding.PRODUCT_NAME, "Cirrel")

    check("registry tool count", len(registry.BY_NAME), 96)
    check("route-only count", len(grp.ROUTE_ONLY), 4)
    check("always-on count", len(grp.ALWAYS_ON), 11)
    check("drawer count", len(grp.GROUPS), 30)
    check("domain count", len(grp.DOMAINS), 8)

    check("plans", tuple(ent.PLANS), ("free", "guard", "pro", "bundle"))
    check("CREDIT_DAILY", dict(limits.CREDIT_DAILY),
          {"free": 50, "guard": 150, "pro": 250, "bundle": 300})
    check("subscription SKUs", {k: v["stars"] for k, v in sub.SUBSCRIPTION_SKUS.items()},
          {"guard_w": 100, "pro_w": 250, "bundle_w": 300})
    check("credit top-up SKUs", sorted(sub.CREDIT_SKUS.values()),
          [25, 50, 100, 250, 500])
    check("free pass hours", sub.FREE_PASS_HOURS, 24)
    check("subscription days", sub.SUBSCRIPTION_DAYS, 7)

    check("QUOTA_DAILY.chat", dict(ent.QUOTA_DAILY["chat"]),
          {"free": 15, "guard": 100, "pro": 300, "bundle": 300})
    check("QUOTA_DAILY.guard_actions", dict(ent.QUOTA_DAILY["guard_actions"]),
          {"free": 0, "guard": 300, "pro": 300, "bundle": 500})
    check("QUOTA_DAILY.broadcast", dict(ent.QUOTA_DAILY["broadcast"]),
          {"free": 0, "guard": 100, "pro": 300, "bundle": 500})
    check("QUOTA_DAILY.automation_rules", dict(ent.QUOTA_DAILY["automation_rules"]),
          {"free": 0, "guard": 2, "pro": 5, "bundle": 10})
    check("QUOTA_DAILY.dump_jobs", dict(ent.QUOTA_DAILY["dump_jobs"]),
          {"free": 0, "guard": 5, "pro": 10, "bundle": 20})

    check("PER_TOOL_DAILY.generate_image", dict(limits.PER_TOOL_DAILY["generate_image"]),
          {"free": 2, "guard": 5, "pro": 25, "bundle": 25})
    check("PER_TOOL_DAILY.tts", dict(limits.PER_TOOL_DAILY["tts"]),
          {"free": 10, "guard": 20, "pro": 100, "bundle": 100})

    check("context window free", tier_config.DEFAULT_WINDOW_TOKENS["free"], 200_000)
    check("context window pro", tier_config.DEFAULT_WINDOW_TOKENS["pro"], 750_000)
    check("compact threshold", tier_config.DEFAULT_COMPACT_THRESHOLD, 0.7)

    check("ASK_TIMEOUT", int(limits.ASK_TIMEOUT), 90)
    check("DEFAULT_HISTORY_CAP", limits.DEFAULT_HISTORY_CAP, 32)
    check("ACTION_JOURNAL_CAP", limits.ACTION_JOURNAL_CAP, 40)
    check("MAX_TOOL_ROUNDS default", limits.MAX_TOOL_ROUNDS, 24)
    check("TURN_RATE_LIMIT", limits.TURN_RATE_LIMIT, 20)
    check("MODEL_CALL_LIMIT", limits.MODEL_CALL_LIMIT, 240)
    check("MAX_PHOTO_BYTES", limits.MAX_PHOTO_BYTES, 6_000_000)
    check("MAX_AUDIO_BYTES", limits.MAX_AUDIO_BYTES, 12_000_000)
    check("MAX_PDF_BYTES", limits.MAX_PDF_BYTES, 20_000_000)
    check("MEDIA_GROUP_MAX_PHOTOS", limits.MEDIA_GROUP_MAX_PHOTOS, 10)
    check("WORKSPACE_TTL_SECONDS", limits.WORKSPACE_TTL_SECONDS, 1800)
    check("APPROVAL_STALL_SECONDS", limits.APPROVAL_STALL_SECONDS, 86400)

    from cirrel.providers import chain_config
    check("primary model", chain_config.PRIMARY_MODEL, "codebuddy/hy4flash-free")
    check("fallback model", chain_config.FALLBACK_MODEL, "codebuddy/deepseek-v4.1-flash")

    from cirrel.transport.telegram import commands
    from cirrel.prompt import texts
    live = [row["command"] for row in texts.bot_commands("en")]
    check("bot commands", live,
          ["start", "language", "help", "id", "clear", "mode", "controlmode",
           "stars", "paysupport"])

    from cirrel.i18n.languages import LANGUAGES
    check("language count", len(LANGUAGES), 9)

    # ---- documentation consistency ------------------------------------------
    en_files = sorted(p.name for p in (DOCS / "docs" / "en").glob("*.md"))
    id_files = sorted(p.name for p in (DOCS / "docs" / "id").glob("*.md"))
    check("EN document count", len(en_files), 8)
    check("ID document count", len(id_files), 8)

    # Both trees must describe the same numbered set.
    en_ids = sorted(name.split("-")[0] for name in en_files)
    id_ids = sorted(name.split("-")[0] for name in id_files)
    check("EN/ID numbering parity", en_ids, id_ids)

    # Pages must read as product documentation, not as a status report about the
    # docs themselves. Both patterns below are rejected: the audit header block
    # (Status / Verified against / Sources) and prose that narrates the document.
    meta_header = re.compile(
        r"^> \*\*(Status|Verified against|Diverifikasi terhadap|Languages|Bahasa|Sources)\*\*",
        re.MULTILINE,
    )
    self_narration = [
        "This page exists",
        "this document is stale",
        "this repo exists",
        "the whole point of this repo",
        "most documentation leaves out",
        "worth reading twice",
        "Dokumen ini basi",
        "repo ini ada",
        "layak dibaca dua kali",
    ]
    doc_files = sorted((DOCS / "docs" / "en").glob("*.md")) + sorted((DOCS / "docs" / "id").glob("*.md"))
    header_leaks = []
    narration_leaks = []
    for path in doc_files:
        text = path.read_text(encoding="utf-8")
        if meta_header.search(text):
            header_leaks.append(str(path.relative_to(DOCS)))
        for phrase in self_narration:
            if phrase in text:
                narration_leaks.append(f"{path.relative_to(DOCS)} :: {phrase}")
    check("no audit header block in any page", header_leaks, [])
    check("no prose narrating the document itself", narration_leaks, [])

    # The numbers we quote must appear in both language trees.
    numeric_claims = ["96", "30", "11", "250", "300", "100", "750"]
    missing_en = [n for n in numeric_claims
                  if n not in (DOCS / "docs" / "en" / "04-capabilities.md").read_text(encoding="utf-8")
                  and n not in (DOCS / "docs" / "en" / "05-plans-and-billing.md").read_text(encoding="utf-8")]
    check("EN numeric claims present", missing_en, [])

    # No credential-shaped strings leaked into the docs.
    secret_patterns = [
        re.compile(r"sk-[A-Za-z0-9]{16,}"),
        re.compile(r"\d{9,10}:[A-Za-z0-9_-]{30,}"),
        re.compile(r"postgresql://[^\s]*:[^\s@]+@"),
    ]
    leaks = []
    for path in DOCS.rglob("*.md"):
        text = path.read_text(encoding="utf-8")
        for pattern in secret_patterns:
            if pattern.search(text):
                leaks.append(f"{path.relative_to(DOCS)} :: {pattern.pattern}")
    check("no credential-shaped strings in docs", leaks, [])

    print()
    print(f"{checks - len(failures)}/{checks} checks passed")
    if failures:
        print("FAILED:", ", ".join(failures))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
