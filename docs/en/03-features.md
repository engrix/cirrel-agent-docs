# Features

Every row carries a status, because "we support that" and "that works today" are different statements.

| Status | Meaning |
|---|---|
| **live** | Wired end to end, reachable by a user, exercised by tests |
| **live, gated** | Works, but only on a plan that includes it, or only for the owner/admin |
| **built, dormant** | Code is complete and tested, but the external precondition does not exist yet |
| **partial** | Works with a documented limitation that is not going away soon |
| **absent** | Not built. Listed so nobody has to guess |

---

## 1. Conversation

| Feature | Status | Notes |
|---|---|---|
| Multi-turn chat with history | **live** | 32 turns per chat (`DEFAULT_HISTORY_CAP`) plus a 40-entry action journal re-injected every turn |
| Live streaming draft with Stop button | **live** | Draft edits throttled to 1.5 s and ≥24 chars added, so the reader sees progress instead of flicker. Stop sends an explicit stopped message |
| Auto context compaction | **live** | Fires at 0.7 of the tier window, or when the bounded turn window hits 0.5 of the history cap — never "every N rounds" |
| Per-plan context window | **live** | Free 200k tokens, Guard/Pro/Bundle 750k (`config/tier_config.py`). Values are DB-overridable per tier |
| Rich message rendering | **live** | Markdown → Telegram Rich Message: tables, alignment, task lists, emoji callouts, spoilers, footnotes, LaTeX, labelled code blocks. Measured live against @cirrelbot in 4 probe rounds / 119 calls |
| Nine-language UI | **live** | en, id, zh, ja, ko, es, de, fr, other. The model works in English and mirrors your language |
| Photo / voice / PDF understanding | **live** | 6 MB photo, 12 MB audio, 20 MB PDF caps; over-limit files are refused, not truncated |
| Album handling | **live** | Up to 10 photos, 1.2 s debounce so one album produces one answer |
| Inline mode | **live** | The answer appears where the user pastes it, never in the asking chat |

---

## 2. Memory

| Feature | Status | Notes |
|---|---|---|
| Durable memory claims | **live** | `memory_write_claim` requires a **verbatim quote** from the source. A claim without a quote is mechanically rejected |
| Claim lineage | **live** | `memory_explain` shows where a remembered fact came from: quote, evidence, first-seen, and what replaced it |
| Claim supersession | **live** | A changed fact supersedes the old claim in place instead of appending a contradiction. The dated trail is kept |
| Automatic memory upkeep | **live** | Expired claims are **marked**, not deleted; twins are merged instead of accumulating; the bank is rebuilt; orphans are swept. Runs only when there is a change |
| Per-chat history | **live** | Stored in `data/tenants/<tenant>/memory.json`, one folder per client |
| Purge my memory | **live** | Available from the Mini App (`/api/webapp/memory/purge`), audited |
| Semantic memory per profile (Qdrant) | **absent** | Postponed. PostgreSQL + pgvector covers the measured need; a separate vector service was judged over-engineering for a 1 GB VPS |

---

## 3. Tools and automation

| Feature | Status | Notes |
|---|---|---|
| 100 callable actions | **live** | 96 registry tools + 4 route-only offers. See [Capabilities](04-capabilities.md) |
| Tool drawers (8 domains, 30 categories) | **live** | The model sees 11 core tools always; the rest open on demand, max 5 per drawer. Reduces selection bias from 74 competing schemas to a short menu |
| Reminders | **live** | `reminder_schedule`, `reminder_list`, `reminder_cancel`. Delivered by a worker that walks every opened tenant, so one client's reminder fires in that client's scope |
| Morning brief | **live, off by default** | Deterministic composer, not a model call. Only sends when you switch it on. Empty prompt = skip with a log line. A missing timezone falls back to `Asia/Jakarta` and says so |
| Proactive handoffs | **live, off by default** | Background work writes an offer; it appears next turn as something you can send, cancel or ignore. Ignoring is a valid outcome, not pending work |
| Broadcast rules | **live, gated** | Guard and above. Aggregate clamp 20 sends/second, held-row deadline, metered daily |
| Automation rules (trigger → action) | **live, gated** | Guard and above. Backend v1 supports daily and weekly schedule triggers only — a per-message trigger shows disabled with a note |
| Dump jobs (history export) | **live, gated** | Guard and above. Paged job with escrow Stars and refunds |
| Skills (on-demand playbooks) | **live** | 13 shipped skills loaded with `skill_load`. They are **data**, not prompt law — the loader exists so the model can read a procedure before claiming it does not know one |
| Sandboxed command execution | **live, optional** | E2B-backed, one-shot sandbox per call, or a persistent workspace with a 30-minute TTL. Needs `E2B_API_KEYS`; without it the feature is unavailable rather than degraded silently |

---

## 4. Telegram operations

| Feature | Status | Notes |
|---|---|---|
| Send / edit / delete / pin / react | **live** | Including rich text, effects, ephemeral messages, media groups, venues, locations, contacts, dice, documents, polls |
| Forward / copy / bulk delete | **live** | Single and batch variants |
| Read chat and member info | **live** | Chat info, administrators, member count, member detail, profile photos, gifts, boosts |
| Group moderation | **live, gated** | Guard and above: ban, unban, mute, unmute, warn, delete, captcha toggle. Captcha state is persisted, and moderation events are logged |
| Bot identity management | **live, owner-only** | `telegram_set_bot_commands`, `set_bot_name`, `set_bot_description` are deployment-global — they mutate every served client's bot, so they are refused for anyone but the deployment owner |
| Managed bots (create a client's own bot) | **live, gated** | Guard and above. Non-secret metadata only: bot id, username, timestamps. Never the token |
| Payments (Stars invoice) | **live** | Invoice minted server-side, SKU price locked in the server, amount validated on `successful_payment`. A forged payload or wrong amount is rejected, not honoured |
| Bot API widgets | **live** | Rich widgets, shared widgets, widget data edits |
| Business connection / Secretary Mode | **built, dormant** | See below |
| User-account Telethon sessions | **removed** | Deleted by owner ruling. No tool accepts a session string, no session is stored in the DB |

### Secretary Mode

The code for answering **as your own account** in Telegram's Chat Automation lane exists and is
tested: surface resolution, business connection state, business message handling, the reply path via
`business_connection_id`.

**Chat Automation is not open for @cirrelbot yet.** That is a Telegram-side rollout, not something the
product can switch on. So:

- The Mini App page explains the three taps with Telegram's own walkthrough video and offers the one
  action that exists today: opening @cirrelbot in Telegram.
- There is no spinner, no waitlist, no "connected" state.
- The internal status is **dormant**, and the UI copy says so.

When Telegram opens the lane, the code path is already in place.

---

## 5. Web and documents

| Feature | Status | Notes |
|---|---|---|
| Web search | **live** | Layered: Tavily → Firecrawl → DuckDuckGo HTML → direct HTTP. No key needed for the last resort |
| Fetch one exact URL | **live** | — |
| Map a site (URL enumeration) | **live** | Cheap: lists URLs without fetching contents |
| Crawl a site | **live** | Job-based; meant to run after a map tells you which pages matter |
| Document search over your own corpus | **live** | Hybrid: PostgreSQL `tsvector` + GIN for lexical, `vector(1024)` + HNSW for semantic, merged with reciprocal rank fusion. One document contributes at most one quote, so a long file cannot flood the results |
| Four retrieval states | **live** | `FAILED` (engine broke) / `KB_MISS` (no match) / `HIT_WEAK` (lexical only) / `HIT` (reranked with citations). `FAILED` is not `KB_MISS`, and neither becomes an invented answer |
| Ingest / forget documents | **live** | Changes go to audit. Web results are **never** ingested into the corpus |
| Provider-neutral embedding/rerank | **live** | Knobs are `CIRREL_EMBED_MODEL` / `CIRREL_RERANK_MODEL` / `CIRREL_EMBED_DIM`. Swapping provider is an env change, not a code change |

---

## 6. Media generation

| Feature | Status | Notes |
|---|---|---|
| Generate an image | **live, metered** | Free 2 / Guard 5 / Pro 25 / Bundle 25 per day |
| Text to speech (voice note) | **live, metered** | Free 10 / Guard 20 / Pro 100 / Bundle 100 per day |
| Read back earlier photos | **live** | `media_recall` is a core tool, always available |

These are the only two metered media tools, and the caps are enforced per plan. Generation is not
unlimited on any plan.

---

## 7. Control surfaces

### Telegram Mini App

A web app served under `/miniapp`, opened from the bot's menu button. It is a **control surface**, not
a second product.

| Area | What you can do |
|---|---|
| Plan | See your package, buy with Stars, top up credits, claim the 24h free pass |
| Usage | Credits used/limit with reset time, per-tool usage |
| Settings | Timezone, display name, language, persona, response preferences |
| Persona | Edit the persona block that gets spliced under the identity block |
| Memory | See claim counts, purge your memory |
| Control mode | Switch `approval` / `full_control` — the change reaches the bot, not just the UI |
| Workflows | Broadcast rules, automation rules, dump jobs — one page, three tabs |
| Proactive | Turn offers on/off and set quiet hours. **Default off** |
| Updates | Release notes, read/unread tracking |
| Connect | Connection list with a revoke result |

Payments after checkout update without a reload; while processing, the screen says "Confirming your
payment…". A failed package list disables the buy button instead of guessing a price.

### Ops console

`127.0.0.1:8787`, seven tabs: overview, approvals, actions, audit, profiles, logs, billing. It is bound
to localhost and Caddy exposes none of it, so the console is never reachable from the internet.

It shows memory claim counts per account.

---

## 8. Safety and integrity

| Property | Status | How it is enforced |
|---|---|---|
| Approval gate on irreversible actions | **live** | `guardrails/control_gate.py` classifies the tool call itself, not prose |
| Exact-call resume | **live** | The held call is persisted before the card is sent and executed as-is on approval |
| Single-shot decisions | **live** | `CheckpointStore.decide()` acts on PENDING only |
| Append-only audit with hash chain | **live** | A DB trigger rejects UPDATE/DELETE; each row stores `prev_hash`; the root is written outside the DB; appends take a per-transaction advisory lock so two processes cannot fork the chain |
| No double send | **live** | Idempotency key at the **action** level, not the connection's `update_id`. `execute()` refuses a second send for the same key; the outbox claims `due → sending` in one transaction |
| No sending as the wrong identity | **live** | `ProfileContext` is attached by the transport; no tool accepts `profile_id` as an argument |
| Rate limits | **live** | 20 turns/minute/tenant and 240 model calls/60 s/tenant. A burst from one tenant cannot starve the others |
| Outbound URL guard (SSRF) | **live** | Fail-closed on outbound URLs |
| Secret redaction | **live** | Secrets are redacted before they reach logs or reports |
| Row-level security on the RAG corpus | **live** | Five corpus tables are ENABLE + FORCE RLS with a tenant GUC; an unset GUC reads zero rows (fail-closed) |
| Row-level security on the other 18 tenant tables | **partial** | Policies are generated and ready, but applying them today would cause an outage because the tenant GUC is not yet bound per transaction. Tracked as open item B-009 in the product backlog |

The last row is the state of the deployment, not a future promise.

---

Next: [Capabilities](04-capabilities.md) — the tool inventory.
