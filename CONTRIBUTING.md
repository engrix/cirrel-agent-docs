# Keeping the docs current

Cirrel is a moving target. These pages stay useful only if they are updated in the same commit that
changes the product.

---

## When to update

| Trigger | What to touch |
|---|---|
| A feature ships, changes, or is removed | `03-features.md` / `03-fitur.md`, plus `04-capabilities.md` if a tool was added or removed |
| A limit, quota, price or window changes | `05-plans-and-billing.md` / `05-paket-dan-billing.md` |
| The model chain changes | `07-architecture.md` / `07-arsitektur.md` §6 |
| A new command is registered | `02-getting-started.md` / `02-mulai-pakai.md` §3 |
| A backlog item is fixed, or a new gap is found | `06-limits.md` / `06-batas.md` §4 |
| A capability is retired | `06-limits.md` §7 "removed, and not coming back" |
| A test starts or stops failing | `06-limits.md` §3, including the exact summary line |
| Anything else user-visible | The matching page, then both READMEs if the map changed |

---

## The procedure

1. **Re-read the product, not these pages.** The product repo is the truth:
   `README.md`, `docs/reference/*.md`, `config/limits.py`, `config/tier_config.py`,
   `billing/entitlements.py`, `billing/subscription.py`, `tools/_registry.py`, `tools/groups.py`,
   `tools/drawer_copy.py`, `transport/telegram/commands.py`, `deploy/pg/rls.sql`, `docs/backlog.md`.

2. **Update English first.** `docs/en/` is the reference version. Never translate from a stale English
   page.

3. **Mirror into Indonesian.** `docs/id/` must stay a full translation with the same heading skeleton.
   Technical identifiers (`memory_write_claim`, `KB_MISS`, `guard_w`) stay in their original form; they
   are data, not prose.

4. **Update both READMEs** if the page map or a headline number changed (`README.md` and `README.id.md`).

5. **Run every check below.** Each must exit 0.

---

## Writing style

The pages are read by people evaluating the product, not by people auditing the documentation. Write
about Cirrel. Do not write about the act of documenting Cirrel.

| Avoid | Write instead |
|---|---|
| A header block with `Status:`, `Verified against:`, `Sources:` | Nothing. The page starts with its subject |
| "This page exists because…" | Delete the sentence and start with the fact |
| "That is the honest part", "worth reading twice" | State the fact plainly |
| "most documentation leaves this out" | Say what the deployment actually does |
| "this repo", "these docs", "the whole point of this repository" | Name the product behaviour instead |
| A limitation softened into a euphemism | "partial", plus the open item ID |
| An aphorism where a number belongs | The number, with the file it came from |

Three habits that keep the pages trustworthy without a status stamp:

**Name the source inline** when a number is non-obvious, for example
`Source: config/limits.py CREDIT_DAILY`. A reader can check it; a `Verified against` header they cannot.

**State the state, not the intent.** "Not open for @cirrelbot yet" beats "coming soon".

**Never quote a number you did not read.** A plausible figure is worse than an admission, because it
looks actionable.

### The two tells to avoid

These are the patterns that make technical writing read as machine-written. Both are counted by the gate.

**The em-dash used as a dramatic pause.** A handful in tables are fine. A page with eleven is a
signature. Replace with a colon, a full stop, or a comma.

**The `, not X` drumbeat.** "a defect, not a feature", "a client, not the owner", "the context, not an
unlimited transcript". One or two per page is a real distinction; six is rhythm. The gate caps it at two
per thousand words. Rewrite to `rather than`, or restructure the sentence.

---

## The three checks

### `scripts/verify_claims.py`

Imports the product repo by path and asserts every number these pages quote. It runs two kinds of check.

**Positive checks** read a live value and compare it against the page: bot handle, registry size (96),
route-only offers (4), always-on tools (12), drawers (28), domains (6), skills (19), the four plans,
every credit and quota table, subscription and top-up SKUs, the free pass, context windows, the
compaction threshold, every hard limit, both sandbox TTLs, the model chain, the live command list, the
language count, and the 16 fenced RLS tables.

**Absence checks** assert that something is NOT implemented, because several pages say so. They are the
reason this repository stays honest over time: if someone implements the feature tomorrow, the page
becomes a lie and the build must go red rather than stay green.

| Absence check | Page that depends on it |
|---|---|
| `guard_actions` quota is never incremented | Plans §6 |
| `chat` quota is never metered | Plans §6 |
| `per_tool_admission` has exactly one caller | Plans §6 |
| The media tools carrying the dead cap are route-only | Plans §6 |
| `AgentLoop` is built without `tenant=` | Limits §4, Plans §6 |
| `ship_root` has no production caller | Features, Limits |
| Reply `finalize` sends without an idempotency key | Limits §4 |
| `resume_abandoned_approvals` is not wired | Features |

It also enforces house style: no audit header block, no prose narrating the document, em-dash ceiling,
`, not ` density, and a credential-shape scan over every markdown file.

### `scripts/check_links.py`

Walks every markdown file and resolves every relative link and heading anchor. External `http(s)` links
are not fetched; a docs repo should not fail because someone else's server is down.

### `scripts/check_heading_parity.py`

Compares the heading skeleton of every English page against its Indonesian counterpart. A translation
that silently drops a section is worse than no translation, because the index promises parity.

---

## Why the script reads the product

A hardcoded number in a page is a number nobody re-checks. The script reads the real values from
`cirrel-agent` and compares them against what the pages claim, so drift is caught mechanically instead
of by a reader six months later.

It takes one path constant at the top:

```python
PRODUCT = Path(r"D:\freelance\templates\telegram-agent\cirrel-agent")
```

Point that at wherever the product repo lives on your machine.

One nuance worth knowing: limits are read from the **committed** `limits.py` at `git HEAD`, not from the
working tree, because the product working tree carries uncommitted edits. Values that can only be
obtained by importing the package are read from the live tree, and the README names the commit those
numbers describe.

---

## What not to do

- **Do not copy internal plans, backlogs or sprint notes into this repository.** Summarise the outcome;
  keep the working documents in the product repo.
- **Do not add a roadmap.** A feature that is not in the code is not in these pages.
- **Do not soften a limitation.** If something is partial, write "partial" and name the open item.
- **Do not write an unmeasured number.** If you did not read it from the code or a live run, it does not
  go in.
- **Do not quote a stale figure from the product's own docs.** The product's
  `docs/reference/tool-tiers.md` says 92 tools and the registry holds 96; the product's `deploy/DEPLOY.md`
  still warns operators not to run `rls.sql`, which the boot path now runs automatically. Verify against
  code, not against a neighbouring document.
- **Do not add a status header back.** It dates the page instead of informing the reader; the check
  script rejects it.
- **Do not commit credentials, tokens, DSNs or session strings.** The scan is a backstop, not a licence.

---

## Directory layout

```
README.md              English index (primary)
README.id.md           Indonesian index
docs/en/NN-*.md        English pages, numbered
docs/id/NN-*.md        Indonesian pages, same numbers
scripts/               the three verification scripts
```

Numbering is the pairing key: `01` in `en/` and `01` in `id/` are the same page. Do not renumber one side
without the other.
