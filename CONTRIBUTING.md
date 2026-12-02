# Keeping the docs current

Cirrel is a moving target. These pages stay useful only if they are updated in the same commit that
changes the product, not in a cleanup pass six months later.

---

## When to update

| Trigger | What to touch |
|---|---|
| A feature ships, changes, or is removed | `03-features.md` / `03-fitur.md`, plus `04-capabilities.md` if a tool was added or removed |
| A limit, quota, price or window changes | `05-plans-and-billing.md` / `05-paket-dan-billing.md` |
| The model chain changes | `07-architecture.md` / `07-arsitektur.md` §6 |
| A new command is registered | `02-getting-started.md` / `02-mulai-pakai.md` §3 |
| A backlog item is fixed or a new gap is found | `06-limits.md` / `06-batas.md` §3 |
| A capability is retired | `06-limits.md` §6 "removed, and not coming back" |
| Anything else user-visible | The matching page, then both READMEs if the map changed |

---

## The procedure

1. **Re-read the product, not these pages.** The product repo is the truth:
   `README.md`, `docs/reference/*.md`, `config/limits.py`, `config/tier_config.py`,
   `billing/entitlements.py`, `billing/subscription.py`, `tools/_registry.py`, `tools/groups.py`,
   `transport/telegram/commands.py`, `docs/backlog.md`.

2. **Update English first.** `docs/en/` is the reference version. Never translate from a stale English
   page.

3. **Mirror into Indonesian.** `docs/id/` must stay a full translation, not a summary. Same headings,
   same numbers, same tables. Technical identifiers (`memory_write_claim`, `KB_MISS`, `guard_w`) stay in
   their original form — they are data, not prose.

4. **Update both READMEs** if the page map changed (`README.md` and `README.id.md`).

5. **Run both checks** (below). Each must exit 0.

---

## Writing style

The pages are read by people evaluating the product, not by people auditing the documentation. Write
about Cirrel. Do not write about the act of documenting Cirrel.

| Avoid | Write instead |
|---|---|
| A header block with `Status:`, `Verified against:`, `Sources:` | Nothing. The page starts with its subject. |
| "This page exists because…" | Delete the sentence and start with the fact. |
| "That is the honest part", "worth reading twice" | State the fact plainly; the reader decides what matters. |
| "most documentation leaves this out" | Say what the deployment actually does. |
| "this repo", "these docs", "the whole point of this repository" | Name the product behaviour instead. |
| A limitation softened into a euphemism | "partial", plus the open item ID (e.g. `B-009`). |

Two habits that keep the pages trustworthy without a status stamp:

- **Name the source inline** when a number is non-obvious — `Source: CREDIT_DAILY in config/limits.py`.
  A reader can check it; a `Verified against` header they cannot.
- **State the state, not the intent.** "Not open for @cirrelbot yet" beats "coming soon".

---

## The two checks

### `scripts/verify_claims.py`

Imports the product repo by path and asserts every number these pages quote:

```
47/47 checks passed
```

It covers: bot handle, tool counts (96 / 4 / 11 / 30 / 8), plans, credit table, subscription SKUs,
top-up denominations, free-pass hours, all feature quotas, both metered tool caps, context windows,
compaction threshold, every hard limit (photo/audio/PDF size, history cap, tool rounds, rate limits,
workspace TTL, approval stall), the model chain, the live command list, the language count, EN/ID page
parity, a credential-shape scan over every markdown file, and two style guards — no audit header block,
and no prose that narrates the document itself.

If a check fails it prints `actual=… expected=…`. Fix the page, not the test. If the *product* changed on
purpose, update the page and the expectation in the script in the same commit.

### `scripts/check_links.py`

Walks every markdown file and resolves every relative link and heading anchor:

```
checked 54 relative links across 19 markdown files
all relative links resolve
```

External `http(s)` links are not fetched. This check is about internal consistency, and a docs repo should
not fail because someone else's server is down.

---

## Why the script imports the product repo

A hardcoded number in a page is a number nobody re-checks. The script reads the real values from
`cirrel-agent` and compares them against what the pages claim, so drift is caught mechanically instead of
by a reader six months later.

It takes one path constant at the top:

```python
PRODUCT = Path(r"D:\freelance\templates\telegram-agent\cirrel-agent")
```

Point that at wherever the product repo lives on your machine.

---

## What not to do

- **Do not copy internal plans, backlogs or sprint notes into this repository.** Summarise the outcome;
  keep the working documents in the product repo.
- **Do not add a roadmap.** A feature that is not in the code is not in these pages.
- **Do not soften a limitation.** If something is partial, write "partial" and name the open item.
- **Do not write an unmeasured number.** If you did not read it from the code or a live probe, it does not
  go in.
- **Do not add a status header back.** It dates the page instead of informing the reader; the check script
  rejects it.
- **Do not commit credentials, tokens, DSNs or session strings.** The scan is a backstop, not a licence.

---

## Directory layout

```
README.md            English index (primary)
README.id.md         Indonesian index
docs/en/NN-*.md      English pages, numbered
docs/id/NN-*.md      Indonesian pages, same numbers
scripts/             the two verification scripts
```

Numbering is the pairing key: `01` in `en/` and `01` in `id/` are the same page. Do not renumber one side
without the other.
