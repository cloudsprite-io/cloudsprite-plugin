# MCP tool list (CloudSprite connector)

54 tools: 28 read, 15 write, 11 destructive. Source of truth: `https://api.cloudsprite.io/mcp/tools.json` (public, no auth); this table was taken from the dev surface on 2026-12-06 and matches the final audit (api!1022, api!1023). Prod gets the same surface in the next API release.

Kind: **read** changes no stored data (`readOnlyHint`; `set_scope` only binds the session to a team and project). **write** creates or changes data as the signed-in user and applies at once. **destructive** deletes, trashes, archives or revokes, and needs `confirm_name`, the item's exact title or slug typed by the user. Writes and destructive tools both carry `destructiveHint`, because the directory accepts only `readOnlyHint` or `destructiveHint`.

## Session and scope

|Tool|Title|Kind|
|-|-|-|
|`whoami`|Who am I|read|
|`get_scope`|Get the current scope|read|
|`list_orgs`|List organizations|read|
|`list_teams`|List teams|read|
|`list_projects`|List projects|read|
|`set_scope`|Set the working team and project|read|

## Search and discovery

|Tool|Title|Kind|
|-|-|-|
|`search_read`|Search the workspace|read|
|`search_knowledge`|Search CloudSprite knowledge|read|
|`search_sdk`|Search SDK methods|read|
|`inspect_sdk`|Inspect an SDK method|read|
|`use_sdk_read`|Run a read-only SDK method|read|

## Data

|Tool|Title|Kind|
|-|-|-|
|`datasets_read`|Read datasets|read|
|`datasets_write`|Create and change datasets|write|
|`datasets_delete`|Delete datasets|destructive|
|`get_dataset`|Get a dataset|read|
|`upload_datafile`|Upload a data file to a dataset|write|
|`get_trace_summary`|Summarize a trace|read|
|`get_trace_data`|Get trace data|read|
|`tags_read`|Read tags|read|
|`tags_write`|Create and change tags|write|
|`tags_delete`|Delete tags|destructive|
|`parameters_read`|Read parameters|read|
|`parameters_write`|Change parameters|write|
|`parameters_delete`|Delete parameters|destructive|

## Analysis and reporting

|Tool|Title|Kind|
|-|-|-|
|`notebooks_read`|Read notebooks|read|
|`notebooks_write`|Create and change notebooks|write|
|`notebooks_delete`|Delete notebooks|destructive|
|`views_read`|Read views|read|
|`views_write`|Create and change views|write|
|`views_delete`|Delete views|destructive|
|`reports_read`|Read reports|read|
|`reports_write`|Create and change reports|write|
|`reports_delete`|Delete reports|destructive|
|`templates_read`|Read templates|read|
|`templates_write`|Create and change templates|write|
|`templates_delete`|Delete templates|destructive|
|`cloudscripts_read`|Read CloudScripts|read|
|`cloudscripts_write`|Change CloudScripts|write|
|`cloudscripts_delete`|Delete CloudScripts|destructive|
|`get_run_result`|Get a script run result|read|
|`workflows_read`|Read workflows|read|
|`journals_read`|Read journals|read|
|`journals_write`|Add and edit journal entries|write|
|`journals_delete`|Delete journal entries|destructive|

## Team, sharing and instruments

|Tool|Title|Kind|
|-|-|-|
|`projects_write`|Change projects|write|
|`teams_read`|Read teams|read|
|`teams_write`|Change teams|write|
|`share_links_read`|Read share links|read|
|`share_links_write`|Create and change share links|write|
|`share_links_delete`|Delete share links|destructive|
|`instruments_read`|Read instruments|read|
|`instruments_write`|Change instruments|write|
|`instruments_delete`|Delete instruments|destructive|

## Feedback

|Tool|Title|Kind|
|-|-|-|
|`submit_feedback`|Send feedback to CloudSprite|write|
