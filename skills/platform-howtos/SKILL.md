---
name: platform-howtos
description: >
  How to use CloudSprite from this plugin: sign in, set organization, team
  and project scope, search and change datasets (writes are shown first;
  deletes need typed confirmation), search product docs and file feedback.
  Use when the user is new to the plugin, asks how CloudSprite works, or hits
  sign-in or scope errors.
---

# CloudSprite from the assistant

This plugin connects the assistant to CloudSprite. You act as the
**signed-in user**, and tools run with that user's permissions. The plugin
contains no CloudSprite API key.

## 1. Sign in

The MCP server is `https://api.cloudsprite.io/mcp` (Streamable HTTP).
Customers do not configure this URL. Do not mention other environments.

The client runs OAuth 2.1 with PKCE. Authorization-server metadata is
discovered from the MCP URL (`/.well-known/oauth-authorization-server`).
Tokens stay in the client.

If tools fail with **401** or "unauthorized":

- Ask the user to complete CloudSprite sign-in in the client.
- Do not collect passwords or paste tokens into chat.
- If the server is unreachable or the tool list is empty, say so.

## 2. Set scope

CloudSprite data is organized as organization, team, then project. Set scope
before searching.

Typical order:

1. `whoami` or `get_scope`: the current user and the scope already set
2. `list_orgs`, `list_teams`, `list_projects`: only what the user can see
3. `set_scope`: the organization, team and project for the rest of the session

If a tool returns a permission error, relay it. Do not retry against
another tenant.

## 3. Find and change measurement data

Resource tools are split by effect, so the tool name tells you what a call
can do:

| Suffix | Effect | Example |
|-|-|-|
| `_read` | Reads only | `datasets_read`, `notebooks_read`, `cloudscripts_read`, `tags_read` |
| `_write` | Creates or changes data | `datasets_write`, `tags_write`, `notebooks_write` |
| `_delete` | Destructive; needs `confirm_name` | `datasets_delete`, `notebooks_delete` |

Each takes an `action` and `args`. `search_sdk` / `inspect_sdk` describe an
action; a call with wrong arguments returns the expected ones.

| Ask | Tool |
|-|-|
| Which datasets match a name, parameter, or tag? | `datasets_read` (`list_datasets`) |
| Parameters, tags, traces, provenance for one dataset | `get_dataset` |
| Trace shape (range, points, min/max/mean) | `get_trace_summary` |
| Notebooks in the project | `notebooks_read` (`list_notebooks`, `get_notebook_bootstrap`) |
| Saved scripts (CloudScripts) | `cloudscripts_read` (`list_scripts`, `get_script`) |
| Notes on datasets and notebooks | `journals_read`; `journals_write` / `journals_delete` to change notes the assistant wrote |
| Anything else the SDK catalog can read | `use_sdk_read`. Writes go through the `*_write` tools above. |
| Upload a file into a dataset | `upload_datafile` |

Prefer `get_trace_summary` over raw samples: statistics, not arrays. Fetch
raw data (`get_trace_data`) only when the user asks.

**Writes.** This plugin can create and change data as the signed-in user.
Before any write, say what changes and wait for a yes. PUT/PATCH writes
overwrite existing values and clients mark them destructive: quote old and new.
**Deletes** (`*_delete`) need
`confirm_name`: the exact title or slug, typed by the user. Never fill it in
yourself. CloudSprite checks the user's role on every call; do not call REST
`POST`/`PATCH`/`DELETE` yourself.

## 4. Product docs and SDK

| Ask | Tool |
|-|-|
| How does this product feature work? | `search_knowledge` |
| Python SDK method signature, fields, permission | `search_sdk` |

Prefer these over guessing field names. If `search_knowledge` is missing,
say the docs index is not live yet.

## 5. Feedback

Bugs and feature requests: follow the `feedback` skill
(`/cloudsprite:feedback`). Confirm the text, then call `submit_feedback`
(this writes a feedback record). Do not file GitLab issues from the client.

## 6. Safety

- No credentials, tokens, or raw waveforms in the conversation.
- Summaries and ids, not bulk dumps. Tool results go to the user's AI
  provider as part of the conversation.
- Role denials are real: quote them, do not work around them.
- You are not a CloudSprite employee runbook. Do not mention internal
  review agents, Linear, finance, or staff-only tools.
