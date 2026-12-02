# Limits

Everything on this page was read from the product source or from a measured run. Where a number is
a choice, the reason is given. Where a number is a Telegram constraint, it says so. Where something
is broken, it is listed rather than omitted.

---

## 1. Chosen limits

| Limit | Value | Why this number |
|---|---|---|
| Photo size | 6 MB | Above this the vision payload becomes unreliable. Refused rather than truncated |
| Voice note size | 12 MB | Same reasoning for audio |
| PDF size | 20 MB | Telegram caps a bot's own downloads at 20 MB. Not a product choice |
| Album | 10 photos, 1.2 s debounce | Wait for the group to finish, then answer once instead of ten times |
| Chat history | 32 turns | Covers 16 exchanges. Long work is carried by compaction and episode recall rather than an unlimited transcript |
| Action journal | 40 entries | Re-injected every turn so the model knows what it already did |
| Tool rounds per turn | 24 | A runaway guard rather than the long-task mechanism. Raise with `CIRREL_MAX_TOOL_ROUNDS` |
| Approval button timeout | 90 s | A button that blocks a worker thread for four minutes is worse than one that expires |
| Approval card lifetime | 24 h | Unanswered cards are swept to `STALLED` and can never resume |
| Streaming draft edits | ≥1.5 s apart, ≥24 chars added | Below this the reader sees flicker rather than progress |
| Turns per minute per tenant | 20 | One tenant must not starve another tenant's worker slots |
| Model calls per 60 s per tenant | 240 | Bounds the expensive dimension, since one turn can make 24 calls |
| Broadcast rate | 20 sends/second aggregate | A clamp on the shared bulk budget, regardless of per-tenant rate |
| Sandbox TTL, Free and Guard | 30 minutes | Daytona, no network. A workspace left behind must not hold a slot |
| Sandbox TTL, Pro and Bundle | 60 minutes | E2B, with network. Paused when idle, deleted on expiry |

Every one is a deployment knob in `config/limits.py` or `tools/execution/execution_providers.py`,
not a hardcoded literal. The default is what you get.

---

## 2. Platform limits Cirrel cannot fix

| Limit | Reality |
|---|---|
| Reaching a chat the bot was never added to | Impossible through the Bot API. Cirrel tells the model its actual reach each turn in a `[SURFACE]` block, including the gap, instead of letting it guess |
| Secretary Mode / Chat Automation | **Not open for @cirrelbot.** A Telegram-side rollout. The code path exists and is tested; the precondition does not exist |
| Rich streaming in business mode | Plain `sendMessage` works on behalf of a business account; live rich drafts do not. Business replies use an editable HTML status message instead |
| Bot API downloads | 20 MB per file, bot side. Telegram's rule |
| Bot-to-bot messaging | Only when the feature flag is enabled for the bot in BotFather |
| Guest mode | Same: a BotFather flag, off by default |
| Attribution on the receiving side | **Blocked.** Cannot be tested under current conditions, so it is not claimed |

Cirrel does not promise behaviour it cannot perform. The surface model exists because an earlier
build told a client "I cannot see other chats" when the tools were in fact available. That is a
false refusal, a bug in the same family as a false claim.

---

## 3. The test suite

Measured on 3 December 2026, full run, no filters:

```
12 failed, 3146 passed, 4 skipped, 1 xfailed, 27 warnings,
735 subtests passed in 1537.96s (0:25:37)
```

251 test files: 131 under `tests/unit`, 117 under `tests/integration`, 3 under `tests/e2e`.

The suite requires a PostgreSQL 16 instance with the `pgvector` and `unaccent` extensions, and the
`psycopg` client. It refuses to collect rather than skip when either is missing: `tests/conftest.py`
raises `UsageError` at import. GitHub Actions provides a `pgvector/pgvector:pg16` service and runs
the full suite on every push.

### The twelve failures

| Test | Cause |
|---|---|
| `integration/docs/test_tool_tiers_doc.py::test_every_registry_tool_has_a_row` | The product's own `docs/reference/tool-tiers.md` is stale: it says 92 registry tools, the registry holds 96 |
| `integration/docs/test_tool_tiers_doc.py::test_registry_count_line_matches_live` | Same stale figure, checked against the live registry |
| `integration/ops/test_webhook_wire_order_and_baselines.py::test_no_new_assert_free_tests_beyond_the_recorded_baseline` | A recorded baseline of assert-free tests was exceeded |
| `integration/ops/test_webhook_wire_order_and_baselines.py::test_no_new_silent_except_pass_handlers_beyond_the_recorded_baseline` | A recorded baseline of `except: pass` handlers was exceeded |
| `integration/prompt/test_formatting_section_teaches_when.py::test_section_growth_is_net_zero_against_the_syntax_only_baseline` | The formatting prompt section grew past its baseline |
| `integration/prompt/test_prompt_attempt_first_invariants.py::test_required_phrases_survive_the_rewrite` | A required phrase was dropped during a prompt rewrite |
| `integration/prompt/test_prompt_memory_discipline_invariants.py::test_every_composed_variant_stays_under_the_ceiling` | One composed prompt variant exceeds its token ceiling |
| `unit/prompt/test_language_pin_prompt_contract.py::test_confusion_exception_is_scoped_and_keeps_the_pin` | The language pin exception is not scoped correctly |
| `unit/repo/test_repo_structure_gates.py::TestPackageShape::test_danger_zone_modules_carry_a_written_reason` | A module in the size danger zone has no recorded reason |
| `unit/text/test_trace_vocabulary.py::TestEveryToolNarratesNaturally::test_every_registered_tool_gets_a_natural_sentence` | A registered tool has no narration sentence |
| `unit/text/test_trace_vocabulary.py::TestEveryToolNarratesNaturally::test_no_multi_word_label_survives_as_its_own_sentence` | A multi-word label survives as its own sentence |
| `unit/transport/test_progress_bubble_has_no_raw_seconds.py::TestTwoToolsNeverReadAsOneRow::test_no_multi_word_tool_falls_back_to_its_own_noun_phrase` | A multi-word tool name falls back to its own noun phrase |

None of these twelve are hidden or skipped. They are gate tests that caught real drift, and the
drift has not been repaired yet. A reader should treat "the suite is green" as false for this
commit.

### What the suite does not measure

There is no line coverage configured anywhere: no `[tool.coverage]` in `pyproject.toml`, no
`.coveragerc`. Any coverage percentage quoted for this project would be invented.

---

## 4. Open defects

Read from the product's own backlog (`docs/backlog.md`) and independently re-checked against the
code at `173fff3`.

| ID | Defect | Impact | Severity |
|---|---|---|---|
| C-1 | **Credit meter is charged against tenant `""`** | `AgentLoop` is built without `tenant=` in `transport/telegram/control_wiring.py`, so `self.tenant` stays empty and every tenant draws from one shared Free-ceiling pool. Invisible on a single-tenant deployment; wrong on a public one | major |
| C-2 | **Three displayed quotas are never metered** | Chat turns, guard actions and per-tool media caps appear in the Mini App and are checked nowhere. See [Plans](05-plans-and-billing.md#6-what-is-displayed-but-not-enforced) | major |
| C-3 | **Bot replies have no outbound idempotency** | `TelegramReplySurface.finalize` sends directly with no key and no store. A retried finalize after a Telegram timeout double-sends. Duplicate suppression covers the inbound side only | major |
| C-4 | **Ops console cannot resume a bot approval** | The bot writes pauses to `turn_checkpoints`; the console reads the `approvals` table. `/api/approve` raises `KeyError` for any bot checkpoint | major |
| B-012 | HNSW index exists and is healthy, but the planner does not choose it while the corpus is small | Semantic search works; it gets no index acceleration until the corpus passes an unmeasured crossover | minor |
| B-010 | Compaction's usage counter does not include memory blocks injected at the turn seam | Compaction can fire slightly late. No user-visible symptom observed | minor |
| B-011 | Compaction does not write memory claims. By design, since a summary is not a verbatim quote | Facts survive as notes and one episode rather than as durable claims | minor |
| B-008 | `cmd_serve` does not close the runtime on an exception between build and serve | A PostgreSQL connection is left to the OS on process death. The process exits anyway | minor |
| B-007 | One payment-correction query uses an unqualified column name | Style inconsistency that would break if a `JOIN` is added | minor |
| B-006 | `deploy/pg/README.md` still documents a role-name mismatch that the generator no longer produces | Documentation drift only | minor |
| B-002 | Some backend docstrings point at old flat test paths | Developer confusion only | minor |
| B-001 | One stale comment mentions a removed tool | Source comment only | minor |

### Closed, and why they are listed

Two defects that used to be open are now fixed, and older documents still describe them as open.
If you have read that row-level security is missing, you read a stale page.

| ID | Was | Now |
|---|---|---|
| B-003 | RAG corpus tables unfenced | Five RAG tables fenced at boot by `storage/rag_rls.py::ensure_rag_rls` |
| B-009 | 18 tenant tables unfenced | **16 tenant tables fenced** in `deploy/pg/rls.sql`, installed automatically at boot by `storage/tenant_rls.py::ensure_tenant_rls` and bound per statement by `storage/pg_backend.py::sync_scope_tenant`. `CIRREL_RLS_AUTO=0` is the only way to skip it |

The product's own `deploy/DEPLOY.md` and `deploy/pg/README.md` still carry the old warning telling
operators not to run `rls.sql`. That warning is stale and contradicts the shipped boot path.

---

## 5. Behaviour the code forbids

### Pretending a write landed

The working order is: resolve the target, read current state, write, then **re-read to verify**. A
claim that a write succeeded without the re-read is not allowed.

### Reporting "no problems"

The rule is "no findings within this scope", plus what was checked and what was not. A report that
says "everything is fine" without naming its coverage is a defect.

### Inventing a duration

No tool in the system measures duration. Any estimate would be invented, so the model states what
it is doing now instead of guessing when it will finish.

### Estimating a number it did not measure

If a value cannot be read from a tool, a file or a query, the answer is that it cannot be
determined. A plausible-looking number is worse than an admission, because it looks actionable.

---

## 6. Safety limits that stay on in full control

`/controlmode full_control` removes the approval card for **reversible third-party writes**. It does
not remove the floor.

| Category | Behaviour in `full_control` |
|---|---|
| Credential actions | Still require approval |
| Payments | Still require approval |
| Managed bot creation | Still require approval |
| Deployment-global methods | **Denied** for every served client regardless of plan, because they mutate the whole bot token |
| Read-only tools | Always auto, in both modes |
| Shell and file execution | **Auto, with no card.** `execution_run_bash`, `execution_write_file` and `execution_pty` are absent from the write, cross-chat and elevated sets in `guardrails/control_gate.py`, so they classify as auto in both modes. This is a known gap rather than a design choice |

Every action that proceeds without a card is written to `full_control_log`, so "no card" means "no
interruption", not "no record".

---

## 7. Removed, and not coming back

| Removed | When / why |
|---|---|
| Per-client Telethon session storage | Owner ruling. No tool accepts a session string; no session is stored |
| The `uncensored` mode | Folded into the default persona contract. Attempt-first is the default stance rather than a mode |
| The `quick` / `deep` depth selector | Withdrawn. Every turn runs the same directive |
| The 3-day trial | Replaced by the 24-hour free pass, once per tenant |
| The `CIRREL_BACKEND` selector | Retired. PostgreSQL is the only backend; a boot naming another one is refused |
| The Windows `.bat` launcher | Deleted 2026-11-22. Deployment is on a VPS, not local |
| Qdrant as a planned vector service | Judged over-engineering for a 1 GB VPS. PostgreSQL with pgvector covers the measured need |

A document, blog post or chat message describing any of these as current is stale.

---

## 8. Operational reality

| Property | Value |
|---|---|
| Deployment | Two systemd services on one VPS behind Caddy |
| Redundancy | None. One host, one database, no replica |
| Backups | PostgreSQL dumps; the audit chain root is shipped outside the database |
| Downtime on deploy | Yes. The bot service restarts; long polls reconnect |
| Monitoring | An ops console on `127.0.0.1:8787`, not reachable from outside |
| Alerting | None automated. The dead-man switch records; it does not page anyone |

This is a beta deployment with one operator. It is not sold with an availability guarantee.

---

## 9. Out of scope for these pages

- **Deployment runbook**: product repository, `deploy/DEPLOY.md`
- **Internal architecture plans**: product repository, `docs/plans/`
- **Backlog and sprint state**: product repository, `docs/backlog.md` (summarised above, not mirrored)
- **Source code**: this repository has none. Changing behaviour means changing the product repository

---

Next: [Architecture](07-architecture.md).
