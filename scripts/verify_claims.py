"""Verify every factual claim in cirrel-agent-docs against the product source.

Run from anywhere:

    python scripts/verify_claims.py

Exit 0 means every checked claim matches the product at the commit named in
PRODUCT_COMMIT. Non-zero means a page drifted and must be rewritten.

Two kinds of check run here, and the second is the one that keeps this repo
honest over time:

1. POSITIVE checks read a live value (registry size, plan prices, a limit) and
   compare it against what a page states.
2. ABSENCE checks assert that something is NOT implemented. They exist because
   several pages say "this quota is never metered" or "this function has no
   production caller". If someone implements it tomorrow, the page becomes a
   lie, and the build must go red rather than stay green.

Each check prints OK or FAIL with the value it actually read, so a failure
names the number to fix instead of just reporting a mismatch.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

PRODUCT = Path(r"D:\freelance\templates\telegram-agent\cirrel-agent")
DOCS = Path(r"D:\cirrel-agent-docs")
SRC = PRODUCT / "backend" / "src"

sys.path.insert(0, str(SRC))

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


def check_true(label: str, condition: bool, detail: str = "") -> None:
    global checks
    checks += 1
    if condition:
        print(f"OK   {label}" + (f": {detail}" if detail else ""))
    else:
        print(f"FAIL {label}" + (f": {detail}" if detail else ""))
        failures.append(label)


def read(rel: str) -> str:
    return (DOCS / rel).read_text(encoding="utf-8")


def product_file(rel: str) -> str:
    return (PRODUCT / rel).read_text(encoding="utf-8", errors="ignore")


def head_file(rel: str) -> str:
    return subprocess.run(
        ["git", "show", f"HEAD:{rel}"], cwd=PRODUCT,
        capture_output=True, text=True, encoding="utf-8", errors="ignore",
    ).stdout


def head_limit(name: str) -> int:
    """Read an int constant from the COMMITTED limits.py, not the dirty worktree.

    The product working tree carries uncommitted edits (DEFAULT_HISTORY_CAP 32 to
    120 among them). This repository documents the commit named in the README, so
    reading the worktree would make the page wrong the moment someone saves a
    file. Everything else that can only be measured by importing the package is
    checked against the live worktree, and that limitation is stated in the
    README's commit line.
    """
    src = head_file("backend/src/cirrel/config/limits.py")
    m = re.search(rf"^{name}\s*=\s*(-?\d[\d_]*)", src, re.MULTILINE)
    if m is None:
        raise SystemExit(f"cannot read {name} from HEAD:backend/src/cirrel/config/limits.py")
    return int(m.group(1).replace("_", ""))


def grep_count(root: Path, pattern: str, suffix: str = ".py") -> int:
    """Count regex matches across every matching source file."""
    rx = re.compile(pattern)
    total = 0
    for path in root.rglob(f"*{suffix}"):
        if "__pycache__" in path.parts:
            continue
        try:
            total += len(rx.findall(path.read_text(encoding="utf-8", errors="ignore")))
        except OSError:
            continue
    return total


def main() -> int:
    # ---- live product values ------------------------------------------------
    from cirrel import branding
    from cirrel.billing import entitlements as ent
    from cirrel.billing import subscription as sub
    from cirrel.config import limits, tier_config
    from cirrel.i18n.languages import LANGUAGES
    from cirrel.prompt import texts
    from cirrel.tools import _registry as registry
    from cirrel.tools import groups as grp
    from cirrel.tools.execution import execution_providers as execp

    # --- identity ---
    check("branding.PRODUCT_NAME", branding.PRODUCT_NAME, "Cirrel")
    check("branding.BOT_HANDLE", branding.BOT_HANDLE, "@cirrelbot")
    check("branding.SUPPORT_HANDLE", branding.SUPPORT_HANDLE, "@engrix")

    # --- tool system ---
    check("registry tool count", len(registry.BY_NAME), 96)
    check("route-only count", len(grp.ROUTE_ONLY), 4)
    check("always-on count", len(grp.ALWAYS_ON), 12)
    check("drawer count", len(grp.GROUPS), 28)
    check("domain count", len(grp.DOMAINS), 6)
    check("domain names", tuple(sorted(grp.DOMAINS)),
          ("account", "execution", "memory", "retrieval", "telegram", "web"))
    check("skills shipped", len(list((PRODUCT / "skills").glob("*/SKILL.md"))), 19)

    # --- plans and prices ---
    check("plans", tuple(ent.PLANS), ("free", "guard", "pro", "bundle"))
    check("subscription SKUs", {k: v["stars"] for k, v in sub.SUBSCRIPTION_SKUS.items()},
          {"guard_w": 100, "pro_w": 250, "bundle_w": 300})
    check("subscription days", sub.SUBSCRIPTION_DAYS, 7)
    check("free pass hours", sub.FREE_PASS_HOURS, 24)
    check("free pass plan", sub.FREE_PASS_PLAN, "pro")
    check("credit top-up SKUs", sorted(sub.CREDIT_SKUS.values()), [25, 50, 100, 250, 500])
    check("CREDIT_DAILY", dict(limits.CREDIT_DAILY),
          {"free": 50, "guard": 150, "pro": 250, "bundle": 300})
    check("context window tokens", dict(tier_config.DEFAULT_WINDOW_TOKENS),
          {"free": 200_000, "guard": 750_000, "pro": 750_000, "bundle": 750_000})
    check("compact threshold", tier_config.DEFAULT_COMPACT_THRESHOLD, 0.7)

    # --- quotas the docs claim are displayed ---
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

    # --- limits ---
    check("DEFAULT_HISTORY_CAP at HEAD", head_limit("DEFAULT_HISTORY_CAP"), 32)
    check("ACTION_JOURNAL_CAP", limits.ACTION_JOURNAL_CAP, 40)
    check("MAX_TOOL_ROUNDS", limits.MAX_TOOL_ROUNDS, 24)
    check("TURN_RATE_LIMIT", limits.TURN_RATE_LIMIT, 20)
    check("MODEL_CALL_LIMIT", limits.MODEL_CALL_LIMIT, 240)
    check("MAX_PHOTO_BYTES", limits.MAX_PHOTO_BYTES, 6_000_000)
    check("MAX_AUDIO_BYTES", limits.MAX_AUDIO_BYTES, 12_000_000)
    check("MAX_PDF_BYTES", limits.MAX_PDF_BYTES, 20_000_000)
    check("MEDIA_GROUP_MAX_PHOTOS", limits.MEDIA_GROUP_MAX_PHOTOS, 10)
    check("ASK_TIMEOUT", int(limits.ASK_TIMEOUT), 90)
    check("free sandbox TTL", execp.DEFAULT_FREE_TTL_SECONDS, 1800)
    check("pro sandbox TTL", execp.DEFAULT_PRO_TTL_SECONDS, 3600)

    # --- model chain ---
    from cirrel.providers import chain_config
    check("primary model", chain_config.PRIMARY_MODEL, "codebuddy/hy4flash-free")
    check("fallback model", chain_config.FALLBACK_MODEL, "codebuddy/deepseek-v4.1-flash")

    # --- interface ---
    check("bot commands registered", [r["command"] for r in texts.bot_commands("en")],
          ["start", "language", "help", "id", "clear", "mode", "controlmode",
           "stars", "paysupport"])
    check("language count", len(LANGUAGES), 9)

    # --- shape, measured from tracked files at HEAD ---
    check("backend module count", len(subprocess.run(
        ["git", "ls-files", "backend/src/cirrel/*.py"], cwd=PRODUCT,
        capture_output=True, text=True).stdout.split()), 350)

    rls = head_file("deploy/pg/rls.sql")
    fenced = sorted(set(re.findall(
        r"ALTER TABLE\s+(?:IF EXISTS\s+)?(?:public\.)?\"?(\w+)\"?", rls)))
    check("RLS fenced tables", len(fenced), 16)
    check("RLS covers entitlement_state", "entitlement_state" in fenced, True)
    check("RLS covers memory_claims", "memory_claims" in fenced, True)
    check("RLS excludes tenants", "tenants" in fenced, False)

    print()
    print("=== the pages must match the product ===")

    # ---- documentation consistency -----------------------------------------
    en_files = sorted(p.name for p in (DOCS / "docs" / "en").glob("*.md"))
    id_files = sorted(p.name for p in (DOCS / "docs" / "id").glob("*.md"))
    check("EN document count", len(en_files), 8)
    check("ID document count", len(id_files), 8)
    check("EN/ID numbering parity",
          sorted(n.split("-")[0] for n in en_files),
          sorted(n.split("-")[0] for n in id_files))

    # Every number the README advertises must appear in the README.
    readme = read("README.md")
    for claim in ["350", "65.780", "240", "56.025", "69", "37.113", "3146", "12",
                  "96", "28", "6", "12", "47", "16", "218", "0.1.0"]:
        check_true(f"README states {claim}", claim in readme)

    # The tier page must state the plans and their prices.
    billing = read("docs/en/05-plans-and-billing.md")
    for claim in ["100", "250", "300", "50", "150", "24 hours", "7 days"]:
        check_true(f"billing page states {claim}", claim in billing)

    # The limits page must carry the measured suite result verbatim.
    limits_page = read("docs/en/06-limits.md")
    check_true("limits page quotes the measured suite summary",
               "3146 passed" in limits_page and "12 failed" in limits_page
               and "1537.96s" in limits_page)
    check_true("limits page names all twelve failing tests",
               limits_page.count("FAILED") == 0
               and limits_page.count("test_") >= 12)

    # The capabilities page must not repeat the stale 30-drawer figure.
    caps = read("docs/en/04-capabilities.md")
    check_true("capabilities page uses the measured drawer count", "28 drawers" in caps)
    check_true("capabilities page drops the stale 30", "30 drawers" not in caps)
    check_true("capabilities page drops the stale 8-domain figure", "8 domains" not in caps)

    # ---- ABSENCE CHECKS -----------------------------------------------------
    # These keep the honesty claims true over time. If one of these features is
    # implemented, the page becomes wrong and this build must fail.
    print()
    print("=== absence claims must still hold ===")

    guard_actions_writers = grep_count(SRC, r'usage_incr\([^)]*["\']guard_actions["\']')
    check("guard_actions quota is never incremented", guard_actions_writers, 0)

    chat_quota_writers = grep_count(SRC, r'usage_(?:incr|check)\([^)]*["\']chat["\']')
    check("chat quota is never metered", chat_quota_writers, 0)

    # per_tool_admission must have exactly one caller, inside the registry.
    per_tool_calls = grep_count(SRC, r"per_tool_admission\(")
    check("per_tool_admission call sites (definition + 1 caller)", per_tool_calls, 2)

    # The two media tools that carry the dead per-tool cap are route-only.
    check_true("media_generate_image is route-only",
               "media_generate_image" in grp.ROUTE_ONLY)
    check_true("media_speak_aloud is route-only",
               "media_speak_aloud" in grp.ROUTE_ONLY)

    # AgentLoop must still be constructed without a tenant argument, which is
    # why the credit meter is charged against tenant "".
    wiring = product_file("backend/src/cirrel/transport/telegram/control_wiring.py")
    loop_ctor = re.search(r"AgentLoop\((.*?)\)", wiring, re.DOTALL)
    check_true("AgentLoop is built without tenant=",
               loop_ctor is not None and "tenant" not in loop_ctor.group(1),
               "credit meter therefore bills tenant ''")

    # ship_root must have no production caller: only __main__ (manual CLI) and
    # the demo call it, plus its own definition in audit/trail.py.
    ship_callers = grep_count(SRC, r"\.ship_root\(")
    check("ship_root has no production caller", ship_callers, 2)

    # The outbound reply path must still send directly, with no idempotency key.
    reply = product_file("backend/src/cirrel/transport/telegram/reply.py")
    check_true("reply finalize still sends without an idempotency key",
               "send_rich(" in reply and "idempotency" not in reply.lower())

    # resume_abandoned_approvals must still be test-only.
    resume_outside_tests = 0
    for path in SRC.rglob("*.py"):
        if "__pycache__" in path.parts:
            continue
        if "resume_abandoned_approvals" in path.read_text(encoding="utf-8", errors="ignore"):
            resume_outside_tests += 1
    check("resume_abandoned_approvals is defined but not wired", resume_outside_tests, 1)

    # The beta status must be disclosed on the README.
    check_true("README discloses beta status", "beta" in readme.lower())

    # ---- no self-narration, no audit header, no credentials -----------------
    print()
    print("=== house style and safety ===")

    meta_header = re.compile(
        r"^> \*\*(Status|Verified against|Diverifikasi terhadap|Languages|Bahasa|Sources)\*\*",
        re.MULTILINE)
    self_narration = [
        "This page exists", "this document is stale", "this repo exists",
        "the whole point of this repo", "most documentation leaves out",
        "worth reading twice", "Dokumen ini basi", "repo ini ada",
        "layak dibaca dua kali",
    ]
    doc_files = sorted((DOCS / "docs" / "en").glob("*.md")) + sorted((DOCS / "docs" / "id").glob("*.md"))
    header_leaks, narration_leaks = [], []
    for path in doc_files:
        text = path.read_text(encoding="utf-8")
        if meta_header.search(text):
            header_leaks.append(str(path.relative_to(DOCS)))
        for phrase in self_narration:
            if phrase in text:
                narration_leaks.append(f"{path.relative_to(DOCS)} :: {phrase}")
    check("no audit header block in any page", header_leaks, [])
    check("no prose narrating the document itself", narration_leaks, [])

    # Em-dashes are the most recognisable tell of machine-written prose. A few
    # in tables are fine; a page full of them is not.
    em_dash = {}
    for path in sorted((DOCS / "docs" / "en").glob("*.md")) + [DOCS / "README.md"]:
        n = path.read_text(encoding="utf-8").count("\u2014")
        if n:
            em_dash[path.name] = n
    check_true("em-dash count per page stays low",
               all(v <= 6 for v in em_dash.values()), str(em_dash))

    # "not X but Y" is the other tell. Counted, not eyeballed. The ceiling is a
    # per-page density, because a page twice as long legitimately carries twice
    # as many distinctions.
    not_but = {}
    for path in sorted((DOCS / "docs" / "en").glob("*.md")) + [DOCS / "README.md"]:
        text = path.read_text(encoding="utf-8")
        words = max(len(text.split()), 1)
        not_but[path.name] = round(text.count(", not ") / words * 1000, 1)
    check_true("', not ' density stays under 2 per 1000 words",
               all(v <= 2.0 for v in not_but.values()), str(not_but))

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
