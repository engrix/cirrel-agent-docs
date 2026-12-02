# Architecture

Cirrel runs one agent core behind a Telegram adapter, on one VPS, against one PostgreSQL database.

---

## 1. Two paths, deliberately different

```
bot path      transport/telegram/bridge.py → agent/loop.py → agent/dispatch.py
non-bot path  runtime.py → pipeline/message.py → turn.py → actions.py → recovery.py
```

The bot path serves Telegram. The non-bot path serves the demo, the CLI and the ops console. They
share `contracts/`, `policy/`, `guardrails/`, `audit/`, `storage/` and `providers/`, and they share
no stage code with each other.

That separation is enforced rather than assumed: `pipeline/` may not import `agent/`, and `agent/`
may not import `transport/`. The core is therefore testable without a Telegram connection, and a
second platform would be a new folder rather than a rewrite.

**The two gates are not the same function.** The bot path calls
`guardrails/control_gate.py::classify_tool_call`, which takes no LLM input at all: it classifies the
tool name and arguments against machine facts. The CLI path calls `policy/delegation.py::decide`,
which merges the model's risk suggestion with `worst()`. Older documentation that describes one
shared gate is wrong.

---

## 2. The bot path, counted

Twelve stages, one per point where a message can be dropped, transformed or handed on.

| # | Stage | Owner |
|---|---|---|
| 1 | Long-poll fetch | `transport/telegram/polling.py::poll_forever` → `bot_api.py::get_updates` |
| 2 | Route, tenant scope, update-id dedupe | `updates.py::handle_update` → `inbound_guard.py::claim_update_id` |
| 3 | Self-echo and cross-lane dedupe, allowlist, journal | `own_output.py::_admit` → `bridge.py::handle_message` |
| 4 | Attachment ingest | `attachment_ingest.py::_absorb_attachment` |
| 5 | Turn facts, admission, worker spawn | `bridge.py::begin_tool_turn` → `turn_admission.py::admit_turn` |
| 6 | Surface and tenant resolve, per-chat serialisation | `generation_workers.py::process_generation` → `tenancy.py::resolve_turn` |
| 7 | Per-turn quota and killswitch | `turn_admission.py::admit_turn` |
| 8 | Message seeding | `loop.py::seed_messages` |
| 9 | Per-model-call admission | `loop.py::_claim_model_call` → `credit_quota.py::chat_turn_admission` |
| 10 | Model call, failover, delta gate | `providers/chain.py::complete_with_tools` |
| 11 | Tool gate, then dispatch or pause | `guardrails/dispatcher.py::execute` → `classify_tool_call` → `agent/dispatch.py` |
| 12 | Finalise, transcript, echo, ledger | `reply.py::TelegramReplySurface.finalize` → `own_output.py::_remember_outbound` |

The CLI path declares nine stage names and makes six owning calls. Both are correct descriptions of
different paths.

---

## 3. The gate

The gate answers one question: does this tool call run now, or does it wait for a human?

```
auto       read-only, or reversible and narrow
approval   irreversible, or reaching another chat
deny       elevated, and the caller is not privileged
```

Three properties make it trustworthy.

**It classifies the call rather than the prose.** The input is a tool name and its arguments. A prompt
injection can influence what the model wants to do; it cannot change which tool name arrives at the
gate.

**Unknown means pause.** A tool name the gate cannot classify is not treated as harmless:

```python
["unknown tool: not classifiable, pausing"]
```

**Where the model is consulted, it can only raise.** In the CLI path:

```python
merged = worst(rule_based_decision, llm_suggested_decision)
```

`worst()` returns the more restrictive of the two. There is no assignment anywhere that lowers the
decision from the model's suggestion, which is why the policy engine can be tested as a truth table
with no model involved.

---

## 4. The audit trail

The property: no action without a trace, and no trace that can be edited.

| Layer | Mechanism |
|---|---|
| Append-only table | A PostgreSQL trigger rejects `UPDATE` and `DELETE` and raises on both |
| Hash chain | Each row stores `prev_hash`; the digest is `sha256(prev_hash + canonical(body))` |
| Root outside the database | The chain root is written to a file, so rewriting the whole table is still detectable |
| Atomic append | `BEGIN IMMEDIATE` is rewritten to `pg_advisory_xact_lock` per schema, so two processes cannot fork the chain |

The fourth layer is the one that is easy to get wrong. Reading `prev_hash` and inserting the new row
happen inside one transaction holding the advisory lock, so a concurrent writer waits rather than
reading a stale head.

**The root-shipping layer is manual.** `ship_root` and `verify_shipped_roots` have no production
caller; they run from `run.py audit` and from the demo. There is no systemd timer that ships the
root on a schedule. The mechanism exists and is tested; the automation does not.

---

## 5. Storage

PostgreSQL is the only backend, and there is no selector. `store_conn.require_postgres_environment()`
refuses to boot a deployment whose environment still names another backend.

47 tables are created by the product code, in three groups:

| Group | Tables |
|---|---|
| Tenant-scoped, fenced by RLS | `entitlement_state`, `credit_ledger`, `credit_balance`, `usage_daily`, `guard_state`, `captcha_pending`, `moderation_log`, `dump_jobs`, `broadcast_rules`, `automation_rules`, `automation_runs`, `tenant_prompt_overrides`, `memory_claims`, `memory_banks`, `proactive_handoffs`, `free_pass_claims` |
| RAG corpus, fenced at runtime | `documents`, `document_chunks`, `ingest_jobs`, `rag_queries`, `document_chunks_fts` |
| Profile-keyed core | `profiles`, `actions`, `approvals`, `messages`, `contacts`, `blocklist`, `thread_state`, `open_commitments`, `runs`, `rate_events` |
| Operational | `turn_checkpoints`, `delivery_outbox`, `runtime_events`, `tenant_settings`, `full_control_log`, `captcha_cooldown`, `dump_pool`, `audit`, `webhook_queue`, `stars_payments`, `grant_outbox`, `chat_assets`, `locker_files`, `locker_links`, `settings`, `tenants`, `tenant_binds` |

### Row-level security

Two fences, both installed automatically at boot:

- **Tenant tables:** `storage/tenant_rls.py::ensure_tenant_rls` runs `ENABLE` + `FORCE` + a policy
  per table, idempotently. `storage/pg_backend.py::sync_scope_tenant` binds the GUC
  `cirrel.tenant_id` from the turn scope on every statement.
- **RAG tables:** `storage/rag_rls.py::ensure_rag_rls`, same shape, called when the store opens.

An unset GUC returns `NULL`, which matches zero rows. That is fail-closed by construction.

`tenants` and `tenant_binds` sit deliberately outside the fence: tenant routing has to be readable
before a tenant is known. Every other unfenced table above is protected by `WHERE` clauses in
application code rather than by the database. That is a real difference and it is stated rather than
implied.

Secrets are not in the database. They live in `.env` or the process environment and are referenced
by name.

---

## 6. The model chain

```
step 1  codebuddy/hy4flash-free          reasoning_effort=high
step 2  codebuddy/deepseek-v4.1-flash    reasoning_effort=low
```

Owner: `providers/chain_config.py`. Both steps use the same gateway base URL and the same client
key; the gateway resolves the vendor prefix. No vendor endpoint and no vendor credential exists
inside Cirrel.

Failover fires on transient failures only: HTTP 408, 409, 425, 429, 5xx, timeouts, connection
resets. A 400, 401, 403 or 404 never switches models, because a bad request or bad credentials would
be rejected identically by every model, and switching would only hide the cause.

Two additional guards: a circuit breaker skips a step that is not accepting requests, and once a
single delta has been sent to the user the chain does not fail over at all. Continuing on another
model mid-stream would produce two voices in one answer.

Without credentials the system falls back to `LocalBrain`, which is deterministic and makes no
network calls, and records that choice in the audit trail. There is no silent path to a different
model.

All capabilities — image, image edit, TTS, ASR, OCR, embeddings, rerank — go through the same
gateway with the same key. The embedding and rerank knobs are provider-neutral on purpose: only the
value names a vendor, so swapping provider is an environment change rather than a code change.

---

## 7. Deployment

```
                        internet
                           │
                     ┌─────▼─────┐
                     │   Caddy   │  TLS, only /miniapp, /miniapp.html,
                     └─────┬─────┘  /api/webapp/*, /api/skills/*, health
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

| Unit | Role |
|---|---|
| `cirrel-bot.service` | Telegram long-poll, agent loop, tool execution |
| `cirrel-ops.service` | Mini App and ops console, bound to `127.0.0.1:8787` |

The default delivery mode is long polling, which means no inbound port at all. A webhook mode exists
and is fail-closed: `mode=webhook` without `CIRREL_WEBHOOK_SECRET` keeps long polling, and the
ingest route answers 401 to every POST.

Both processes read and write the same rows, which is why a plan bought in the Mini App appears in
the bot immediately. Before the consolidation they read different databases, which was a
user-visible bug.

There is one host and no replica. A deploy restarts the bot service; long polls reconnect.

---

## 8. The tool system

96 tools are registered. Four more are offered as routes without a registry schema: `interaction_ask_user`,
`media_generate_image`, `media_speak_aloud`, `tool_open_group`.

Tools are grouped into **28 drawers** across **6 domains** — `telegram`, `web`, `retrieval`,
`memory`, `account`, `execution`. Twelve tools are always available; the rest are reached by opening
a drawer, which activates at most five concrete tools for the next call.

The drawer taxonomy is defined in `tools/drawer_copy.py` and rebuilt at import by
`tools/groups.py::set_offered`, which drops any drawer whose children are all unavailable in this
process. A drawer that would offer nothing is not offered at all.

Two properties are asserted at import: every registered tool belongs to exactly one drawer or the
always-on set (`assert_registry_is_complete`), and the tier document in the product repo has a row
for every registered tool. The second assertion is currently failing, because that document says 92
tools and the registry holds 96 — see [Limits](06-limits.md).

---

## 9. Design decisions

| Decision | Reason |
|---|---|
| Package named `agent/`, adapters in `transport/` | The name states the role rather than one platform |
| LLM clients named `providers/` | It holds a router, HTTP clients and a registry rather than an abstract "brain" |
| `render/` at package root | A pure formatting library rather than Telegram's property |
| One log sink | `app.log` rotated plus an `events.jsonl` machine stream. No ad-hoc log files |
| Zero mandatory dependencies | A 1 GB VPS runs `python run.py` with no `pip install`. Third-party packages are optional and imported lazily |
| Tool names are `<namespace>_<action>` | `telegram_forward_message`, `web_fetch`. Namespaces are reserved before adapters exist, so `discord_*` will not collide |
| Runtime strings and identifiers are English | Enforced by `tests/unit/repo/test_language_policy.py` |

---

## 10. Not built

| Component | Status |
|---|---|
| Web adapter | Contract ready in `agent/ports.py`, not implemented |
| Discord adapter | Namespace `discord_` reserved, not implemented |
| WhatsApp, Instagram | Undecided between official and unofficial APIs. Deferred per platform |
| Separate vector service | Deliberately not built. pgvector covers the measured need |
| Telethon sidecar | Needs a separate process and a narrow socket rather than one process with the model caller |
| Monthly billing | Phase 2. No SKU exists |

---

Next: [FAQ](08-faq.md).
