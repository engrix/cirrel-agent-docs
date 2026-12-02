# Plans and Billing

Four plans. Payment is in Telegram Stars, weekly. There is no monthly billing and no SKU for it.

---

## 1. The plans

| | Free | Guard | Pro | Bundle |
|---|---|---|---|---|
| Price | 0★ | 100★ / week | 250★ / week | 300★ / week |
| Credits per day | 50 | 150 | 250 | 300 |
| Context window | 200k tokens | 750k | 750k | 750k |
| Sandbox | Daytona, no network, 30 min | Daytona, no network, 30 min | E2B, network, 60 min | E2B, network, 60 min |
| Guard actions per day | 0 | 300 | 300 | 500 |
| Broadcast per day | 0 | 100 | 300 | 500 |
| Automation rules (stock) | 0 | 2 | 5 | 10 |
| Dump jobs per day | 0 | 5 | 10 | 20 |

Source: `billing/entitlements.py` (`PLANS`, `QUOTA_DAILY`), `billing/subscription.py`
(`SUBSCRIPTION_SKUS`, `SUBSCRIPTION_DAYS = 7`), `config/tier_config.py` (`DEFAULT_WINDOW_TOKENS`),
`config/limits.py` (`CREDIT_DAILY`), `tools/execution/execution_providers.py`
(`DEFAULT_FREE_TTL_SECONDS = 1800`, `DEFAULT_PRO_TTL_SECONDS = 3600`).

A plan is a rank: `free < guard < pro < bundle`. A tool declares the minimum plan it needs, and the
registry refuses the call when the caller's rank is lower. Eleven tools require
`guard`. None require `pro` or `bundle` — those tiers buy quota and sandbox capability; the tool set is the same.

---

## 2. Credits

**One credit is one model call.** Not one message: a single turn can make up to 24 tool rounds and
several model calls, and each one is metered.

| | Free | Guard | Pro | Bundle |
|---|---|---|---|---|
| Credits per day | 50 | 150 | 250 | 300 |

Credits are spent by the model-call gate, `billing/credit_quota.py::chat_turn_admission`, called
from `agent/loop.py` before every model call. The check and the increment are one atomic
conditional `UPDATE`, so two workers cannot both see the last credit.

Media is metered separately, in credits:

| Action | Credits |
|---|---|
| One generated image | 1 credit per call, subject to a per-day cap |
| One voice note | 1 credit per call, subject to a per-day cap |

The per-day caps are **declared but not enforced** — see section 6.

### Buying credits

| Pack | Stars |
|---|---|
| 25 credits | 25★ |
| 50 credits | 50★ |
| 100 credits | 100★ |
| 250 credits | 250★ |
| 500 credits | 500★ |

One Star is one credit, and credits do not expire while the account exists.

---

## 3. What happens when a limit is reached

Every limit is a hard refusal. Nothing degrades silently, nothing truncates.

| Limit | What the user sees | Where |
|---|---|---|
| Daily credits | The turn stops with a message naming the reset | `agent/loop.py`, `raise RuntimeError(denial)` |
| Plan-gated tool | "This action requires the {plan} plan. Upgrade in Plan." | `tools/_registry.py::plan_denial` |
| Broadcast quota | The send is not recorded and is retried on the next tick | `broadcast/runner.py` |
| Automation quota | A `skipped` row with the reason | `automation/automation_hook.py` |
| Dump jobs | Refused before the job is created | `tools/dump/dump_tools.py` |
| Mini App | HTTP 403 with `plan_required` or `quota_exceeded` | `ops/webapp_features_helpers.py` |

Usage that exceeds a quota is still recorded (`billing/entitlements.py::usage_incr`), so the
operator can see how far over a tenant went rather than losing the evidence.

---

## 4. The 24-hour free pass

A new account gets the **Pro plan for 24 hours**, once, with no payment method.

| Property | Value |
|---|---|
| Plan granted | `pro` (`subscription.py::FREE_PASS_PLAN`) |
| Duration | 24 hours (`FREE_PASS_HOURS`) |
| Times per tenant | Once |
| Requires payment | No |

It unlocks 250 credits, the 750k window, and the E2B sandbox with network access.

It is refused if the tenant has already claimed it, if any subscription payment exists in
`credit_ledger`, if the effective plan is not `free`, or if a legacy trial date is still set. The
claim is a single `INSERT … ON CONFLICT DO NOTHING` under the connection lock, so a double-tap
cannot produce two passes.

---

## 5. Payment mechanics

| Question | Answer |
|---|---|
| Currency | Telegram Stars. No card, no bank transfer, no invoice |
| Period | 7 days per subscription payment |
| Renewal | Manual. The subscription does not auto-renew; when the week ends the tenant returns to `free` |
| Refunds | Handled through `/paysupport` inside the bot |
| Where the receipt lives | `stars_payments` and `credit_ledger` in PostgreSQL, both tenant-scoped |

Prices are quoted in Stars because that is the only currency the product accepts. There is no
currency conversion in the product, and no local price list.

---

## 6. What is displayed but not enforced

This section exists because the Mini App shows numbers the backend does not check. Stating it is
more useful than letting a buyer discover it.

| Displayed limit | Shown as | Reality |
|---|---|---|
| Chat turns per day | 15 / 100 / 300 / 300 | **Never metered.** The enforced limit is the credit budget (50 / 150 / 250 / 300 model calls). The chat counter has no writer anywhere in the backend |
| Guard actions per day | 0 / 300 / 300 / 500 | **Never metered.** The value is defined and rendered; no code path increments or checks it |
| Image generation cap | 2 / 5 / 25 / 25 per day | **Unreachable.** The cap is keyed `generate_image` and `tts`, but the real tools are route-only (`media_generate_image`, `media_speak_aloud`) and bypass the registry gate that would enforce it |
| Automation rules | "per day" | Wrong unit. It counts concurrently enabled rules, and does not reset daily |

Two consequences worth knowing:

The credit meter is charged against tenant `""` rather than the caller's tenant, because
`AgentLoop` is constructed without a `tenant` argument in
`transport/telegram/control_wiring.py`. Every tenant therefore draws from one shared Free-ceiling
pool. On a single-tenant deployment this is invisible; on a public one it is a real defect.

Media generation still spends credits, so the budget is bounded. What is missing is the finer per-tool cap; the overall meter works.

---

## 7. What a plan does not buy

| Not included | Note |
|---|---|
| Priority model access | Every plan uses the same model chain with the same timeouts |
| Faster responses | No latency tiering exists |
| More tools | Eleven tools need Guard. Nothing needs Pro or Bundle |
| Support SLA | Support is one Telegram handle with no ticket queue |
| Data export on demand | History export exists as a feature with no contractual guarantee |
| Uptime guarantee | One VPS, no redundancy. This is stated in [Limits](06-limits.md) |

---

Next: [Limits](06-limits.md).
