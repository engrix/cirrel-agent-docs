# Cirrel

Cirrel is a multi-tenant management agent that runs on Telegram. One deployment serves many
accounts; each account is a tenant with its own stores, memory, quota and credits. It reads what
arrives, answers, moderates, and stops to ask before anything that cannot be undone.

The bot is **[@cirrelbot](https://t.me/cirrelbot)**, built and operated by **Engrix**
([@engrix](https://t.me/engrix) · [github.com/engrix](https://github.com/engrix)).

**Status: beta, version 0.1.0.** The product runs against real Telegram traffic on a single VPS
and it is not finished. Every known gap is written down in [Limits](docs/en/06-limits.md) rather
than left for a buyer to discover.

---

## What is measured

Every number below was read from the product repository at commit `173fff3`. The script
[`scripts/verify_claims.py`](scripts/verify_claims.py) re-reads them from the product source and
fails when a page drifts.

| | |
|---|---|
| Python, backend | 350 modules, 65.780 lines |
| Python, tests | 240 tracked files, 56.025 lines |
| Frontend | 69 tracked files, 37.113 lines (React Mini App) |
| Test suite, last full run | 3146 passed, 12 failed, 4 skipped, 1 xfailed, 735 subtests, 25m 37s |
| Registry tools | 96, plus 4 route-only offers |
| Tool drawers | 28 drawers over 6 domains, 12 tools always on |
| Database tables | 47 created, 16 fenced by row-level security |
| Commits | 218 |
| Mandatory runtime dependencies | 0 |
| Deployment | 2 systemd services, 1 VPS, PostgreSQL 16 + pgvector |

The 12 failures are not hidden. They are listed by name with their causes in
[Limits](docs/en/06-limits.md).

---

## How a turn works

```
Telegram  ──►  long poll  ──►  dedupe  ──►  tenant resolve  ──►  quota
                                                                    │
                              ┌─────────────────────────────────────┘
                              ▼
                        agent loop  ──►  model  ──►  tool call
                              │                          │
                              │                    gate: auto / approval / deny
                              │                          │
                              ▼                          ▼
                        audit trail              execute, or pause with a card
                    (append-only, hash chain)
```

Two properties are enforced by code rather than by prompt.

**A model cannot lower the risk of an action.** The gate classifies the tool call itself, using the
same enums the rest of the system uses. Where the model's opinion is merged in, it is merged with
`worst(rule_based, llm_suggested)`, so it can only make the decision stricter. That is testable as
a truth table without invoking a model.

**The audit trail cannot be edited.** A database trigger rejects `UPDATE` and `DELETE`; each row
stores the SHA-256 of the previous row, so rewriting one breaks the chain; the append takes an
advisory transaction lock, so two processes cannot fork the chain.

---

## Plans

Four plans, billed in Telegram Stars, weekly.

| Plan | Stars / week | Credits / day | Context window | Sandbox |
|---|---|---|---|---|
| Free | 0 | 50 | 200k tokens | Daytona, no network |
| Guard | 100 | 150 | 750k tokens | Daytona, no network |
| Pro | 250 | 250 | 750k tokens | E2B, 60 min |
| Bundle | 300 | 300 | 750k tokens | E2B, 60 min |

A credit is one model call. Credits also buy images and voice notes. A new account gets one
24-hour pass at the Pro plan, once, with no payment method attached.

What each plan unlocks, and which advertised limits are not yet enforced, is in
[Plans and Billing](docs/en/05-plans-and-billing.md). That page states plainly that three of the
advertised quotas are displayed in the Mini App but never metered.

---

## Documentation

English is the primary language. Indonesian is a full translation of every page.

| # | Page | What it covers |
|---|---|---|
| 1 | [What Cirrel Is](docs/en/01-what-is-cirrel.md) | The design, what it deliberately is not, and what it refuses to do |
| 2 | [Getting Started](docs/en/02-getting-started.md) | @cirrelbot: first contact, languages, the nine commands, control modes, approvals |
| 3 | [Features](docs/en/03-features.md) | Every feature with a status: live, gated, dormant, partial, absent |
| 4 | [Capabilities](docs/en/04-capabilities.md) | 96 registry tools, 4 route offers, 28 drawers, 6 domains, 12 always-on |
| 5 | [Plans and Billing](docs/en/05-plans-and-billing.md) | Free/Guard/Pro/Bundle, credits, quotas, Stars, the 24-hour pass, what is not enforced |
| 6 | [Limits](docs/en/06-limits.md) | Hard limits, platform limits, open defects, the 12 failing tests, removed features |
| 7 | [Architecture](docs/en/07-architecture.md) | Both paths, the gate, the audit chain, storage, model chain, deployment |
| 8 | [FAQ](docs/en/08-faq.md) | Short answers to the questions people actually ask |

Indonesian: [`docs/id/`](docs/id/). One page per English page, same numbering, checked by the same
script.

---

## Using it

1. Open [@cirrelbot](https://t.me/cirrelbot) and send `/start`.
2. Pick one of nine languages.
3. Ask it something. There is no command syntax to learn; `/help` lists the nine commands if you
   want them.

The default control mode is `approval`. Anything irreversible pauses and sends a card with Approve
and Deny. `/controlmode full_control` removes the card for reversible third-party writes and keeps
it for payments, managed-bot creation and deployment-global operations. Every action that runs
without a card is written to `full_control_log`, so "no card" means "no interruption" and still
leaves a record.

Full walkthrough: [Getting Started](docs/en/02-getting-started.md).

---

## What is not in this repository

- **No product code.** Cirrel is closed source. This repository is documentation.
- **No credentials, tokens or DSNs.** The verification script scans every page for
  credential-shaped strings and fails if one appears.
- **No roadmap.** A feature that is not in the code is not in these pages.
- **No invented benchmarks.** There is no latency figure, no accuracy score and no cost-per-task
  number here, because none has been measured. The benchmark plan lives in the product backlog,
  not in this repository.

---

## Support

- Product support: [@engrix](https://t.me/engrix)
- Payments and billing: `/paysupport` inside the bot
- Documentation errors: open an issue in this repository
