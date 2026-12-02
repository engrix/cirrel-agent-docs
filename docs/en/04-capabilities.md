# Capabilities

> **Status:** current
> **Verified against:** `cirrel-agent` @ `f469dd9`, 2026-12-02
> **Sources:** `backend/src/cirrel/tools/_registry.py`, `tools/groups.py`,
> `tools/drawer_copy.py`, `tools/_spec.py`, `tools/telegram/*`, `tools/web/`, `tools/retrieval/`,
> `tools/generation/`, `tools/memory/`, `tools/execution/`, `tools/profile/`
> **Live counts:** read by importing the registry — 96 registry tools + 4 route-only = **100 callable
> actions**, 8 domains, 30 drawers, 11 always-on.

---

## The number, and what it does not mean

Cirrel has **100 callable actions**. That number is real and mechanically maintained: a test asserts
every registered tool has a row in the tier table, and a count mismatch fails the suite.

It does **not** mean the model sees 100 tools on every request. It sees **11**, and opens the rest on
demand. That distinction is the whole design, and it is worth understanding before the inventory.

---

## Why drawers exist

Dumping 96 tool schemas into every request causes a measurable problem: the model picks worse tools.
Not because it is confused, but because 96 similar-looking names compete for attention and the model
starts matching on words instead of on the operation it needs.

So the registry is organised in **three layers**:

```
DOMAIN      a group of related jobs        "change this chat"
  CATEGORY    one drawer inside a domain   "message_write"
    CHILD       one callable action        "telegram_pin_message"
```

- The model always sees the 8 domains, each with a one-line *when to use this* hint.
- It calls `tool_open_group` with a domain → gets the categories with their own hints.
- It calls `tool_open_group` again with a category → up to 5 concrete tools become visible **on its
  next call in the same turn**.
- Drawers decay: a drawer opened but unused auto-closes after a few rounds, and the result carries a
  countdown so the model can plan around it instead of being surprised.

`assert_registry_is_complete()` runs at import and fails hard if any registry tool belongs to no
drawer and is not core. The taxonomy cannot silently drift from the registry.

### The 11 always-on tools

These are available on every request with no drawer:

| Tool | Why it is core |
|---|---|
| `web_search` | A live fact is the most common need; hiding it behind a drawer recreates the "can't look anything up" bug |
| `web_fetch` | The natural follow-up to a search |
| `media_recall` | Reading back an earlier photo is a core ability, not a drawer |
| `media_generate_image` | Route-only, but core: generation is a top-level action |
| `media_speak_aloud` | Route-only, same reason |
| `interaction_ask_user` | Route-only. Asking one question with buttons must never require opening a drawer |
| `reminder_schedule` / `reminder_list` / `reminder_cancel` | Used constantly and generic across domains |
| `skill_load` | Playbooks are data. The loader must be reachable or the model claims a documented procedure does not exist |
| `memory_write_claim` | **Deliberately core.** The root cause of an earlier "notes are empty" defect was that no writer was reachable at all |

`memory_explain` and `memory_get` are read-only siblings, so they stay in the `memory_claims` drawer
rather than consuming a core slot.

---

## The 8 domains

| Domain | When it is the right place | Drawers |
|---|---|---|
| **telegram** | A client asks you to change the conversation you are in: pin the price, react, fix your own typo, check who runs this group. Creating the client's own bot under this manager bot lives here too. Scoped to this chat and the bot's own account | 20 |
| **generation** | The answer needs an image or a voice note that does not exist yet, made from a description in this turn. New bytes, not editing a photo the client already sent | 1 |
| **web** | A fact could have changed since you last saw it. When memory alone would be a guess, go outside and come back with a source | 2 |
| **retrieval** | The question is about something this client supplied or confirmed: their price list, a signed note, a decision from an earlier meeting. A closed, trusted corpus — a miss is a miss, not a web guess | 1 |
| **interaction** | You are one detail short and only the client can supply it, or a choice is genuinely theirs | 1 |
| **memory** | The client wants you to come back later, on a date or after a delay, without being asked again | 2 |
| **account** | The client's own profile data: timezone, display name, the clock that makes "today" real | 1 |
| **execution** | A claim needs a real command to verify it: inspect a file, run a short script, check a package, fetch a page with outbound internet | 2 |

---

## Inventory: telegram (75 actions, 20 drawers)

### Messages you write
`telegram_pin_message` · `telegram_react_to_message` · `telegram_edit_bot_message` ·
`telegram_delete_bot_message` · `telegram_send_rich_text` · `telegram_send_effect` ·
`telegram_edit_bot_message_rich` · `telegram_send_ephemeral`

### Media delivery
`telegram_send_media` · `telegram_send_media_group` · `telegram_edit_media` ·
`telegram_send_venue` · `telegram_send_location` · `telegram_send_contact` ·
`telegram_send_dice` · `telegram_send_document`

### Copy and delete
`telegram_forward_message` · `telegram_copy_message` · `telegram_forward_messages` ·
`telegram_copy_messages` · `telegram_delete_messages` · `telegram_delete_reaction` ·
`telegram_unpin_all`

### Polls
`telegram_send_poll` · `telegram_stop_poll`

### Files and media context
`telegram_get_file` · `telegram_user_profile_photos` · `telegram_user_profile_audios`

### Moderation *(Guard and above)*
`guard_ban` · `guard_unban` · `guard_mute` · `guard_unmute` · `guard_warn` · `guard_delete` ·
`guard_captcha_toggle`

### Dump *(Guard and above)*
`telegram_dump_history` · `telegram_dump_job_status`

### Widgets
`telegram_send_widget` · `telegram_send_shared_widget` · `telegram_edit_widget_data` ·
`telegram_edit_shared_widget_data`

### Bot identity
`telegram_bot_info` · `telegram_chat_info` · `telegram_menu_button` · `telegram_get_unique_gift` ·
`telegram_get_chat_share_theme_backdrops` · `telegram_set_bot_commands` *(owner-only)* ·
`telegram_set_bot_name` *(owner-only)* · `telegram_set_bot_description` *(owner-only)*

### Bot API facts (read-only)
`telegram_get_me` · `telegram_get_my_star_balance` · `telegram_get_star_transactions` ·
`telegram_get_available_gifts` · `telegram_get_my_default_administrator_rights` ·
`telegram_get_chat_menu_button` · `telegram_get_chat_administrators` ·
`telegram_get_chat_member_count` · `telegram_get_chat_member` ·
`telegram_get_user_profile_photos` · `telegram_get_user_profile_audios` ·
`telegram_get_forum_topic_icon_stickers` · `telegram_get_user_gifts` · `telegram_get_chat_gifts` ·
`telegram_get_user_chat_boosts` · `telegram_get_business_connection` ·
`telegram_business_connection_status` · `telegram_bot_capabilities` · `telegram_send_bot_message`

### Managed bots *(Guard and above)*
`telegram_manage_bot_status` · `telegram_manage_bot_link`

### Payments
`telegram_create_invoice_link` · `telegram_send_invoice` · `telegram_star_balance` ·
`telegram_star_transactions` · `telegram_available_gifts`

---

## Inventory: everything else (21 registry tools + 4 route-only)

Registry count per domain, measured by importing the registry (`tools/_registry.py` + `tools/groups.py`):

| Domain | Registry tools | Drawers |
|---|---|---|
| telegram | 75 | 20 |
| memory | 5 | 2 (`memory_claims`, `memory_reminders`) |
| web | 4 | 2 (`web_search_fetch`, `web_map_crawl`) |
| retrieval | 4 | 1 (`retrieval_corpus`) |
| account | 3 | 1 (`account_profile`) |
| execution | 2 | 2 (`execution_bash`, `execution_workspace`) |
| generation | 1 | 1 (`generation_visual`) |
| core (no drawer) | 2 | — |
| **total** | **96** | **30** |

### Web (4)
`web_search` · `web_fetch` · `web_map` · `web_crawl`

### Retrieval (4)
`rag_search` · `rag_get_chunk` · `rag_ingest_document` · `rag_forget_document`

### Memory and reminders (5)
`memory_explain` · `memory_get` (read-only, `memory_claims` drawer) ·
`reminder_schedule` · `reminder_list` · `reminder_cancel` (`memory_reminders` drawer)

### Generation (1 registry + 2 route-only)
`media_recall` (registry) · `media_generate_image` · `media_speak_aloud` (route-only)

### Execution (2)
`execution_run_bash` · `execution_workspace`

### Account (3)
`profile_get` · `profile_set_timezone` · `profile_set_name`

### Core with no drawer (2)
`memory_write_claim` · `skill_load`

### Route-only (4)
`interaction_ask_user` · `media_generate_image` · `media_speak_aloud` · `tool_open_group`

The `interaction` domain has one drawer (`interaction_decision`) whose only child is
`interaction_ask_user` — which is route-only, so it contributes zero registry tools while still being
a real offer.

---

## Tiers: who can call what

Two independent axes, often confused:

**Access tier** — which plan may use the tool. Read live from `ToolSpec.min_plan`. In practice only
two values are used: `free` and `guard`. There is no `pro`-only or `bundle`-only tool. Tools marked
`admin-owner` are refused for every served client regardless of plan, because their mutations affect
the whole bot token:

```
telegram_set_bot_commands · telegram_set_bot_name · telegram_set_bot_description
```

**Exposure tier** — when the schema reaches the model: `ALWAYS_ON` (11), drawer child (94 registry
tools + 3 route-only names), `ROUTE_ONLY` (4), or `CONDITIONAL_TOOLS` (1: `proactive_resolve`, only
offered on a turn that actually has a handoff to resolve).

A `free` tool can still be asleep in a drawer. An `admin-owner` tool still has an exposure tier. The
two axes do not imply each other.

---

## What the tools deliberately cannot do

Worth stating, because "100 tools" invites the wrong assumption:

| Cannot | Why |
|---|---|
| Accept a `profile_id` argument | The transport attaches `ProfileContext`. A tool that took a profile id could send as the wrong identity — the single worst bug class in a multi-identity agent |
| Store a client-supplied Telethon session | Removed by owner ruling. No tool accepts a session string, none is stored |
| Read another tenant's data | Stores resolve through the running turn's tenant. The RAG corpus additionally has row-level security with a tenant GUC |
| Send a broadcast outside its quota | Broadcast is metered per plan with an aggregate rate clamp |
| Change its own policy or credentials | Protected paths require the owner, and internal-harm methods are denied deployment-wide |
| Reach a chat the bot was never added to | That is a platform fact, not a limitation to be worked around. The `[SURFACE]` block tells the model its actual reach each turn, including the gap |

---

## Route-only offers

Four tools are assembled outside the `ToolSpec` registry but are real offers to the model:

| Tool | What it does |
|---|---|
| `tool_open_group` | Two-stage drawer opening. Enum is the union of domain and category names |
| `interaction_ask_user` | Sends a question with buttons. 90-second timeout, because a button that blocks a worker for four minutes is worse than one that expires |
| `media_generate_image` | Produces image bytes through the media provider, then sends them |
| `media_speak_aloud` | Same for a voice note |

They carry no `min_plan`, so all four are free.

---

## How to verify these numbers yourself

From the product repo:

```bash
python -c "import sys; sys.path.insert(0,'backend/src')
from cirrel.tools import _registry as R, groups as G
print(len(R.BY_NAME), len(G.GROUPS), len(G.DOMAINS), len(G.ALWAYS_ON))"
```

If that prints something other than `96 30 8 11`, this document is stale and should be updated —
which is exactly the kind of claim these docs are supposed to make checkable.

---

Next: [Plans and billing](05-plans-and-billing.md).
