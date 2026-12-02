# What Cirrel Is

Cirrel is a multi-tenant management agent for Telegram. It answers messages, moderates groups,
runs scheduled work, and asks for approval before doing anything that cannot be undone.

It is built for one operator to serve many accounts from a single deployment. It is a product with
a fixed scope: a chatbot framework, a companion app and a general-purpose assistant are three
different things, and none of them is this.

---

## 1. One deployment, many accounts

Every account is a **tenant**. A tenant owns its own stores, memory, language preference, quota,
credits and audit rows. The deployment serves all of them from one PostgreSQL database and one
process pair.

Three kinds of principal exist, and the difference matters because it decides what a message can
reach:

| Principal | Who | What it can reach |
|---|---|---|
| Owner | The deployment operator, named by `CIRREL_OWNER_ID` | Its own tenant, plus deployment-global operations no other tenant can call |
| Admin | Named in `CIRREL_ADMIN_IDS` | Its own tenant, in both access modes |
| Client | Everyone else | Its own tenant only |

The owner is **one user of the product**, not the subject of it. Persona, language and limits come
from the tenant's own configuration, never from the fact that someone owns the server.

Access mode is chosen once at boot by `CIRREL_ACCESS`:

| Mode | Behaviour |
|---|---|
| `owner` (default) | Only the owner is served. A private deployment behaves exactly as before |
| `public` | Every sender is served as its own client |

Admin is served in both modes and remains a client: it has no path into the owner's data.

---

## 2. What it does

| Capability | Detail |
|---|---|
| Converses | Multi-turn, 32 turns of history at commit `173fff3`, live streaming draft, rich rendering with tables, task lists, LaTeX and code blocks |
| Handles media | Reads photos to 6 MB, voice notes to 12 MB, PDFs to 20 MB; generates images and voice notes within a daily cap |
| Operates Telegram | Send, edit, delete, pin, react, forward, poll, media groups, venues, contacts, dice, widgets, managed bots, Stars payments |
| Moderates | Ban, mute, warn, delete, captcha, join requests — on Guard and above |
| Searches the web | Four tools with layered fallbacks: search, fetch, map, crawl |
| Searches your corpus | Hybrid lexical and semantic retrieval over documents you control, with four explicit result states |
| Remembers | Durable claims, each backed by a verbatim quote, with lineage and supersession |
| Schedules | Reminders, morning brief, broadcast rules, automation rules, history export |
| Runs code | Sandboxed execution: Daytona with no network on Free and Guard, E2B with network on Pro and Bundle |
| Shows its state | A Telegram Mini App for plan, usage, persona, memory and workflows; an ops console on localhost for approvals and audit |

The full inventory is in [Capabilities](04-capabilities.md).

---

## 3. Three things it refuses to do

These are enforced in code.

### Invent a search result

Retrieval returns one of four explicit states, and two of them are failures:

| State | Meaning |
|---|---|
| `FAILED` | The evidence engine itself broke |
| `KB_MISS` | The corpus has no match |
| `HIT_WEAK` | Lexical evidence only, no semantic confirmation |
| `HIT` | Reranked, with citations `[K1]…[KN]` |

`FAILED` is not `KB_MISS`. Neither one becomes an answer. Web results are never ingested into the
corpus, so a stale page cannot quietly become "your own documents".

### Claim a memory it did not write

`memory_write_claim` requires a **verbatim quote** from the source. The store mechanically rejects
any quote that is not an exact substring. Saying "I'll remember that" without a tool call is
therefore a claim the architecture makes difficult to make.

When a fact changes, the new claim **supersedes** the old one in place instead of appending a
contradictory twin. `memory_explain` shows the provenance: the quote, the evidence handles, when it
was first seen, and what replaced it.

### Estimate how long work will take

There is no tool in the system that measures duration. Any time estimate would be invented, so the
agent states what it is doing now instead of guessing when it will finish.

---

## 4. What it deliberately is not

| Not this | Why |
|---|---|
| A companion or persona product | There is no personality layer, no character, no "chat with an AI" surface. The prompt defines conduct and leaves character undefined |
| An autonomous agent that acts first | The default mode pauses on anything irreversible. Autonomy is a setting the operator turns on deliberately |
| A platform | No web adapter, no Discord adapter, no WhatsApp adapter. The contracts exist; the implementations do not |
| A framework for other developers | It is one product with one operator. There is no plugin API and no SDK |
| A replacement for a human moderator | It handles routine moderation and escalates the rest. It does not adjudicate disputes |

---

## 5. Current state

Version 0.1.0, in beta.

The codebase is 350 Python modules and 65.780 lines in the backend, 69 tracked frontend files and
37.113 lines, and 240 test files and 56.025 lines. The suite runs 3146 passing tests and 12
failing ones. Zero mandatory runtime dependencies: a 1 GB VPS runs `python run.py` with no
`pip install`.

What is finished and what is not is stated per feature in [Features](03-features.md), and the
defects are enumerated in [Limits](06-limits.md).

---

Next: [Getting Started](02-getting-started.md).
