# Architecture

> **Status:** current
> **Verified against:** `cirrel-agent` @ `f469dd9`, 2026-12-02
> **Sources:** `docs/architecture.md`, `backend/src/cirrel/STRUCTURE.md`, `agent/ports.py`,
> `transport/telegram/surface.py`, `providers/chain_config.py`, `deploy/DEPLOY.md`,
> `deploy/Caddyfile.cirrel`, `ops/http_handler.py`, `tests/unit/repo/test_import_boundaries.py`

This page explains **how the thing is built**, not how to use it. It is written for the reader who
wants to know why a behaviour is the way it is, or who is evaluating whether the claims hold up.

---

## 1. Two paths, deliberately different

```
bot path      transport/telegram/bridge.py → agent/loop.py → agent/dispatch.py
non-bot path  runtime.py → pipeline/message.py → turn.py → actions.py → recovery.py
```

Both share `contracts/`, `policy/`, `guardrails/`, `audit/`, `storage/` and `providers/`. The bot path
serves Telegram; the non-bot path serves the demo, the CLI and the ops console.

The two are kept apart on purpose. `pipeline/` may not import `agent/`, and `agent/` may not import
`transport/`. That is not tidiness for its own sake — it is what makes the core testable without a
Telegram connection, and what would make a Discord or web adapter a new folder instead of a rewrite.

---

## 2. Dependency direction is enforced by a test

```
contracts, config, text, paths.py          ← leaves, import nothing upward
        ↑
policy, guardrails, audit, storage, credentials, logs
        ↑
providers, render
        ↑
tools
        ↑
agent   ──✗──>  transport     (the core must NOT import an adapter)
        ↑
transport
```

`tests/unit/repo/test_import_boundaries.py` rejects `agent → transport` and `tools → transport`. If a
new platform needs a change inside `agent/`, the layering has leaked and that is treated as a defect,
not as a refactor.

A second gate, `test_repo_structure_gates.py`, enforces module size: ≤700 lines clean, 700–1000 a
warning, 1000–1300 requires a recorded reason, >1300 rejected. That is why the codebase has many small
modules rather than a few large ones — it is a rule, not a preference.

---

## 3. The nine-stage pipeline

Every message on the non-bot path walks these stages. The bot path runs the same ideas through
`AgentLoop` plus the action gate, with the stages expressed as tool-call steps.

| # | Stage | Artifact | Who decides |
|---|---|---|---|
| 1 | Receive | `message` (deduped) | code |
| 2 | Understand | `intent` | model |
| 3 | **Pre-gate** | blocklist, rate limit, preset, self-send check | **code** |
| 4 | Gather evidence | `evidence` | model + tools |
| 5 | Plan | `plan` | model |
| 6 | **Action gate** | `auto` / `approval` / `deny` | **code** |
| 7 | Act | approval card, rehearsal, or outbox intent | code |
| 8 | Verify | `receipt` (`message_id`, `verified`) | code |
| 9 | Report | thread state, open commitments, audit `run_complete` | code |

The two bold stages are the ones that matter. Stage 3 is a cheap pre-gate before any model call — it
stops obvious noise without paying for an LLM turn. Stage 6 is the real gate, and it is the **only**
place an `auto` / `approval` / `deny` decision is born. There is no second code path that can also
decide to send something.

### Why the gate is code and not a prompt

Because a prompt can be argued with. A prompt injection is, precisely, an attempt to argue with it.

The gate classifies the **tool call itself** — a machine fact — using the same enums the rest of the
system uses (`ControlMode`, `Decision`, `ActionClass`). And the LLM's opinion can only make things
stricter:

```
final = worst(rule_based_decision, llm_suggested_decision)
```

A model that has been convinced an action is safe cannot lower the gate's decision. It can only raise
it. That property is testable as a truth table without invoking any model at all, which is why the
policy engine has a truth-table test rather than an integration test.

---

## 4. The six surfaces

Before every turn, the agent is told **which surface it is on**. This exists because an earlier build
told a client "I cannot see other chats" in Secretary Mode, where the tools were in fact available —
a false refusal caused by the prompt not knowing its own context.

Owner: `transport/telegram/surface.py`. Enforced by `prompt/invariants.py::validate_surface_directive()`
plus tests.

| Surface | When | Reply is written as | Other history reachable |
|---|---|---|---|
| `owner_dm` | DM with `CIRREL_OWNER_ID` | bot | only if a user-account session exists |
| `client_dm` | DM with anyone else | bot | only if a user-account session exists |
| `secretary` | Chat Automation / business lane | **the connected account** | yes, when a session exists |
| `group` | group or supergroup | bot | no |
| `channel` | channel where the bot is admin | bot | no |
| `inline` | inline query | bot, result pasted elsewhere | no |

Resolution priority: `inline` > `secretary` > chat type > owner/client. Inline wins because the answer
is *not* written into the asking chat. Secretary wins because the sender is the connected account, not
the bot.

The `[SURFACE]` block is placed **before** skills and language pin in the system prompt, so the
language pin remains the last instruction (recency). Surface is a fact, not a rule that a later user
message can overrule.

Three real bugs traced back to not having this model: false refusals, nested bubbles (a Chat
Automation message being answered twice — once as the bot, once as the connected account), and
cross-surface leakage (group material appearing where it should not).

---

## 5. Storage: PostgreSQL, one backend

**PostgreSQL is the only backend.** There is no selector any more.

- `store_conn.require_postgres_environment()` **refuses to boot** a deployment whose environment
  still names another backend. It does not silently fall back.
- Every store opens its own PostgreSQL schema through `store_conn.open_store()`.
- The `*.sqlite3` filenames still present in the code are **historical schema keys**, not files on
  disk. Renaming one would open a new, empty schema and orphan the old data — so they stay.

| Domain | Tables |
|---|---|
| Multi-tenant | `tenants`, `tenant_binds`, `entitlement_state`, `credit_ledger`, `credit_balance`, `usage_daily`, `guard_state`, `captcha_pending`, `moderation_log`, `tenant_prompt_overrides` |
| Pipeline | `profiles`, `actions`, `approvals`, `runs`, `rate_events` |
| Audit | append-only chain with `prev_hash` per row |
| RAG corpus | `documents`, `document_chunks`, `ingest_jobs`, `rag_queries`, `document_chunks_fts` |
| Small operational | `delivery_outbox`, `runtime_events`, `turn_checkpoints`, `webhook_queue`, `stars_payments`, `grant_outbox`, `webapp_replay` |
| Feature | `dump_pool`, `dump_jobs`, `broadcast_rules`, `automation_rules`, `automation_runs`, `free_pass_claims`, `tenant_settings`, `full_control_log` |

Secrets are **not** in the database. They live in `.env` / process environment on the VPS and are
referenced by name.

### Row-level security: partially applied, and the docs say so

- The **RAG corpus is fenced**: `storage/rag_rls.py::ensure_rag_rls` runs at every boot, idempotent,
  ENABLE + FORCE RLS with a `tenant_id = current_setting('cirrel.tenant_id', true)` policy. An unset
  GUC returns NULL, which matches zero rows — fail closed.
- The **other 18 tenant tables are not fenced in production yet.** `storage/pg_rls.py` and
  `deploy/pg/rls.sql` are generated and ready; the missing piece is binding the GUC per transaction in
  `tenant_conn`. Applying the policies before that wiring would cause an outage.

That is open item **B-009** in the product backlog. It is repeated here because a docs site that
quietly omits it would be doing exactly what this repo exists to avoid.

---

## 6. The brain

```
CIRREL_PROVIDER=fallback-chain
  step 1  codebuddy/hy4flash-free          reasoning_effort=high   64k output
  step 2  codebuddy/deepseek-v4.1-flash    reasoning_effort=low   128k output
```

Owner of the chain: `providers/chain_config.py`. Both steps use the **same** gateway base URL and the
**same** client key; the router resolves the vendor prefix. No vendor endpoint and no vendor
credential exists inside Cirrel.

Failover happens only on **transient** failures: 408, 409, 425, 429, 5xx, timeouts, connection resets.
A 400/401/403/404 never triggers a model switch, because a bad request or bad credentials will be
rejected identically by every model — switching would only hide the cause.

Why Hy4 Flash is first: it answers tool calls with the exact tool name and a well-formed argument
object, measured through the gateway. DeepSeek V4.1 Flash is faster but was observed, under a
two-tool schema, merging tool names in 3 of 4 probes. With Cirrel's real always-on schema it behaved
correctly in 2 of 2 probes — but the risk is real, so it sits second. As a fallback a malformed call
costs one rejected step; as a head it would cost the common path.

Without credentials the system falls back to `LocalBrain` — deterministic, no network — and records
that fact in the audit trail. There is no silent path to a different model.

All capabilities (image, image-edit, TTS, ASR, OCR, embeddings, rerank) go through the same gateway
with the same key. Embedding and rerank knobs are provider-neutral on purpose: only the *value* names
a vendor, so swapping provider is an env change.

---

## 7. What runs where

```
                        internet
                           │
                     ┌─────▼─────┐
                     │   Caddy   │  TLS, only /miniapp, /miniapp.html,
                     └─────┬─────┘  /api/webapp/*, optional webhook + health
              ┌────────────┴────────────┐
              │                         │
    ┌─────────▼─────────┐    ┌──────────▼──────────┐
    │ cirrel-ops.service│    │  cirrel-bot.service │
    │ HTTP 127.0.0.1:8787│    │  Telegram long-poll │
    │ Mini App + console │    │  agent loop         │
    └─────────┬─────────┘    └──────────┬──────────┘
              └────────────┬────────────┘
                    ┌──────▼──────┐
                    │ PostgreSQL  │  same rows, both processes
                    └─────────────┘
```

Two systemd services on one VPS:

| Unit | Role |
|---|---|
| `cirrel-bot.service` | Telegram long-poll, agent loop, tool execution |
| `cirrel-ops.service` | Mini App + ops console HTTP server, bound to `127.0.0.1:8787` |

Caddy exposes only `/miniapp`, `/miniapp.html`, `/api/webapp/*`, and optionally
`/api/telegram/webhook` and `/api/health`. Every other path returns 404, so the ops console is never
reachable from outside.

The default delivery mode is **long polling**, which means no inbound port at all. A webhook mode
exists and is **fail-closed**: `mode=webhook` without `CIRREL_WEBHOOK_SECRET` keeps long-poll, and the
ingest route answers 401 to every POST.

Both processes read and write the **same** PostgreSQL rows. That is why a package bought in the Mini
App shows up in the bot immediately — before the consolidation they read different databases, which
was a real, user-visible bug.

---

## 8. The audit trail

The property being protected: **no action without a trace, and no trace that can be edited.**

| Mechanism | Effect |
|---|---|
| Append-only table | A database trigger rejects UPDATE and DELETE |
| Hash chain | Each row stores `prev_hash`; editing any row breaks the chain |
| Root shipped outside the DB | A full rewrite of the table is still detectable |
| Advisory lock per transaction | Two processes cannot fork the chain silently |

The audit is what makes the original design brief — "leave for seven days, come back, read the
summary" — an honest proposition. The summary is derived from records the acting model cannot rewrite.

---

## 9. Design decisions worth knowing

| Decision | Reason |
|---|---|
| Package named `agent/`, adapters in `transport/` | The name states the role, not one platform |
| LLM clients named `providers/` | It contains a router, HTTP clients and a registry — not an abstract "brain" |
| `render/` sits at package root | Pure formatting library, not Telegram's property |
| One log sink | `app.log` rotated + `events.jsonl` machine stream. No ad-hoc log files |
| Zero mandatory dependencies | A 1 GB VPS runs `python run.py` with no pip install at all. Third-party packages are optional and imported lazily by the tool that needs them |
| Tool names are `<namespace>_<action>` | `telegram_forward_message`, `web_fetch`. The namespace is reserved before the adapter exists, so `discord_*` will not collide |
| Runtime strings and identifiers are English | Enforced by `tests/unit/repo/test_language_policy.py`. Owner-facing docs may be Indonesian |

---

## 10. What is not built

| Component | Status |
|---|---|
| Web adapter | Contract ready in `agent/ports.py`, implementation not written |
| Discord adapter | Namespace `discord_` reserved in `tools/_names.py`, not implemented |
| WhatsApp / Instagram | Undecided between official and unofficial APIs. Research deferred per platform |
| Separate vector service | Deliberately not built. pgvector covers the measured need |
| Telethon sidecar | Needs a separate process and a narrow socket. Not one process with the LLM caller |
| Monthly billing | Phase 2. No SKU exists |

---

Next: [FAQ](08-faq.md).
