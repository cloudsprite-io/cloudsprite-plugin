---
name: datasets
description: >
  Find and manage CloudSprite datasets, parameters, tags, and notebook
  membership through the CloudSprite MCP tools. Use when the user asks which
  datasets match a parameter or tag, what is on a dataset, which notebooks
  contain a trace, or wants to tag, edit, or delete datasets. Reads run
  directly; writes are shown first, and deletes need typed confirmation.
---

# CloudSprite datasets

Find, describe, and (when asked) change datasets in the signed-in user's
current project. Call the **MCP tools** directly. Do not generate scripts and
do not call the REST API with a token. CloudSprite applies the user's role to
every call, so a permission error is real: relay it, do not work around it.

## Which tools read and which write

| Effect | Tools |
|-|-|
| Read | `datasets_read`, `tags_read`, `parameters_read`, `notebooks_read`, `journals_read`, `search_read`, `get_dataset`, `get_trace_summary` |
| Write (create or change) | `datasets_write`, `tags_write`, `parameters_write`, `notebooks_write`, `journals_write` |
| Delete (destructive) | `datasets_delete`, `tags_delete`, `parameters_delete`, `notebooks_delete`, `journals_delete` |

Resource tools take `action` plus `args`. Check which filters an action
accepts with `inspect_sdk` before relying on one; a call with wrong arguments
also returns the expected ones. If a filter is not supported, list and filter
the results yourself, and say so.

## Setup

1. Confirm MCP is connected. If not, tell the user to finish sign-in.
2. `get_scope` (or `whoami`). If team/project is unset, use `list_teams` /
   `list_projects` and `set_scope` with their choice.
3. Then search.

## Finding datasets (read)

| User says | Do |
|-|-|
| "Which datasets in this project have lot=15?" | `datasets_read` `list_datasets` with the parameter filter `lot` = `"15"` (values are strings) |
| "Show datasets tagged needs-review" | `datasets_read` `list_datasets` with the tag filter; `tags_read` `list_tags` to find the tag |
| "What is on dataset ABC?" | `datasets_read` `list_datasets` to get the id, then `get_dataset` |
| "What traces does it have?" | `get_dataset` (inventory), then `get_trace_summary` per trace |
| "Which notebooks include these?" | `notebooks_read` with `list_notebooks` or `get_notebook_bootstrap` |
| "Find traces named S21" | `search_read` with `search_traces` |

Always name the **project** you searched and how many rows matched. If the
list is long, summarize and offer to narrow.

`get_dataset` returns parameters, tags, trace inventory, and provenance. For
numeric shape (x-range, point count, min/max/mean) call `get_trace_summary`.
Do not fetch or paste raw sample arrays unless the user asks for them
(`get_trace_data`).

## Changing data (write)

This plugin can write. Changes run as the signed-in user.

1. **Show first.** Run the read that finds the target datasets, list them
   (name + id), and say exactly what will change (for example "add tag
   `needs-review` to 12 datasets").
2. **Ask.** Wait for an explicit yes. A vague request such as "clean these up"
   gets a proposal, not a call.
3. **Apply** with the matching write tool:
   - tag a dataset: `tags_write` `add_tag_to_dataset` (`create_tag` first if it does not exist)
   - set or add a parameter value: `datasets_write` `create_parameter_value`
   - edit title/description: `datasets_write` `update_dataset`
   - add or edit a journal note: `journals_write` (`create_dataset_note`, `create_notebook_note`, `update_dataset_note`, `update_notebook_note`). Notes are recorded as written by the assistant on the user's behalf; notes a person typed can only be changed in the app
   - create or change a notebook: `notebooks_write`
4. **Report** what changed, with ids, and any failures. Do not retry a denied
   write as someone else.

`update_*` and other PUT/PATCH writes overwrite what is there, and clients mark
them destructive. Quote the old and new values before applying them.

## Deleting (destructive)

`*_delete` tools (`datasets_delete`, `tags_delete`, `parameters_delete`,
`notebooks_delete`, `journals_delete`; actions such as `delete_dataset`, `delete_parameter_value`,
`delete_tag`, `remove_tag_from_dataset`, `delete_notebook`) require `confirm_name`: the exact
current title or slug of the item, **typed by the user**.

- Name the item and say that the delete is destructive.
- Ask the user to type the exact name. Never fill `confirm_name` yourself from
  a search result, and never guess it.
- Do not loop a bulk delete. Confirm each item, or stop and let the user do it
  in the CloudSprite app.

## What you must not do

- Invent ids
- Query or change a team/project the user did not bind with `set_scope`
- Write or delete without showing the change and getting a yes first
- Supply `confirm_name` for the user

## Reporting

- Cite dataset **name + id**
- Show matching parameters/tags
- Note RBAC denials instead of retrying
