# Keeping the docs current

> The rule this repo runs on: **no claim without a source.** This file is the procedure that keeps that
> rule true over time.

---

## When to update

| Trigger | What to touch |
|---|---|
| A feature ships, changes, or is removed | `03-features.md` / `03-fitur.md`, plus `04-capabilities.md` if a tool was added or removed |
| A limit, quota, price or window changes | `05-plans-and-billing.md` / `05-paket-dan-billing.md` |
| The model chain changes | `07-architecture.md` / `07-arsitektur.md` §6 |
| A new command is registered | `02-getting-started.md` / `02-mulai-pakai.md` §3 |
| A backlog item is fixed or a new gap is found | `06-limits-and-honesty.md` / `06-batas-dan-kejujuran.md` §3 |
| A capability is retired | `06-limits-and-honesty.md` §6 "what was removed" |
| Anything else user-visible | The matching document, then both READMEs if the map changed |

---

## The procedure

1. **Re-read the source, not this repo.** The product repo is the truth:
   `README.md`, `docs/reference/*.md`, `config/limits.py`, `config/tier_config.py`,
   `billing/entitlements.py`, `billing/subscription.py`, `tools/_registry.py`, `tools/groups.py`,
   `transport/telegram/commands.py`, `docs/backlog.md`.

2. **Update English first.** `docs/en/` is the source of truth for this repo. Never translate from a
   stale English file.

3. **Mirror into Indonesian.** `docs/id/` must stay a full translation, not a summary. Same headings,
   same numbers, same tables. Technical identifiers (`memory_write_claim`, `KB_MISS`, `guard_w`) stay in
   their original form — they are data, not prose.

4. **Bump the stamp.** Every document starts with:

   ```
   > **Status:** current
   > **Verified against:** `cirrel-agent` @ `<short-sha>`, YYYY-MM-DD
   ```

   Update the SHA and date in the file you touched. A document whose stamp is older than the code it
   describes is a **draft**, and should be labelled as one.

5. **Update both READMEs** if the document map changed (`README.md` and `README.id.md`).

6. **Run the checks** (below). Both must exit 0.

---

## The two checks

### `scripts/verify_claims.py`

Imports the product repo by path and asserts every number this documentation quotes:

```
46/46 checks passed
```

It covers: bot handle, tool counts (96 / 4 / 11 / 30 / 8), plans, credit table, subscription SKUs,
top-up denominations, free-pass hours, all feature quotas, both metered tool caps, context windows,
compaction threshold, every hard limit (photo/audio/PDF size, history cap, tool rounds, rate limits,
workspace TTL, approval stall), the model chain, the live command list, the language count, EN/ID
document parity, and a credential-shape scan over every markdown file.

If a check fails, it prints `actual=… expected=…` — fix the document, not the test. If the *product*
changed on purpose, update both the document and the expectation in the script in the same commit.

### `scripts/check_links.py`

Walks every markdown file, resolves every relative link and heading anchor:

```
checked 56 relative links across 18 markdown files
all relative links resolve
```

External `http(s)` links are not fetched — this check is about internal consistency, and a docs repo
should not fail because someone else's server is down.

---

## Why the script imports the product repo

Because a hardcoded number in a document is a claim nobody verifies. The script reads the real values
from `cirrel-agent` and compares them to what the docs say, so drift is detected mechanically instead of
being noticed by a reader six months later.

It takes a path constant at the top:

```python
PRODUCT = Path(r"D:\freelance\templates\telegram-agent\cirrel-agent")
```

Point that at wherever the product repo lives on your machine.

---

## What not to do

- **Do not copy internal plans, backlogs or sprint notes into this repo.** Summarise the outcome, keep
  the working documents in the product repo.
- **Do not add a roadmap.** A feature that is not in the code is not in these documents.
- **Do not soften a limitation.** If something is partial, write "partial" and name the open item.
- **Do not write an unmeasured number.** If you did not read it from the code or a live probe, it does
  not go in.
- **Do not commit credentials, tokens, DSNs or session strings.** The verify script scans for
  credential-shaped strings, but the scan is a backstop, not a licence.

---

## Directory conventions

```
README.md            English index (primary)
README.id.md         Indonesian index
docs/en/NN-*.md      English documents, numbered
docs/id/NN-*.md      Indonesian documents, same numbers
scripts/             the two verification scripts
```

Numbering is the pairing key: `01` in `en/` and `01` in `id/` are the same document. Do not renumber one
side without the other.
