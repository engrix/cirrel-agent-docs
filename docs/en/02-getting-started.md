# Getting Started

> **Status:** current
> **Verified against:** `cirrel-agent` @ `f469dd9`, 2026-12-02
> **Sources:** `backend/src/cirrel/branding.py`, `transport/telegram/commands.py`,
> `prompt/texts.py::bot_commands`, `i18n/languages.py`, `i18n/modes.py`,
> `tools/control_modes.py`, `tenant/access.py`

---

## 1. Open the bot

**[@cirrelbot](https://t.me/cirrelbot)** — tap start, or send `/start`.

What happens next depends on how the deployment is configured:

| `CIRREL_ACCESS` | Who gets served |
|---|---|
| `owner` (default) | Only the deployment owner, plus any ids in `CIRREL_ADMIN_IDS`. Everyone else gets a single polite refusal and nothing else — no record, no tenant, no turn. |
| `public` | Any sender. Each person becomes their own isolated tenant with their own history, memory and quota. The owner keeps his own tenant and remains the only identity that can ask about the system itself. |

Admins (`CIRREL_ADMIN_IDS`) are served in **both** modes, but an admin is a *client*, never the
owner: their own tenant, no reach into the owner's data, no system questions.

If you get "This bot is private: only its owner can use it." — that is the `owner` mode working as
designed, not a bug.

---

## 2. Pick a language

`/start` and `/language` both send the language picker:

English · Indonesia · 中文 · 日本語 · 한국어 · Español · Deutsch · Français · **Other**

- The choice is stored **per tenant**, in `data/tenants/<tenant>/languages.json`.
- Picking **Other** asks you to type the language name. That free text is used as a UI label only —
  it never becomes an instruction to the model.
- Internally the model always works in English: prompts, logs, tool results and history notes are
  English. It mirrors the language of your most recent message for the reply itself.
- `/language id` (or any code) switches directly without the picker.
- The catalogue lives in `backend/src/cirrel/i18n/locales/*.json`; `en.json` is the baseline and the
  fallback. Adding a language is one entry in `i18n/languages.py` plus one JSON file, and a test
  enforces key parity so a half-translated locale cannot ship.

---

## 3. Commands

These are the commands the bot registers with Telegram. `/help` renders this list live from
`getMyCommands`, so it always matches what is actually installed.

| Command | What it does |
|---|---|
| `/start` | Opens the language picker (or the onboarding menu on first contact) |
| `/language` | Same picker; `/language <code>` switches directly |
| `/help` | Commands, rendering capabilities, media abilities, the tool-domain menu, and the always-on core |
| `/mode` | Shows or sets the response mode |
| `/controlmode` | Shows or sets the approval mode (`approval` or `full_control`) |
| `/id` | Prints the raw chat object — useful for support and for finding a chat id |
| `/clear` | Forgets this chat's history and resets its language |
| `/stars` | Shows your Stars payment total |
| `/paysupport` | Routes payment questions to the owner's support contact |
| `/approve <id>` | Approves a pending action |
| `/deny <id>` | Denies a pending action |

### About `/mode`

There is exactly **one** response mode: `single`. Every turn runs the same working directive, and the
answer is as long as the task actually needs.

Older builds had `normal`, `uncensored`, `quick`, `deep`, `quick_uncen`, `deep_uncen`. Those names
still resolve — they are normalised to `single` on read and on write — so a chat that selected a mode
before the consolidation keeps working without a migration. They are **alias keys, not live modes**.

Tone is not a mode. Depth is not a mode. The attempt-first stance that used to live in an
"uncensored" mode is now the default persona contract.

### About `/controlmode`

Two modes, stored per tenant:

| Mode | Behaviour |
|---|---|
| `approval` (**default**) | Every risky outbound action pauses the turn and sends an approval card to the principal. |
| `full_control` | Reversible third-party writes proceed **without** the card. The gate stays active: credentials, payments, managed-bot creation and deployment-global operations keep their decision, and every proceeding action is written to `full_control_log` so you are told afterwards. |

`full` is accepted as an input alias and normalised to `full_control`. An unknown or unreadable
stored value is read as `approval` — fail closed, never fail open.

**Who may change it:** only the deployment owner, or the person tenant's own id. A group member or a
third party in a secretary thread cannot disarm the approval gate for someone else's tenant. Chat
and group tenants have no single authenticable principal, so they are refused rather than guessed.

---

## 4. Talk to it normally

There is no special syntax. You send a message; it answers.

What it can see in a turn: the last 32 turns of this chat (`DEFAULT_HISTORY_CAP`), a persisted
action journal of the last 40 actions, durable memory claims about you, and any reminder you
scheduled. That is the context window — not an unlimited transcript.

You can send:

- **Text** — a question, a task, a request to change something in the chat.
- **A photo** — it can look at it. Photos up to 6 MB; larger ones are refused honestly rather than
  silently truncated.
- **A voice note** — up to 12 MB, transcribed then answered.
- **A PDF** — up to 20 MB, text extracted then answered. The 20 MB cap is Telegram's own bot download
  limit, not an arbitrary choice.
- **An album** — up to 10 photos; it waits 1.2 s for the rest of the group so it answers once, not
  ten times.

While it works, you see a **live draft** that fills in progressively, with a native **Stop** button.
Pressing Stop ends the generation and sends an explicit "stopped" message — it does not leave a
half-finished stream hanging.

---

## 5. Approvals

When an action needs permission, the turn **pauses** — it does not continue in the background and
it does not quietly skip the action.

You get a card describing what it wants to do, with **Approve** and **Deny** buttons. You can also
answer with `/approve <id>` or `/deny <id>`.

Three properties worth knowing:

1. **The exact call is held, not re-rolled.** On approval, the stored tool call is executed as-is.
   The model does not get a second attempt to decide what it meant.
2. **Single-shot.** A checkpoint can be decided once. A second tap cannot execute it twice.
3. **It expires.** An unanswered card older than 24 hours is marked `STALLED` by a sweep, and a
   stalled action can never be resumed. Fail closed.

`ASK_TIMEOUT` for interactive buttons is **90 seconds** — deliberately short. A button that blocks a
worker thread for four minutes is worse than a button that expires and lets the turn continue
honestly.

---

## 6. What to try first

A short sequence that exercises the main surfaces:

1. `/start` → pick your language.
2. Ask something that needs a live fact: *"what is the current price of X"* — watch it use a web tool.
3. Send a photo and ask what is in it.
4. Ask it to *"remind me tomorrow at 9 to send the invoice"* — that is a scheduled reminder, not a
   note to itself.
5. Ask it to do something in another chat — that should produce an approval card, not an action.
6. Send `/controlmode` to see which mode you are in before you change it.

If any of those behaves differently from this description, that is worth reporting — the docs claim
these paths exist and are exercised by tests.

---

## 7. If you are the operator

Deployment is not a user-facing concern, but two facts matter even for users:

- The bot and the Mini App are **two separate processes** on one VPS: `cirrel-bot.service` (Telegram
  long-poll) and `cirrel-ops.service` (HTTP server on `127.0.0.1:8787`). Caddy exposes only
  `/miniapp`, `/miniapp.html` and `/api/webapp/*` — the ops console is never reachable from outside.
- Storage is **PostgreSQL only**. There is no backend selector any more; a boot that still names
  another backend is refused rather than silently downgraded.

Full deployment steps live in the product repo (`deploy/DEPLOY.md`) and are out of scope here.

---

Next: [Features](03-features.md) — what actually exists, with a status per feature.
