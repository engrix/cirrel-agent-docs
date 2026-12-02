# Cirrel — Documentation

> **Status:** current
> **Verified against:** `cirrel-agent` @ `f469dd9` (branch `feat/jarvis-closure-f0-f6`), 2026-12-02
> **Languages:** [English](README.md) · [Bahasa Indonesia](README.id.md)

Public documentation for **Cirrel** — a Telegram management agent that answers, moderates and
organises on behalf of one account owner, with an approval gate in front of anything irreversible.

The bot is **[@cirrelbot](https://t.me/cirrelbot)**. It is built and operated by **Engrix**
([@engrix](https://t.me/engrix) · [github.com/engrix](https://github.com/engrix)).

---

## What this repo is

This is a **documentation-only** repository. No product code lives here.

Everything written here is traceable to the source repository — either to a file path in
`cirrel-agent` or to a value read directly from its code. Where a capability is partial,
unreleased, or blocked by Telegram itself, the document says so instead of implying it works.
The point of this repo is that a reader can trust it without reading 100k lines of Python.

| | |
|---|---|
| Product | Cirrel — management agent for Telegram |
| Bot | [@cirrelbot](https://t.me/cirrelbot) |
| Vendor | Engrix |
| Runtime | Python 3.11+, zero mandatory dependencies, PostgreSQL |
| Deployment | Two systemd services on one VPS behind Caddy |
| Interface | Telegram chat (primary) + Telegram Mini App + localhost ops console |

---

## Read the docs

English is the primary language; Indonesian is a full translation, not a summary.

| # | Document | What it answers |
|---|---|---|
| 1 | [What Cirrel is](docs/en/01-what-is-cirrel.md) | The concept, the design principles, and what it deliberately is **not** |
| 2 | [Getting started](docs/en/02-getting-started.md) | How to actually use @cirrelbot: first contact, commands, language, control modes |
| 3 | [Features](docs/en/03-features.md) | Every feature that exists, grouped by job, with an honest status column |
| 4 | [Capabilities](docs/en/04-capabilities.md) | The 100 callable actions, the 8 tool domains, and how the drawer system works |
| 5 | [Plans and billing](docs/en/05-plans-and-billing.md) | Free/Guard/Pro/Bundle, credits, daily quotas, Stars pricing, the 24h free pass |
| 6 | [Limits and honesty](docs/en/06-limits-and-honesty.md) | Hard limits, known gaps, and the things Cirrel will refuse to claim |
| 7 | [Architecture](docs/en/07-architecture.md) | How it is built, why, and what runs where |
| 8 | [FAQ](docs/en/08-faq.md) | Short answers to the questions people actually ask |

Versi Indonesia: [`docs/id/`](docs/id/) — 1:1 dengan versi Inggris.

---

## The one-paragraph summary

Cirrel is not a chatbot you chat *with*. It is an agent you point at **your own Telegram account's
work**: it reads what arrives, decides the routine things, and interrupts you only when a decision
is genuinely yours. Anything irreversible — messaging a stranger, promising a price, touching money,
changing its own policy — stops and asks. Every action it takes lands in an append-only audit trail
with a hash chain, so "what did it do while I was away" has a factual answer rather than a summary
written by the same model that did the work.

That is the design intent. Whether a specific feature is live today is a separate question, and
[Features](docs/en/03-features.md) answers it per feature with a status, not with marketing.

---

## Keeping this documentation true

Documentation that drifts is worse than no documentation, so this repo has one rule:

> **No claim without a source.** Every non-obvious statement in `docs/` names the file, constant or
> command it came from.

When the product changes:

1. Re-read the source (`README.md`, `docs/reference/*.md`, `config/limits.py`,
   `billing/entitlements.py`, `billing/subscription.py`, `tools/_registry.py` in `cirrel-agent`).
2. Update the English document first — it is the source of truth for this repo.
3. Mirror the same change into the Indonesian document. Same structure, same numbers.
4. Bump the `Verified against:` line at the top of the file you touched, with the new commit short
   SHA and date.
5. Update both `README.md` and `README.id.md` if the document map changed.

A document whose `Verified against:` line is older than the code it describes is a **draft**, and
should be treated as one.

---

## What is deliberately not here

- **No credentials, tokens, DSNs or session strings.** Ever, in any file.
- **No internal plans, backlogs or sprint notes.** Those live in the product repo.
- **No roadmap promises.** A feature that is not in the code is not in these documents.
- **No benchmark numbers that were not measured.** If a number appears, it was read from the code
  or from a live probe.

---

## Licence and contact

Cirrel is a private, closed-source product of Engrix. This documentation is published so users and
prospects can evaluate it honestly.

- Support: [@engrix](https://t.me/engrix)
- Payments and billing questions: use `/paysupport` inside the bot
- Issues with the documentation itself: open an issue in this repository
