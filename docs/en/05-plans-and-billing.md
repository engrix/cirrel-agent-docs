# Plans and Billing

> **Status:** current
> **Verified against:** `cirrel-agent` @ `f469dd9`, 2026-12-02
> **Sources:** `billing/entitlements.py`, `billing/subscription.py`, `billing/credits.py`,
> `config/limits.py`, `config/tier_config.py`, `frontend/src/data.js`, `docs/architecture.md` §5
> **Live values:** read by importing the billing modules, not copied from prose.

---

## Four plans

| Plan | Price | Weekly Stars SKU |
|---|---|---|
| **Free** | 0 | — |
| **Guard** | 100 ★ / week | `guard_w` |
| **Pro** | 250 ★ / week | `pro_w` |
| **Bundle** | 300 ★ / week | `bundle_w` |

Prices are **weekly** and paid in **Telegram Stars**. Monthly plans are phase 2 and are not marketed
today — there is no monthly SKU in the code, so nobody can buy one.

The public framing is **"Pro is 5× Free"**, which refers to the credit pool (250 vs 50), not to a
blanket five-times-everything.

A package you are already on is **not buyable**: a second payment would restart the week instead of
extending it. The button is disabled rather than accepting money it cannot honour.

---

## Credits — the unit that actually costs money

**1 credit = 1 LLM call.** Not one message. Every tool-loop iteration is a call, so a single turn
that uses five tools costs about six credits.

That definition matters more than any other number on this page, because it is what makes the quota
predictable: the expensive thing is model calls, so the quota counts model calls.

| Plan | Credits per day (UTC) |
|---|---|
| Free | 50 |
| Guard | 150 |
| Pro | 250 |
| Bundle | 300 |

Source: `CREDIT_DAILY` in `config/limits.py`.

- The day resets at **midnight UTC**, not at your local midnight. That is a deliberate simplicity
  trade: one global boundary instead of per-tenant rolling windows.
- Top-ups: 25 / 50 / 100 / 250 / 500 Stars, where **1 Star = 1 credit**, minimum 25 per transaction.
  Credits never expire.
- Unknown or missing plan data reads as **0**, not as unlimited — fail closed.

---

## Feature quotas (separate from credits)

Credits meter model calls. Feature quotas meter **actions**, per feature, per day. Both apply.

| Feature | Free | Guard | Pro | Bundle |
|---|---|---|---|---|
| Chat turns | 15 | 100 | 300 | 300 |
| Guard actions (moderation) | — | 300 | 300 | 500 |
| Broadcast sends | — | 100 | 300 | 500 |
| Automation rules (active) | — | 2 | 5 | 10 |
| Dump jobs | — | 5 | 10 | 20 |
| Automation executions | — | 2 | 5 | 10 |

Source: `QUOTA_DAILY` in `billing/entitlements.py`. A dash means the feature is not in that plan at
all — not "zero allowed today", but "not included".

Note the units carefully:

- **Automation rules** is a *stock* of active rules, not a per-day count. The card in the Mini App
  says "rules", never "per day", for exactly this reason.
- **Automation executions** is the separate per-day counter for the message hook firing those rules.

---

## Metered media tools

Two tools have their own daily caps **on top of** the credit pool:

| Tool | Free | Guard | Pro | Bundle |
|---|---|---|---|---|
| `media_generate_image` | 2 | 5 | 25 | 25 |
| `media_speak_aloud` | 10 | 20 | 100 | 100 |

Source: `PER_TOOL_DAILY` in `config/limits.py`. A plan not listed for a tool reads **0**.

Why the caps exist: image and TTS generation cost real provider money per call, far more than a chat
completion. An unmetered image tool on a 50-credit plan is a way to lose money faster than the plan
earns it.

---

## Context window per plan

| Plan | Context window | Auto-compaction |
|---|---|---|
| Free | 200,000 tokens | on |
| Guard | 750,000 tokens | on |
| Pro | 750,000 tokens | on |
| Bundle | 750,000 tokens | on |

Source: `DEFAULT_WINDOW_TOKENS` in `config/tier_config.py`. Compaction fires at 0.7 of the window, or
when the bounded turn window reaches 0.5 of the history cap — whichever comes first.

These are **DB-overridable per tier** through the `settings` table, so an operator can change a
window without a deploy. The constants above are the fail-closed fallback when the store is
unreachable.

A 1M-token ceiling exists process-wide; a tier value above it is rejected and the default is used.

---

## The 24-hour free pass

Replacing the old 3-day trial, which was retired.

- **What:** 24 hours of Pro-equivalent access.
- **Who:** once per tenant, and only if all four gates pass:

| Gate | Condition |
|---|---|
| a | Never claimed before |
| b | Never paid for a subscription — even one that has since expired |
| c | Effective plan is currently `free` |
| d | Never consumed the legacy 3-day trial |

- **Result codes:** `ok` / `already_claimed` / `already_paid` / `trial_used` / `not_eligible`.
- **Not extendable.** Claim it, use 24 hours, done. A second claim is refused, not queued.
- Claimed from the Plan page in the Mini App, through `/api/webapp/free-pass/claim`.

The race is handled at the database level: two concurrent claims hit an `INSERT … ON CONFLICT DO
NOTHING` and the rowcount picks exactly one winner. The loser reads `already_claimed`.

---

## How payment actually works

1. The Mini App asks the server to mint an invoice for a **SKU**, not for an amount.
2. The server locks the price: `cirrel:<tenant>:<sku>` is the payload, and the SKU table owns the
   Stars amount.
3. Telegram's own payment sheet resolves the payment.
4. On `successful_payment`, the server re-validates: does the payload map to a SKU, and does the
   amount paid **exactly** equal that SKU's price?
   - Match → grant.
   - Payload matches a SKU but the amount differs → **rejected** as `amount_mismatch`.
   - Unmappable legacy payload → granted as credits equal to the nominal amount actually paid,
     because the money already moved and refunding is worse than honouring it.

That last rule is a deliberate honesty trade-off: the server never lets the *paid amount* decide what
the product is, but it also never silently keeps money for nothing.

Grants go through an **idempotent outbox**, not a direct write in the payment handler. A replayed
webhook with the same charge id returns `already_charged` and does not extend the subscription again.

---

## What the product will not do with money

- **It will not adjust or refund money in chat.** `/paysupport` routes you to the owner's support
  contact. The bot has no refund verb.
- **It will not honour a forged invoice.** Payload and price are validated server-side.
- **It will not grant a plan from a chat message.** Plan state lives in the entitlement tables, not
  in a conversation.
- **It will not pretend a payment succeeded.** The Stars screen shows failure states with haptic and
  honest colour, and the Plan screen disables purchase while the package list cannot be loaded.

---

## Where to see your own numbers

Inside the bot: `/stars` shows your payment total.

In the Mini App:

| Screen | Shows |
|---|---|
| Plan | Your package, what each package includes, buy / top-up / claim free pass |
| Usage | `credits {used, limit, reset_at}` and per-tool usage |
| Stars | Payment status and history |

The Mini App and the bot read the **same** PostgreSQL rows since the storage consolidation, so a
package bought in the Mini App shows up in the bot immediately. That was a real bug before the
consolidation — the two surfaces read from different databases — and it is fixed rather than
documented as a quirk.

---

## Fair-use boundaries that are not prices

Two limits exist for stability, not monetisation, and they apply regardless of plan:

- **20 turns per minute per tenant** (`TURN_RATE_LIMIT`). Prevents one tenant from starving the
  others' worker slots.
- **240 model calls per 60 seconds per tenant** (`MODEL_CALL_LIMIT`). Bounds the expensive dimension
  rather than just the turn count, since one turn can legitimately make 24 model calls.

Hitting either one produces a rate-limit reply, not a silent drop.

---

Next: [Limits and honesty](06-limits-and-honesty.md) — the part most products leave out.
