# Limits and Honesty

> **Status:** current
> **Verified against:** `cirrel-agent` @ `f469dd9`, 2026-12-02
> **Sources:** `config/limits.py`, `docs/backlog.md`, `docs/reference/*.md`,
> `frontend/src/nests/NestSecretary.jsx`, `guardrails/control_gate.py`,
> `storage/rag_rls.py`, `docs/architecture.md` §7

This page exists because a documentation site that only lists strengths is a sales page, not
documentation. Everything below is a real limit, and where it is a temporary gap, it says what
closing it would require.

---

## 1. Hard limits you will hit

These are not bugs. They are chosen numbers, and they have reasons.

| Limit | Value | Why this number |
|---|---|---|
| Photo size | 6 MB | Above this the vision payload gets unreliable; refused honestly rather than truncated |
| Voice note size | 12 MB | Same reasoning for audio |
| PDF size | 20 MB | Telegram Bot API caps a bot's own downloads at 20 MB. Not a product choice |
| Album | 10 photos, 1.2 s debounce | Wait for the rest of the group, then answer once instead of ten times |
| Chat history | 32 turns | Covers 16 exchanges. Long work is carried by compaction and episode recall, not by an unlimited transcript |
| Action journal | 40 entries | Re-injected every turn so the model knows what it already did |
| Tool rounds per turn | 24 | A runaway guard, not the long-task mechanism. A deployment can raise it with `CIRREL_MAX_TOOL_ROUNDS` |
| Approval button timeout | 90 s | A button that blocks a worker thread for four minutes is worse than one that expires |
| Approval card lifetime | 24 h | Unanswered cards are swept to `STALLED` and can never resume |
| Streaming draft edits | ≥1.5 s apart, ≥24 chars added | Below this the reader sees flicker, not progress |
| Turns per minute per tenant | 20 | One tenant must not starve another tenant's worker slots |
| Model calls per 60 s per tenant | 240 | Bounds the expensive dimension, since one turn can make 24 calls |
| Broadcast rate | 20 sends/second aggregate | A clamp on the shared bulk budget, regardless of per-tenant rate |
| E2B workspace TTL | 30 minutes | A workspace left behind must not hold an account slot. Paused when idle, deleted on expiry |

Every one of these is a deployment knob in the code, not a hardcoded magic number — but the default
is what you get, and the default is what these docs describe.

---

## 2. Platform limits (not fixable by Cirrel)

| Limit | Reality |
|---|---|
| Reaching a chat the bot was never added to | Impossible through the Bot API. Cirrel tells the model its actual reach each turn in a `[SURFACE]` block — including the gap — instead of letting it guess |
| Secretary Mode / Chat Automation | **Not open for @cirrelbot yet.** Telegram-side rollout. The code path exists and is tested, the precondition does not exist |
| Rich streaming in business mode | Plain `sendMessage` works on behalf of a business account; live rich drafts do not. Business replies use an editable HTML status message instead of pretending rich streaming works |
| Bot API downloads | 20 MB per file, bot-side. Telegram's rule |
| Bot-to-bot messaging | Only when the feature flag is enabled for the bot in BotFather |
| Guest mode | Same — a BotFather feature flag, off by default |
| Attribution on the receiving side | **Blocked.** Cannot be tested in the current conditions, so it is not claimed |

The distinction that matters: Cirrel does not promise behaviour it cannot perform. The surface model
exists specifically because an earlier build told a client "I cannot see other chats" when the tools
were in fact available — a *false refusal*, which is a bug in the same family as a false claim.

---

## 3. Known open gaps

Read straight from the product's own backlog (`docs/backlog.md`), so this is the team's list, not a
critic's.

| ID | Gap | Impact | Severity |
|---|---|---|---|
| **B-009** | Row-level security is live on the 5 RAG corpus tables but **not yet** on the other 18 tenant tables. Policies are generated and ready; applying them today would cause an outage because the tenant GUC is not bound per transaction yet | Defence-in-depth gap, not an active leak: stores still filter by tenant in application code | major |
| **B-012** | The HNSW index exists and is healthy, but PostgreSQL's planner does not choose it while the corpus is small. Measured at 400 chunks: even with `enable_seqscan=off` the planner prefers a sort | Semantic search works; it just does not get index acceleration until the corpus grows past an unmeasured crossover | minor |
| **B-010** | Context compaction's usage counter does not include memory blocks injected at the turn seam | Compaction can fire slightly late. No user-visible symptom observed | minor |
| **B-011** | Compaction does not write memory claims — by design, since a summary is not a verbatim quote | Facts survive as notes and one episode, not as durable claims | minor |
| **B-008** | `cmd_serve` does not close the runtime on an exception between build and serve | PostgreSQL connection left to the OS on process death. Process exits anyway | minor |
| **B-007** | One payment-correction query uses an unqualified column name | Style inconsistency that would break if a JOIN is added later | minor |
| **B-006** | `deploy/pg/rls.sql` grants to role `cirrel_app`; production role is named `cirrel` | Deployment documentation mismatch | minor |
| **B-002** | Some backend docstrings point at old flat test paths | Developer confusion only | minor |
| **B-001** | One stale comment mentions a removed tool | Source comment only | minor |

Being on this list is not a promise to fix it soon. It is a promise that it is written down instead
of being quietly ignored.

---

## 4. Things Cirrel will refuse to claim

These are enforced by code structure, not by good intentions.

### It will not invent a search result

Retrieval has four explicit states:

| State | Meaning |
|---|---|
| `FAILED` | The evidence engine itself broke |
| `KB_MISS` | The corpus has no match |
| `HIT_WEAK` | Only lexical evidence, no semantic confirmation |
| `HIT` | Reranked with citations `[K1]…[KN]` |

`FAILED` is **not** `KB_MISS`. Neither is allowed to become an answer. Web results are never ingested
into the corpus, so stale web pages cannot quietly become "your own documents".

Search results are returned as **raw quoted data** with `path#L` line markers and URIs — no internal
scores, no instructions inside the content. The rule for *how to read* search results lives in the
system prompt, so a document cannot disguise itself as an instruction.

### It will not claim a memory it did not write

`memory_write_claim` requires a **verbatim quote** from the source. The store mechanically rejects a
quote that is not an exact substring. So "I'll remember that" without a tool call is a lie the
architecture makes difficult to tell.

When a fact changes, the new claim **supersedes** the old one in place — it does not append a
contradictory twin. `memory_explain` shows the provenance: quote, evidence handles, first-seen, and
what replaced it.

### It will not report "no problems"

The rule is: **"no findings within this scope"**, plus what was checked and what was not. A report
that says "everything is fine" without naming its coverage is a defect.

### It will not estimate how long something will take

There is no tool in the system that measures duration. Any time estimate would be invented, so the
model is instructed to state what it is doing now instead of guessing when it will finish.

### It will not pretend a write landed

The working order is: resolve the target → read current state → write → **re-read to verify**. A
claim that a write succeeded without the re-read is not allowed.

---

## 5. Safety limits that stay on even in full control

`/controlmode full_control` removes the approval card for **reversible third-party writes**. It does
not remove the floor. These keep their decision in both modes:

| Category | Behaviour in `full_control` |
|---|---|
| Credential actions | Still require approval. (No live tool lands here today — the per-chat session feature was removed — but a returning credential-shaped tool must register here, never auto) |
| Payments | Still approval |
| Managed bot creation | Still approval |
| Deployment-global methods | **Denied** for every served client regardless of plan — they mutate the whole bot token |
| Internal-harm methods | Denied deployment-wide |
| Read-only tools | Always auto, in both modes |

Every action that proceeds under `full_control` is written to `full_control_log` so you are told
afterwards. "No card" means "no interruption", not "no record".

---

## 6. What was removed and is not coming back

Worth stating plainly, because old documentation and old habits both linger.

| Removed | When / why |
|---|---|
| Per-client Telethon session storage | Owner ruling. No tool accepts a session string; no session is stored in the DB. The only Telethon session that exists is the deployment's own, for the dump pool |
| The `uncensored` mode | Folded into the default persona contract. Attempt-first is the default stance now, not a mode |
| The `quick` / `deep` depth selector | Withdrawn. Every turn runs the same directive and answers with as many steps as the task needs |
| The 3-day trial | Replaced by the 24-hour free pass, once per tenant |
| The `CIRREL_BACKEND` selector | Retired. PostgreSQL is the only backend; a boot that still names another one is refused |
| The Windows `.bat` launcher | Deleted 2026-11-22. Deployment is on a VPS, not local |
| Qdrant as a planned vector service | Judged over-engineering for a 1 GB VPS. PostgreSQL + pgvector covers the measured need |

If you find a document, a blog post or a chat message describing any of these as current, it is
stale.

---

## 7. What this documentation does not cover

So you know where the boundary of these docs is:

- **Deployment runbook** — lives in the product repo (`deploy/DEPLOY.md`), not here
- **Internal architecture decisions and plans** — product repo `docs/plans/`
- **Backlog and sprint state** — product repo `docs/backlog.md` (summarised above, not mirrored)
- **Source code** — this repo has none. If you need to change behaviour, you need the product repo

---

Next: [Architecture](07-architecture.md) — how it is built and why.
