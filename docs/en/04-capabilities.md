# Capabilities

Cirrel exposes **96 registered tools** and **4 route-only offers**, grouped into **28 drawers**
across **6 domains**. Twelve tools are available on every request.

Read from `tools/_registry.py::BY_NAME` and `tools/groups.py` at commit `173fff3`.

---

## 1. How tools reach the model

The model does not see 96 tools. It sees twelve, plus one opener.

```
12 always-on tools
        │
        ▼
tool_open_group(domain)      lists the drawers in that domain
        │
        ▼
tool_open_group(category)    activates at most 5 concrete tools
        │
        ▼
the activated tools appear on the NEXT tool call in the same turn
```

This is why a drawer whose children are all unavailable in a given process is not offered at all:
opening it would be a promise the process cannot keep.

### The twelve always-on tools

| Tool | What it does |
|---|---|
| `web_search` | Search the web through layered providers |
| `web_fetch` | Fetch one URL and return its content |
| `memory_write_claim` | Store a durable claim, requires a verbatim quote |
| `media_recall` | Retrieve a previously generated artifact |
| `reminder_schedule` | Create a reminder |
| `reminder_list` | List reminders |
| `reminder_cancel` | Cancel a reminder |
| `skill_load` | Load one of 19 shipped skills |
| `telegram_react_to_message` | Add or remove a reaction |
| `interaction_ask_user` | Ask a question with buttons, waits 90 s |
| `media_generate_image` | Generate an image |
| `media_speak_aloud` | Generate a voice note |

The last three are also route-only: they are offered as routes without a registry schema, so they
do not pass through the registry gate that would enforce a per-tool cap.

---

## 2. Domains and drawers

| Domain | Drawers | Tools reachable |
|---|---|---|
| `telegram` | 19 | 62 |
| `execution` | 4 | 6 |
| `retrieval` | 1 | 4 |
| `account` | 1 | 3 |
| `memory` | 1 | 2 |
| `web` | 1 | 2 |

### `telegram` — 19 drawers

| Drawer | Tools |
|---|---|
| `telegram_message_write` | send, edit, edit rich, delete, send rich text |
| `telegram_message_copy` | copy one, copy many, forward one, forward many, pin |
| `telegram_message_react` | react, delete reaction, send effect, stop poll |
| `telegram_media_send` | send media, media group, document, contact, location |
| `telegram_file_delivery` | get file |
| `telegram_media_context` | edit media, get chat photo, user profile photos, audios |
| `telegram_poll` | send poll, unpin all |
| `telegram_moderation` | chat info, administrators, member, member count |
| `telegram_guard_actions` | ban, mute, warn |
| `telegram_dump` | dump history, dump job status |
| `telegram_widgets` | send widget, shared widget, ephemeral, menu button |
| `telegram_bot_identity` | get me, bot info, bot capabilities, set commands |
| `telegram_bot_profile` | set name, set description, default admin rights, manage link |
| `telegram_read_chat` | gifts, star transactions, unique gift, share theme backdrops, forum icons |
| `telegram_read_profile` | user gifts, chat boosts, star balance, gift catalogue |
| `telegram_read_boosts` | user chat boosts, available gifts |
| `telegram_business` | business connection, invoice link, send invoice, edit widget data |
| `telegram_managed_bots` | manage bot status, edit shared widget data |
| `telegram_payments` | send invoice, create invoice link, star balance, star transactions |
| `telegram_payments_read` | get star transactions, available gifts, get unique gift |

### `execution` — 4 drawers

| Drawer | Tools |
|---|---|
| `execution_bash` | `execution_run_bash` |
| `execution_files` | read file, write file, list directory |
| `execution_terminal` | `execution_run_pty` |
| `execution_workspace` | `execution_workspace` |

### `retrieval`, `account`, `memory`, `web`

| Drawer | Tools |
|---|---|
| `retrieval_corpus` | search, get chunk, ingest document, forget document |
| `account_profile` | get, set name, set timezone |
| `memory_claims` | get, explain |
| `web_map_crawl` | map site, crawl site |

---

## 3. Moderation, gated at Guard

Eleven tools require the Guard plan or above. All of them mutate a chat on behalf of the operator.

| Tool | Effect |
|---|---|
| `guard_ban` | Remove a member and prevent return |
| `guard_mute` | Restrict a member from sending |
| `guard_unmute` | Restore a member's ability to send |
| `guard_unban` | Lift a ban |
| `guard_warn` | Record a warning |
| `guard_delete` | Delete a message |
| `guard_captcha_toggle` | Turn the join captcha on or off |
| `telegram_dump_history` | Export chat history |
| `telegram_dump_job_status` | Read a dump job |
| `telegram_manage_bot_link` | Change a managed bot's link |
| `telegram_manage_bot_status` | Enable or disable a managed bot |

The gate is `tools/_registry.py::plan_denial`, called before the executor. A refusal is returned as
the tool result and the executor never runs.

---

## 4. Skills

Nineteen skills ship with the product, loaded on demand through `skill_load`.

| Skill | Purpose |
|---|---|
| `approval-decision-brief` | Write a decision brief for an approval |
| `bot-to-bot-coordination` | Coordinate with another bot |
| `command-workflow` | Structure a multi-command task |
| `conversation-reply-craft` | Shape a reply to a conversation |
| `corpus-evidence-answer` | Answer from the corpus with citations |
| `data-backed-report` | Build a report from measured data |
| `deliver-files-as-attachments` | Deliver generated files |
| `frontend-design` | Build a Mini App surface |
| `image-prompt-craft` | Write an image prompt |
| `managed-bot-lifecycle` | Operate a managed bot |
| `professional-docx` | Produce a Word document |
| `professional-pdf` | Produce a PDF |
| `professional-slides` | Produce slides |
| `professional-xlsx` | Produce a spreadsheet |
| `shell-command-craft` | Write a shell command for the sandbox |
| `tenant-isolation-handoff` | Hand a task between tenants |
| `verified-delivery` | Verify a delivery before claiming it |
| `web-research-triangulation` | Cross-check a claim across sources |
| `widget-ui-design` | Design a Telegram widget |

A skill is a set of instructions. Loading one changes what the model knows, not what it is
permitted to do.

---

## 5. What the tool count does not tell you

Four numbers that appear elsewhere and how to read them:

**96 registry tools + 4 route-only = 100 offers.** Both numbers are correct; they count different
things. A route-only offer has no JSON schema in the registry, so it cannot be listed in a tool-call
payload.

**28 drawers, not 32.** `tools/drawer_copy.py` defines 32 drawer blocks; `set_offered` drops the ones
whose children are all absent in this process. At commit `173fff3` all 28 survive. The number of
drawers a user sees is therefore a function of which optional extras are installed.

**19 drawers under `telegram` is not 19 tools.** Several drawers hold the same tool when the tool
belongs to two capabilities; the registry guarantees a tool belongs to exactly one drawer.

**The tier document in the product repository is stale.** It says 92 registry tools. The registry
holds 96. Two gate tests fail because of that gap, and they are listed in
[Limits](06-limits.md#3-the-test-suite) rather than fixed by editing the document to match the code.

---

## 6. What has no tool

Capabilities the product does not expose, so the model cannot claim them:

| Not available | Note |
|---|---|
| Read another chat's history through the Bot API | Impossible without a user-account session. The surface block tells the model its real reach |
| Send a message as a user account | No tool accepts a session string; per-client sessions were removed |
| Schedule a one-off message at an exact future time | Reminders exist; a queued send does not |
| Create a group or channel | Telegram does not allow bots to do this |
| Read a channel's history | Same Bot API limit |
| Access the internet from a Free or Guard sandbox | Daytona runs with network blocked |
| Exceed 20 MB per file download | Telegram's bot-side cap |

---

Next: [Plans and Billing](05-plans-and-billing.md).
