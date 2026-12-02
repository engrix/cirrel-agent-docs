# Cirrel

Cirrel is a management agent for Telegram. It reads what arrives in an account, answers and moderates,
and stops to ask before it does anything that cannot be undone.

The bot is **[@cirrelbot](https://t.me/cirrelbot)**. Built and operated by **Engrix**
([@engrix](https://t.me/engrix) · [github.com/engrix](https://github.com/engrix)).

```
You        →  @cirrelbot  →  reads the chat, picks the tools, answers
                            ↓
                        approval card, when the action is irreversible
                            ↓
                        audit trail with a hash chain
```

---

## What it does

| | |
|---|---|
| Answers in chat | Multi-turn conversation with 32 turns of history, a live streaming draft, and rich rendering — tables, task lists, LaTeX, code blocks |
| Works with media | Reads photos (6 MB), voice notes (12 MB) and PDFs (20 MB); generates images and voice notes on a daily cap |
| Operates Telegram | Send, edit, delete, pin, react, forward, poll, media groups, venues, contacts, dice, widgets |
| Moderates groups | Ban, mute, warn, delete, captcha — on Guard and above |
| Searches outside | Web search with layered fallbacks, fetch, site map, crawl |
| Searches your documents | Hybrid lexical + semantic retrieval over a corpus you control, with four explicit states so a miss is reported as a miss |
| Remembers | Durable claims, each one backed by a verbatim quote from the source, with lineage and supersession |
| Schedules | Reminders, morning brief, broadcast rules, automation rules, history export |
| Runs commands | Sandboxed execution through E2B, one-shot or a 30-minute workspace |
| Shows its own state | Telegram Mini App for plan, usage, persona, memory and workflows; a localhost ops console for approvals and audit |

A full inventory of the 100 callable actions is in [Capabilities](docs/en/04-capabilities.md).

---

## Quick facts

| | |
|---|---|
| Product | Cirrel — management agent for Telegram |
| Bot | [@cirrelbot](https://t.me/cirrelbot) |
| Vendor | Engrix |
| Runtime | Python 3.11+, no mandatory third-party dependencies, PostgreSQL |
| Deployment | Two systemd services on one VPS behind Caddy |
| Interface | Telegram chat (primary), Telegram Mini App, localhost ops console |
| Plans | Free · Guard 100★/week · Pro 250★/week · Bundle 300★/week |
| Languages | English, Indonesian, 中文, 日本語, 한국어, Español, Deutsch, Français, Other |

---

## Documentation

English is the primary language. Indonesian is a full translation, not a summary.

| # | Page | What it covers |
|---|---|---|
| 1 | [What Cirrel Is](docs/en/01-what-is-cirrel.md) | The design, what it deliberately is not, and the three things it does not do |
| 2 | [Getting Started](docs/en/02-getting-started.md) | @cirrelbot: first contact, languages, commands, control modes, approvals |
| 3 | [Features](docs/en/03-features.md) | Every feature with a status — live, gated, dormant, partial, absent |
| 4 | [Capabilities](docs/en/04-capabilities.md) | The 100 callable actions, 8 domains, 30 drawers, 11 always-on tools |
| 5 | [Plans and Billing](docs/en/05-plans-and-billing.md) | Free/Guard/Pro/Bundle, credits, quotas, Stars, the 24-hour free pass |
| 6 | [Limits](docs/en/06-limits.md) | Hard limits, platform limits, open gaps, behaviour the code forbids |
| 7 | [Architecture](docs/en/07-architecture.md) | Two paths, nine-stage pipeline, six surfaces, storage, model chain, audit |
| 8 | [FAQ](docs/en/08-faq.md) | Short answers to the questions people actually ask |

Indonesian: [`docs/id/`](docs/id/) — one page per English page.

---

## Using it

1. Open [@cirrelbot](https://t.me/cirrelbot) and send `/start`.
2. Pick a language.
3. Ask it something. There is no command syntax to learn — `/help` lists the nine commands if you want
   them.

The default control mode is `approval`: anything irreversible pauses and sends you a card with Approve
and Deny. `/controlmode full_control` removes the card for reversible third-party writes, and keeps it
for credentials, payments, bot creation and deployment-global operations.

Full walkthrough: [Getting Started](docs/en/02-getting-started.md).

---

## What is not in this repository

- **No product code.** Cirrel is closed source.
- **No credentials, tokens or DSNs.**
- **No roadmap.** A feature that is not in the code is not in these pages.
- **No unmeasured benchmarks.** Every number here was read from the product code or a live probe, and
  `scripts/verify_claims.py` re-reads those values from the product repo and compares them against the
  pages.

---

## Support

- Product support: [@engrix](https://t.me/engrix)
- Payments and billing: `/paysupport` inside the bot
- Documentation issues: open an issue in this repository
