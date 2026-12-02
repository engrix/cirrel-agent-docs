# Getting Started

## 1. Open the bot

**[@cirrelbot](https://t.me/cirrelbot)**: tap start, or send `/start`.

What happens next depends on how the deployment is configured.

| `CIRREL_ACCESS` | Who gets served |
|---|---|
| `owner` (default) | Only the deployment owner, plus any ids in `CIRREL_ADMIN_IDS`. Anyone else gets one polite refusal and nothing else: no record, no tenant, no turn |
| `public` | Any sender. Each person becomes their own isolated tenant with their own history, memory and quota |

Admins are served in both modes, but an admin is a client, not the owner: its own tenant, no reach
into the owner's data.

"This bot is private: only its owner can use it" is `owner` mode working as designed.

---

## 2. Pick a language

`/start` and `/language` both send the language picker:

English · Indonesia · 中文 · 日本語 · 한국어 · Español · Deutsch · Français · Other

- The choice is stored per tenant, in `data/tenants/<tenant>/languages.json`.
- Picking **Other** asks you to type a language name. That free text becomes a UI label only. It
  never becomes an instruction to the model.
- Internally the model works in English: prompts, logs, tool results and history notes are English.
  It mirrors the language of your most recent message in the reply itself.
- `/language id` switches directly without the picker.
- The catalogue lives in `backend/src/cirrel/i18n/locales/*.json`, with `en.json` as the baseline and
  the fallback. Adding a language is one entry in `i18n/languages.py` plus one JSON file, and a test
  enforces key parity so a half-translated locale cannot ship.

---

## 3. Commands

Nine commands are registered in the bot's Telegram menu. `/help` renders that list live from
`getMyCommands`, so it always matches what is installed.

| Command | What it does |
|---|---|
| `/start` | Opens the language picker, or the onboarding menu on first contact |
| `/language` | The same picker. `/language <code>` switches directly |
| `/help` | Commands, rendering capabilities, media abilities, the tool-domain menu, the always-on core |
| `/mode` | Shows or sets the response mode |
| `/controlmode` | Shows or sets the approval mode |
| `/id` | Prints the raw chat object, useful for support and for finding a chat id |
| `/clear` | Forgets this chat's history and resets its language |
| `/stars` | Shows your Stars payment total |
| `/paysupport` | Routes payment questions to the support contact |

Two more are handled but deliberately absent from the menu, because they are typed in response to a
specific card:

| Command | What it does |
|---|---|
| `/approve <id>` | Approves a pending action |
| `/deny <id>` | Denies a pending action |

### About `/mode`

There is exactly one response mode: `single`. Every turn runs the same working directive, and the
answer is as long as the task needs.

Older builds had `normal`, `uncensored`, `quick`, `deep`, `quick_uncen` and `deep_uncen`. Those names
still resolve because they are normalised to `single` on read and on write, so a chat that selected a
mode before the consolidation keeps working without a migration. They are alias keys, not live modes.

Tone is not a mode, and depth is not a mode. The attempt-first stance that used to live in an
"uncensored" mode is now part of the default conduct contract.

### About `/controlmode`

Two modes, stored per tenant.

| Mode | Behaviour |
|---|---|
| `approval` (default) | Every risky outbound action pauses the turn and sends a card to the principal |
| `full_control` | Reversible third-party writes proceed without the card. The floor stays: credentials, payments, managed-bot creation and deployment-global operations keep their decision, and every action that proceeds is written to `full_control_log` |

`full` is accepted as an input alias and normalised to `full_control`. An unknown or unreadable
stored value reads as `approval`, so the failure direction is closed.

**Who may change it:** the deployment owner, or the person tenant's own id. A group member cannot
disarm the approval gate for someone else's tenant. Chat and group tenants have no single
authenticable principal, so they are refused rather than guessed.

`full_control` has a known gap: shell and file execution classify as auto in both modes, with no
card. It is listed in [Limits](06-limits.md#6-safety-limits-that-stay-on-in-full-control).

---

## 4. Talking to it

There is no special syntax. You send a message and it answers.

What it sees in a turn: the last 32 turns of this chat, a persisted journal of the last 40 actions,
durable memory claims about you, and any reminder you scheduled. That is the whole context; the transcript is not unlimited.

| You send | It does |
|---|---|
| Text | Answers, or acts |
| A photo up to 6 MB | Looks at it. Larger files are refused rather than silently truncated |
| A voice note up to 12 MB | Transcribes, then answers |
| A PDF up to 20 MB | Extracts text, then answers. The cap is Telegram's bot-side download limit |
| An album of up to 10 photos | Waits 1.2 s for the rest of the group, then answers once |

While it works you see a live draft that fills in progressively, with a native **Stop** button. Stop
ends the generation and sends an explicit "stopped" message rather than leaving a half-finished
stream open.

---

## 5. Approvals

When an action needs permission, the turn pauses. It does not continue in the background, and it
does not quietly skip the action.

You get a card describing what it wants to do, with **Approve** and **Deny** buttons. `/approve <id>`
and `/deny <id>` do the same thing.

Three properties of the approval flow:

**The exact call is held.** On approval, the stored tool call executes as-is. The model gets no
second attempt to decide what it meant.

**Single-shot.** A checkpoint can be decided once. A second tap cannot execute it twice.

**It expires.** An unanswered card older than 24 hours is marked `STALLED` by a sweep, and a stalled
action can never be resumed. Interactive buttons time out at 90 seconds.

What the gate does not cover is worth knowing before you rely on it. Shell and file execution run
without a card in either mode. That is a defect, and it is documented in
[Limits](06-limits.md).

---

## 6. What to try first

A short sequence that exercises the main surfaces:

1. `/start`, then pick your language.
2. Ask something that needs a live fact, and watch it reach for a web tool.
3. Send a photo and ask what is in it.
4. Ask it to remind you tomorrow at nine. That schedules a reminder that will fire on its own.
5. Ask it to do something in another chat. That produces an approval card and waits.
6. Send `/controlmode` to see which mode you are in before changing it.

If one of those behaves differently from this description, that is a bug worth reporting.

---

## 7. If you run the deployment

Two facts matter even for users who never touch a server.

The bot and the Mini App are two separate processes on one VPS: `cirrel-bot.service` for the
Telegram long poll, and `cirrel-ops.service` for the HTTP server on `127.0.0.1:8787`. Caddy exposes
only `/miniapp`, `/miniapp.html`, `/api/webapp/*` and `/api/skills/*`. The ops console is never
reachable from outside.

Storage is PostgreSQL only. There is no backend selector; a boot that still names another backend is
refused rather than silently downgraded.

Full deployment steps live in the product repository under `deploy/DEPLOY.md` and are out of scope
here.

---

Next: [Features](03-features.md).
