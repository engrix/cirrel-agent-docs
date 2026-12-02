# FAQ

Answers that are short because the honest answer is short. Where the answer is "no" or "not yet", it
says so in the first sentence.

---

**What is Cirrel?**

A management agent for Telegram. One deployment serves many accounts, each with its own stores,
memory, quota and credits. It answers messages, moderates groups, runs scheduled work, and asks
before doing anything irreversible.

---

**Is it finished?**

No. Version 0.1.0, in beta, running against real traffic on one VPS. The defects are enumerated in
[Limits](06-limits.md), including the twelve failing tests.

---

**Can I use it right now?**

Open [@cirrelbot](https://t.me/cirrelbot). Whether you get served depends on the deployment's
`CIRREL_ACCESS` mode. In `owner` mode, only the operator and named admins are served, and everyone
else receives one refusal.

---

**What does it cost?**

Four plans in Telegram Stars, weekly: Free at 0, Guard at 100, Pro at 250, Bundle at 300. A credit
is one model call. Details, and the three quotas that are displayed but never metered, are in
[Plans and Billing](05-plans-and-billing.md).

---

**Does it auto-renew?**

No. A subscription payment buys seven days. When the week ends the tenant returns to Free. There is
no stored payment method and no recurring charge.

---

**What happens if I run out of credits?**

The turn stops with a message naming the reset. Nothing degrades silently and nothing is truncated.
Credits reset daily.

---

**Can it read my other chats?**

Only chats the bot has been added to, and only through the Bot API. It cannot read a chat it was
never added to, and it cannot act as your user account. Before every turn the agent is told which
surface it is on and what that surface can actually reach, because an earlier build told a client it
could not see other chats while the tools were available.

---

**Can it send messages as me?**

No. Per-client Telethon sessions were removed by owner ruling. No tool accepts a session string and
no session is stored.

---

**What happens when it is not sure?**

Retrieval returns one of four states and two of them are failures. `FAILED` means the evidence engine
broke; `KB_MISS` means the corpus has no match. Neither becomes an answer. If a number cannot be read
from a tool, a file or a query, the answer is that it cannot be determined.

---

**Can it lie about what it did?**

It can, in the sense that any language model can produce a wrong sentence. What the architecture does
is make specific lies expensive. A write must be re-read before it is reported. A memory claim needs a
verbatim quote that the store mechanically checks. The audit trail records the tool call, not the
model's description of it.

---

**What is the audit trail for?**

Answering "what did it do while I was away" with facts instead of a summary written by the same model
that acted. A trigger rejects `UPDATE` and `DELETE`, each row stores the hash of the previous row, and
the append takes an advisory lock so two processes cannot fork the chain.

One caveat: the layer that writes the chain root outside the database runs only when an operator
invokes it. There is no timer. That is stated in [Features](03-features.md).

---

**Does it work in groups?**

Yes. Moderation actions require the Guard plan. In a group the agent knows it is on a group surface,
which changes what it considers reachable.

---

**Which languages?**

Nine: English, Indonesian, Chinese, Japanese, Korean, Spanish, German, French, and Other. Internally
the model works in English and mirrors your language in the reply. The language setting is stored per
tenant.

---

**Can I run my own deployment?**

The product is closed source. This repository is documentation. The deployment shape is two systemd
services and one PostgreSQL database on one VPS, described in [Architecture](07-architecture.md).

---

**Is there an API?**

No public API. There is a Mini App served by the ops process and an ops console on localhost, both
internal to the deployment.

---

**What about a web or Discord version?**

Not built. The contracts exist in `agent/ports.py` and the `discord_` tool namespace is reserved, but
no implementation exists. Anything describing those as available is wrong.

---

**How is it tested?**

251 test files, run against a real PostgreSQL 16 instance with pgvector. The last full run was 3146
passed, 12 failed, 4 skipped, 1 xfailed, 735 subtests, in 25 minutes 37 seconds. GitHub Actions runs
the same suite on every push. There is no line coverage configured, so no coverage percentage is
quoted anywhere.

---

**Why are there failing tests in a product you are showing off?**

Because the alternative is hiding them. All twelve are gate tests that caught real drift: a stale
tool count in the product's own tier document, a prompt section that grew past its baseline, a module
in the size danger zone with no recorded reason. They are listed by name in
[Limits](06-limits.md#3-the-test-suite).

---

**What is the hardest part of this system?**

The gate. Deciding whether an action is reversible is a classification problem over a tool name and
its arguments, and getting it wrong in one direction means a user loses data while getting it wrong in
the other means the product is unusable. That is why the bot path's classifier takes no model input at
all, and why the CLI path merges the model's opinion with `worst()` instead of trusting it.

---

**Where do I report a bug?**

Documentation errors: open an issue in this repository. Product support: [@engrix](https://t.me/engrix).
Payment questions: `/paysupport` inside the bot.

---

Back to: [README](../../README.md) · [Architecture](07-architecture.md)
