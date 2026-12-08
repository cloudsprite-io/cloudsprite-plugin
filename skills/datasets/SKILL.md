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
| Read | `datasets_read`, `tags_read`, `parameters_read`, `notebooks_read`, `journals_read`, `search_read`, `get_dataset`, `get_dataset_usage`, `get_trace_summary` |
| Write (create or change) | `datasets_write`, `tags_write`, `parameters_write`, `notebooks_write`, `journals_write` |
| Delete (destructive) | `datasets_delete`, `tags_delete`, `parameters_delete`, `notebooks_delete`, `journals_delete` |

Resource tools take `action` plus `args`. `inspect_sdk` (pass the catalog name,
for example `Client.datasets`) lists an action's arguments, and a call with
wrong arguments also returns the expected ones. Many actions need the ids of
the team or project in scope. If a filter is not supported, list and filter the
results yourself, and say so.

## Setup

1. Confirm MCP is connected. If not, tell the user to finish sign-in.
2. `get_scope` (or `whoami`). If team/project is unset, use `list_teams` /
   `list_projects` and `set_scope` with their choice.
3. Then search.

## Finding datasets (read)

| User says | Do |
|-|-|
| "Which datasets in this project have lot=15?" | `datasets_read` `list_datasets` with `param: ["lot:15"]` (`<parameter title>:<value>`, values are strings; a key id also works). The server filters, so no need to fetch every dataset. |
| "Show datasets tagged needs-review" | `tags_read` `list_tags` for the tag id, then `datasets_read` `list_datasets` with `tag_id: ["<tag id>"]` |
| "What is on dataset ABC?" | `datasets_read` `list_datasets` to get the id, then `get_dataset` for its title, description, tags, source, archive state and link |
| "Show the parameters of these datasets" | `datasets_read` `list_datasets` with `include_parameters` (or `include: ["parameters"]`): each row carries its parameter values |
| "What files does it have?" | `datasets_read` `list_data_files` with `dataset_id` |
| "What traces does it have?" | `search_read` `search_traces` with `project_id` and `q` (the dataset title or a trace name). Each hit has the trace id and name (`S21_dB`), file name and dataset id. Then `get_trace_summary` per trace |
| "Which notebooks or reports use it?" | `get_dataset_usage` with `dataset_id`: notebooks, reports and related datasets. `notebooks_read` `list_notebooks` has no dataset filter |
| "Find traces named S21" | `search_read` `search_traces` with `q: "S21"` |

Always name the **project** you searched and how many rows matched. If the
list is long, summarize and offer to narrow.

`get_dataset` returns the dataset itself: id, title, description, project,
source type, visibility, archive state, tags, timestamps and preferred figure.
It does **not** return parameters, trace names, file names or provenance. Use
the rows above for those. `parameters_read` lists parameter keys (names and
templates), not the values on a dataset. For numeric shape (x-range, point
count, min/max/mean) call `get_trace_summary`. Do not fetch or paste raw sample
arrays unless the user asks for them (`get_trace_data`).

## Changing data (write)

This plugin can write. Changes run as the signed-in user.

1. **Show first.** Run the read that finds the target datasets, list them
   (name + id), and say exactly what changes (for example "add tag
   `needs-review` to 12 datasets").
2. **Ask.** Wait for an explicit yes. A vague request such as "clean these up"
   gets a proposal, not a call.
3. **Apply** with the matching write tool:
   - tag a dataset: `tags_write` `add_tag_to_dataset` (`dataset_id`, `tag_id`; `create_tag` first with `team_id` and `name` if the tag does not exist)
   - set a parameter value: `datasets_write` `create_parameter_value` (`dataset_id`, `value`, and `parameter_key_title` or `parameter_key_id`)
   - edit title/description: `datasets_write` `update_dataset` (`dataset_id` plus the fields to change)
   - add a file: `upload_datafile` (`dataset_id`, `filename`, `content` as UTF-8 text); see "Publishing results" for the file rules
   - add or edit a journal note: `journals_write` (`create_dataset_note` / `create_notebook_note` take `dataset_id` or `notebook_id` and `content`; `update_*` also take `note_id`). Notes are recorded as written by the assistant on the user's behalf; notes a person typed can only be changed in the app
   - create or change a notebook: `notebooks_write`
4. **Report** what changed, with ids, and any failures. Do not retry a denied
   write as someone else.

`update_*` and other PUT/PATCH writes overwrite what is there, and clients mark
them destructive. Quote the old and new values before applying them.

## Publishing results

Use this when you create a dataset from computed data, such as an average or a
mixed-mode conversion. The user shows or approves each step first (see
"Changing data").

- **Describe it so someone can audit it.** The dataset `description` states what
  was computed (the formula and its source), the source dataset names **and ids**,
  and the port map or filter used. Add parameters such as serial number or lot
  through `datasets_write` `create_parameter_value`.
- **Upload Touchstone as `.s2p`.** For S-parameter results send a 2-port `.s2p`
  with the result in S21. Each file becomes traces named `S11_dB`, `S21_dB`,
  `S12_dB` and `S22_dB`, plus a `Frequency_Hz` axis. A CSV gives plain columns,
  not S-parameter traces.
- **Floor the unused terms.** Fill S11, S12 and S22 with a magnitude of `1e-10`
  (`1e-10 + 0j`), not zero. Zero gives `-inf` dB, and the chart does not render.
- **Keep files small.** `upload_datafile` takes a plain file name for `filename` (no
  path) and about 2 MB of text.
- **S21-only notebooks.** Create the notebook with `notebooks_write`
  `create_notebook` (`title`, `project_id`, `description`) and **leave out**
  `primary_dataset_id`: it adds every trace of that dataset, including S11, S12
  and S22. Add only what you want with `notebooks_write` `add_notebook_trace`
  and `source_trace_id` (from `search_traces`). Passing `dataset_id` instead adds
  all of the dataset's traces.
- **Show sources next to results.** Add the S21 traces of each source dataset to
  the notebook too, so a viewer sees raw and derived curves together.
- **Figures.** Only when the user asks, `views_write` `create_figure`. Call
  `views_read` `get_figure_support_matrix` first. Frequency in GHz, dB for
  magnitude, no clamped y-range, a label per trace, at most about five traces
  per overlay, and a title that says what the plot shows.

## Deleting (destructive)

Every `*_delete` tool (`datasets_delete`, `tags_delete`, `parameters_delete`,
`notebooks_delete`, `journals_delete`, and the others) requires `confirm_name`:
the exact current title or slug of the item, **typed by the user**. This
includes moves to Trash, such as `delete_dataset`. Unlinking a device under
test from a dataset is the one removal that asks for no name.

- Name the item and say that the delete is destructive (deleting a dataset
  moves it to the trash).
- `confirm_name` is the title of the thing the action targets or hangs off:
  - `delete_dataset`: the dataset title
  - `delete_tag`: the tag name
  - `remove_tag_from_dataset`: the **dataset** title, not the tag
  - `delete_parameter_value`: the title of the dataset it belongs to
  - a journal note: the title of the dataset or notebook the note belongs to.
    You can only edit or delete notes the assistant wrote; notes a person typed
    can only be changed in the app.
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
