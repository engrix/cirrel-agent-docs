# FAQ

> **Status:** current
> **Verified against:** `cirrel-agent` @ `f469dd9`, 2026-12-02

Short answers. Where the answer is "no" or "not yet", it says so in the first sentence.

---

### What is Cirrel, in one sentence?

A Telegram management agent — [@cirrelbot](https://t.me/cirrelbot) — that answers, moderates and
organises on behalf of one account owner, and stops to ask before anything irreversible.

---

### Is it a chatbot?

No. It has no companion framing, no personality product, no "chat with an AI" surface. It is aimed at
work that arrives in Telegram. You *can* chat with it — that is just how you give it instructions.

---

### Do I need to install anything?

No. Open [@cirrelbot](https://t.me/cirrelbot) in Telegram and send `/start`.

---

### Which languages does it speak?

Nine UI choices: English, Indonesian, 中文, 日本語, 한국어, Español, Deutsch, Français, and Other. Set with
`/start` or `/language`.

Internally it always works in English — prompts, logs, tool results, history notes. It mirrors the
language of your most recent message in the reply.

---

### What does it cost?

| Plan | Price |
|---|---|
| Free | 0 |
| Guard | 100 ★ / week |
| Pro | 250 ★ / week |
| Bundle | 300 ★ / week |

Plus optional credit top-ups (25/50/100/250/500 Stars, 1 Star = 1 credit, never expire). Prices are
weekly, paid in Telegram Stars. No monthly plan exists yet.

---

### What is a credit?

**One LLM call.** Not one message. A turn that uses five tools costs roughly six credits, because each
tool-loop iteration is a call.

That is the honest unit: the expensive thing is model calls, so the quota counts model calls.

---

### How many messages can I send per day?

Two separate limits apply:

- **Credits** — Free 50, Guard 150, Pro 250, Bundle 300 model calls per day (UTC midnight reset).
- **Chat turns** — Free 15, Guard 100, Pro 300, Bundle 300 per day.

Whichever runs out first stops you. Free is therefore bounded by 15 turns/day, not by 50 credits.

---

### Is there a free trial?

There is a **24-hour free pass** equal to Pro, once per tenant. The old 3-day trial was retired.

Four gates must all pass: never claimed, never paid, currently on `free`, never used the legacy trial.
Not extendable — claim it, use it, done.

---

### Why did it ask me for permission?

Because the action was classified as irreversible or unknown. Messaging a stranger, promising a price,
touching money, creating a bot, changing policy — those pause the turn and send a card.

Tap **Approve** or **Deny**, or use `/approve <id>` / `/deny <id>`. The exact held call runs on
approval — it does not re-think what it meant. And the card expires: unanswered for 24 hours, it is
stalled permanently.

---

### Can I turn the approval prompts off?

Partly. `/controlmode full_control` removes the card for **reversible third-party writes**. These keep
their decision anyway:

- Credentials
- Payments
- Managed bot creation
- Deployment-global operations
- Anything the internal-harm gate denies

Every action that proceeds without a card is written to `full_control_log`, so you get told afterwards.
"No card" means "no interruption", never "no record".

Only the owner (or the person tenant's own id) can change this. A group member cannot disarm it.

---

### Can it read my other chats?

Only on the surfaces where that is actually possible, and it is told which one it is on before every
turn:

- **Group / channel / inline** → no. Bot API has no access.
- **Client DM** → only if a user-account session exists.
- **Secretary Mode** (answering as your own account) → yes, when a session exists.

When the reach is not there, the prompt says so explicitly — including the gap — rather than letting
the model guess. An earlier build got this wrong and produced false refusals; that bug is what the
surface model was built to kill.

---

### Does Secretary Mode work today?

**Not yet.** The code path exists and is tested, but Telegram has not opened Chat Automation for
@cirrelbot. That is a platform rollout, not a switch the product can flip.

The Mini App page says this plainly: it shows Telegram's own walkthrough and offers the one action
that exists — opening @cirrelbot in Telegram. No spinner, no waitlist, no fake "connected" state.

---

### Can it create a bot for me?

Yes — on Guard and above. It stores non-secret metadata only: bot id, username, timestamps. It never
stores the token.

Creating a managed bot is an elevated action: it requires approval in both control modes.

---

### What can it do in a group?

Moderation (Guard and above): ban, unban, mute, unmute, warn, delete, captcha toggle. Plus the normal
message tools — pin, react, forward, poll, media.

It answers when addressed and stays quiet otherwise. Group messages that do not address it do not
start a turn.

---

### Can it send broadcasts?

Yes, on Guard and above, as a metered feature — not as a bulk-messaging product. Guard 100 / Pro 300 /
Bundle 500 sends per day, with an aggregate clamp of 20 sends per second across the whole deployment.

---

### Where does my data live?

In PostgreSQL on the deployment's VPS, one tenant folder per client under `data/tenants/`:

| File | Content |
|---|---|
| `profile.json` | Display name, timezone, connection consent |
| `memory.json` | History, notes, action journal, media ids |
| `languages.json` | Your language pin |
| `reminders.json` | Scheduled reminders |
| `media.sqlite3` | Message ids, file ids, captions |

Secrets are **not** in the database. They live in `.env` on the VPS and are referenced by name.

---

### Can I delete my memory?

Yes — from the Mini App, `POST /api/webapp/memory/purge`. It is audited.

Expired memory claims are **marked**, not deleted, and duplicate claims are merged rather than
accumulating. A claim you can see is a claim with a quote behind it.

---

### How does it decide what to remember?

It writes a **claim** through a tool that requires a verbatim quote from the source. The store
mechanically rejects a quote that is not an exact substring. So "I'll remember that" without a tool
call is a lie the architecture makes hard to tell.

When a fact changes, the new claim supersedes the old one in place — the dated trail is kept, but you
will not get two contradictory memories.

---

### Does it make things up?

It is built so that the specific failure modes are structurally hard:

- **Search:** four explicit states. A miss is reported as a miss. Web results are never ingested into
  your document corpus.
- **Memory:** quote required, mechanically enforced.
- **Reports:** the rule is "no findings within this scope", plus coverage — never a bare "no problems".
- **Time estimates:** there is no duration tool in the system, so the model is told not to estimate.
- **Writes:** resolve → read → write → **re-read to verify**. No claim of a write landing without the
  re-read.

No system is immune to a model error. The difference here is that the guardrails are code, not
politeness.

---

### What happens if the AI provider goes down?

The chain is **Hy4 Flash → DeepSeek V4.1 Flash**, both through one gateway with one client key. If the
head model fails with a *transient* error (408/409/425/429/5xx, timeout, connection reset), the turn
moves to the fallback automatically.

A 4xx error does **not** trigger a switch — a bad request or bad credentials would be rejected by every
model, so switching would only hide the cause.

Without any credentials at all, it falls back to a deterministic local brain and records that in the
audit trail.

---

### Is it open source?

No. Cirrel is a private, closed-source product of Engrix. This documentation repository is public so
users and prospects can evaluate it honestly.

---

### Can I self-host it?

The code is not distributed, so no. The product repo is private.

---

### Why is the documentation in two languages?

English is the primary language of the repo; Indonesian is a full translation, not a summary. Both are
kept in sync, and each document carries a `Verified against:` line with the commit it was checked
against.

If those two disagree, the English version wins and the Indonesian one is a bug — please report it.

---

### A document here contradicts what the bot does. What now?

Open an issue in this repository. Include the document, the section, and what the bot actually did.

The rule this repo runs on: **no claim without a source**. A contradiction means either the docs are
stale or the product drifted — both are worth knowing, and both are fixable.

---

### Where do I report a bug or ask for support?

- Product support: [@engrix](https://t.me/engrix)
- Payment questions: `/paysupport` inside the bot
- Documentation issues: an issue in this repository

---

Back to: [README](../../README.md) · [What Cirrel is](01-what-is-cirrel.md)
