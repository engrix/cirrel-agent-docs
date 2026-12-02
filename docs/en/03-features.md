# Features

Every row carries a status. "Supported" and "works today" are different statements, and the
difference is the point of this page.

| Status | Meaning |
|---|---|
| **live** | Runs in production and is exercised by real traffic |
| **gated** | Implemented and tested, but the precondition does not exist yet |
| **partial** | Works, with a named limitation |
| **dormant** | Code exists and is not reached in the running bot |
| **absent** | Not implemented |

---

## Conversation

| Feature | Status | Note |
|---|---|---|
| Multi-turn conversation | live | 32 turns of history at `173fff3`, compacted past that |
| Streaming draft | live | Edits throttled to ≥1.5 s and ≥24 characters |
| Rich rendering | live | Tables, task lists, LaTeX, code blocks, spoilers, blockquotes |
| Nine languages | live | `en, id, zh, ja, ko, es, de, fr, other`. Model always reads English and mirrors the user |
| Buttons for questions | live | `interaction_ask_user`, 90 s timeout, falls through on expiry |
| Response modes | live | `/mode` selects register, not capability |
| Control modes | live | `/controlmode` selects `approval` or `full_control` |

## Media

| Feature | Status | Note |
|---|---|---|
| Read a photo | live | 6 MB ceiling |
| Read a voice note | live | 12 MB ceiling, transcribed through the gateway |
| Read a PDF | live | 20 MB ceiling, Telegram's bot-side download cap |
| Generate an image | live | 1 credit per call, metered against the daily credit budget |
| Generate a voice note | live | 1 credit per call |
| Album handling | live | 10 photos, 1.2 s debounce, one answer for the group |
| Document delivery | live | Through a per-tenant locker with a hard quota at the write path |

## Telegram operation

| Feature | Status | Note |
|---|---|---|
| Send, edit, delete | live | |
| Pin, unpin | live | |
| React | live | Always-on tool |
| Forward, copy | live | |
| Polls | live | |
| Media groups | live | |
| Venues, contacts, dice | live | |
| Widgets, shared widgets, ephemeral messages | live | Bot API 10.4 surface |
| Managed bots | partial | Lifecycle tools exist; requires the managed-bot flag on the parent bot |
| Stars payments | live | Weekly subscriptions and credit packs |
| Business connection | gated | The code path exists; Secretary Mode is not open for @cirrelbot |
| Chat Automation | gated | Same rollout dependency |
| Bot-to-bot messaging | gated | Requires a BotFather flag |
| Guest mode | gated | Requires a BotFather flag |

## Moderation

| Feature | Status | Note |
|---|---|---|
| Ban, unban, mute, unmute, warn | live | Guard plan and above |
| Delete a message | live | Guard plan and above |
| Join captcha | live | Guard plan and above, with a cooldown table |
| Join request approval | live | Handled on the inbound update |
| Full moderation log | live | Written to `moderation_log`, tenant-scoped |

## Memory

| Feature | Status | Note |
|---|---|---|
| Durable claims | live | Requires a verbatim quote, mechanically rejected otherwise |
| Claim lineage | live | `memory_explain` shows quote, handles, first-seen, what replaced it |
| Supersession | live | A changed fact replaces the old claim in place |
| Conversation memory | live | Per chat, redacted before it reaches a prompt |
| Episode recall | live | `media_recall` and the RAG episode lane |
| Compaction to claims | dormant | Compaction writes notes and an episode, never a claim. B-011 |

## Retrieval

| Feature | Status | Note |
|---|---|---|
| Corpus search | live | Hybrid lexical (`tsvector` + GIN) and semantic (pgvector + HNSW) |
| Four explicit result states | live | `FAILED`, `KB_MISS`, `HIT_WEAK`, `HIT` |
| Citations | live | `[K1]…[KN]` |
| Document ingest and forget | live | Every change is audited |
| Web search | live | Tavily, then Firecrawl, then HTML fallback |
| Web fetch, map, crawl | live | SSRF-guarded at the URL layer |
| HNSW acceleration | partial | The index exists and is healthy; the planner does not choose it at current corpus size. B-012 |

## Scheduling and automation

| Feature | Status | Note |
|---|---|---|
| Reminders | live | Create, list, cancel |
| Morning brief | live | Scheduled digest |
| Broadcast rules | live | Quota-gated per plan |
| Automation rules | live | Quota-gated, with an execution hook |
| History export | live | Dump jobs, quota-gated per plan |

## Execution

| Feature | Status | Note |
|---|---|---|
| Sandboxed bash | live | Daytona on Free and Guard with no network; E2B on Pro and Bundle |
| Persistent workspace | live | 30 min on Free and Guard, 60 min on Pro and Bundle |
| File read, write, list | live | Inside the sandbox only |
| PTY session | live | Same isolation boundary as bash |
| Internet inside the sandbox | partial | Available on Pro and Bundle. Both E2B create paths pass `allow_public_traffic: False`, and the flag reads as inbound exposure rather than egress. **Unconfirmed** |

## Surfaces

| Feature | Status | Note |
|---|---|---|
| Telegram bot | live | Long polling by default |
| Webhook mode | live | Fail-closed: without `CIRREL_WEBHOOK_SECRET` it stays on long polling |
| Mini App | live | Plan, usage, persona, memory, workflows |
| Ops console | live | `127.0.0.1:8787`, never exposed through Caddy |
| Web adapter | absent | Contract in `agent/ports.py` |
| Discord adapter | absent | Namespace reserved |
| WhatsApp, Instagram | absent | Undecided |

## Safety

| Feature | Status | Note |
|---|---|---|
| Approval card on irreversible actions | live | Default mode |
| Monotone risk merge | live | `worst(rule_based, llm_suggested)` in the CLI path |
| Machine-only gate in the bot path | live | `classify_tool_call` takes no LLM input |
| Append-only audit with hash chain | live | Trigger plus SHA-256 plus advisory lock |
| Audit root shipping | **dormant** | `ship_root` has no production caller and no timer. Manual through `run.py audit` |
| Approval resume after restart | **dormant** | `resume_abandoned_approvals` is called only by tests |
| Full-control action log | live | Every uncarded action is recorded |
| Outbound idempotency for chat replies | **absent** | `finalize` sends directly with no key. Duplicate suppression is inbound only |
| Ops console resuming a bot pause | **absent** | The two processes use different approval stores |

## Removed

| Feature | Removed because |
|---|---|
| Per-client Telethon sessions | Owner ruling. No session is stored |
| `uncensored` mode | Folded into the default conduct contract |
| `quick` / `deep` depth selector | Withdrawn; every turn runs the same directive |
| 3-day trial | Replaced by the 24-hour free pass |
| `CIRREL_BACKEND` selector | PostgreSQL is the only backend |
| Windows `.bat` launcher | Deployment moved to a VPS |

---

## Reading the dormant rows

A dormant row is not a bug report. It is a component that exists, is tested, and is not reached by
the running bot. Three of them matter enough to name:

**Audit root shipping.** The hash chain is append-only and atomic. The fourth layer, writing the
chain root outside the database so a full rewrite is detectable, runs only when an operator invokes
it. Without a timer, a full table rewrite between manual runs would not be caught.

**Approval resume.** A pause that is approved after the process restarts is never resumed
automatically. The recovery function exists and its tests pass; nothing calls it in production.

**Ops console approvals.** The console reads the `approvals` table; the bot writes
`turn_checkpoints`. An operator who pauses a turn sees the card in Telegram and not in the console,
and `/api/approve` against a bot checkpoint raises `KeyError`.

---

Next: [Capabilities](04-capabilities.md).
