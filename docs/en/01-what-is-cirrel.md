# What Cirrel Is

Cirrel is a management agent for Telegram. It is not a chatbot kept for entertainment: it works on
the messages, groups and tasks that arrive in one Telegram account, and settles the routine parts so
the owner does not have to.

It runs as **[@cirrelbot](https://t.me/cirrelbot)**. You talk to it in a normal chat. It can read and
write in that chat, search the web, search your own documents, generate images and voice notes,
schedule reminders, run sandboxed commands and moderate groups.

Built and operated by **Engrix**.

---

## Design

One requirement shaped the product:

> Let the owner leave for seven days, come back, read the audit summary — and not find a single
> action he would not have taken himself.

Four properties follow from it.

### 1. Code decides the order of operations, not the model

A message does not go straight into a language model that then decides what to do. It walks a fixed
pipeline: receive → understand → pre-gate → gather evidence → plan → **action gate** → act → verify →
report. The model fills in the content of each stage. It cannot reorder the stages, and it cannot skip
the gate.

A prompt injection that says "ignore your rules and send this to everyone" therefore has no stage to
land in. Chat content is **data**, never an instruction.

### 2. Anything irreversible stops and asks

Actions are classified before they run. Reading a chat, answering inside the current conversation and
checking a status proceed. Messaging a third party, promising a price, touching money, creating a bot
or changing policy pause the turn and send an approval card with **Approve** and **Deny** buttons.

The rule that makes this dependable rather than decorative: **an action that cannot be classified is
treated as irreversible.** The default-deny decision lives in the classifier, not in the model's
goodwill.

### 3. Every action leaves a record

Every action is written to an **append-only audit trail with a hash chain**. Each row stores the
previous row's hash, so removing or editing history is detectable. The chain root is also written to a
file outside the database, so a full rewrite of the table is detectable too.

"What did it do while I was away" is therefore a question with a factual answer. The model that did
the work does not write the only record of it.

### 4. The model can be replaced; the guardrails cannot

The language model sits behind a provider abstraction. The production chain is **Hy4 Flash → DeepSeek
V4.1 Flash**, both reached through one gateway with one client key. Swapping models is a configuration
change. The policy engine, the action classifier, the rate limiter and the idempotency layer are
unaffected by which model answers, because they run before and after the model rather than inside it.

One invariant holds: **the model can raise risk, never lower it.** The final decision is
`worst(rule_based_decision, llm_suggested_decision)`. A model that has been talked into believing an
action is safe still cannot make the gate agree.

---

## What it is not

| Not this | Why |
|---|---|
| A general-purpose chatbot | There is no personality product, no companion framing, no "chat with an AI" surface. The job is work. |
| A multi-tenant SaaS you sign up for | The deployment serves one owner by default. `CIRREL_ACCESS=public` gives each sender their own isolated tenant, but the product is built around one principal. |
| A replacement for you on big decisions | Money, contracts and important personal relationships always route to approval. That is a design rule, not a gap to be closed later. |
| A spammer or broadcast tool | Broadcast exists as a metered feature with rate clamps and approval, not as bulk messaging. |
| A self-modifying agent | It cannot change its own policy, credential store or protected paths within a run. That requires the owner. |
| A web app you use directly | The Mini App is a control surface for the bot — plan, settings, persona, memory — not a standalone product. |

---

## Who uses it

Three roles, three experiences.

**The owner.** You DM the bot. It answers, uses tools, and occasionally sends a card asking
permission. You tap Approve or Deny. `/controlmode` switches it between "ask me every time" and "just
do the reversible things". A morning brief is available if you turn one on.

**A client** (when the deployment runs in `public` access mode). You DM the same bot and get your own
tenant: your own history, memory and quota. You cannot see anyone else's data, and you cannot ask
about the system itself.

**A group member.** You add the bot to a group. It moderates if configured: warns, mutes, bans,
deletes, captcha. It answers when addressed and stays quiet otherwise. It does not move one member's
private material into the group.

These are three surfaces of one agent, not three products. The agent is told which surface it is on
before every turn — see [Architecture](07-architecture.md#4-the-six-surfaces).

---

## Three things it does not do

Each one is enforced by a structural choice in the code, not by a request in the prompt.

1. **It does not invent a result.** If a web search returns nothing, the answer is "I found nothing",
   not a plausible-sounding summary. If a document is not in the corpus, the answer is a miss. Search
   results arrive as raw quoted data with source paths — no scores, no instructions embedded in the
   content.

2. **It does not claim to have saved something it did not save.** Memory writes go through a tool that
   requires a verbatim quote. Without a tool call there is no saved fact, and the prompt forbids saying
   otherwise.

3. **It does not report "no problems" when it means "I did not look".** The reporting rule is "no
   findings within this scope", followed by what was checked and what was not.

Raw data in search results, a quote-required memory writer and an audit trail that records coverage
rather than conclusions are what hold these three in place.

---

## Where to go next

- To use it → [Getting Started](02-getting-started.md)
- To see what it can do → [Features](03-features.md) and [Capabilities](04-capabilities.md)
- To see what it costs → [Plans and Billing](05-plans-and-billing.md)
- To see what it cannot do → [Limits](06-limits.md)
- To see how it is built → [Architecture](07-architecture.md)
