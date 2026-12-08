# Changelog

## 0.1.6 (2026-12-08)

- Skills match the tools that api.cloudsprite.io serves. `get_dataset` returns only the dataset summary (title, description, tags, source, archive state, link), not parameters, traces, file names or provenance. The `datasets`, `platform-howtos`, `mixed-mode-analysis` and `waveform-correlation` skills now use `datasets_read` `list_datasets` (with `include_parameters`) and `list_data_files`, `search_read` `search_traces` and `get_dataset_usage` for those.
- `datasets`: `list_notebooks` has no dataset filter (use `get_dataset_usage`); `confirm_name` for `remove_tag_from_dataset` is the dataset title; `parameters_read` lists keys only. New "Publishing results" section: audit-trail descriptions, `.s2p` uploads with a `1e-10` floor, S21-only notebooks, figure conventions.
- `platform-howtos`: `set_scope` cannot change team or organization within a conversation (start a new one); added views, reports, workflows and `get_run_result`; the dataset tool tables point to the `datasets` skill; removed the "docs index not live yet" note.
- `mixed-mode-analysis`: the port mapping uses parameters, file names and trace search; stored traces are dB magnitude, so the conversion runs on the original Touchstone files; compact scikit-rf snippet; the save steps name `add_notebook_trace` and `snapshot_notebook`.
- `waveform-correlation`: follows the QC page in the CloudSprite docs (`outlier` tag, `qc_sigma` parameter, plot the outliers and the average); trace names come from `search_traces`.
- `feedback`: removed the "not live yet" fallback; the trigger covers product problems, not bad measurements.
- Descriptions and README: every delete asks for the item's name, including moves to Trash.
- Root `plugin.json` and `.grok-plugin/plugin.json` carry the icon and privacy policy URL.
- Synthetic sample data for the directory review tenant (#9).
- `.mcp.json` uses the fixed URL `https://api.cloudsprite.io/mcp`. Claude.ai and Claude Desktop chat load only a remote MCP server with a fixed URL; the `CLOUDSPRITE_MCP_URL` override is gone.
- README, skills, listings and manifest descriptions rewritten and linted with Vale (style from the CloudSprite docs); install steps follow docs.cloudsprite.io. The feedback command is `/cloudsprite:feedback`.
- Vale job on pull requests (`.github/workflows/vale.yml`).

## 0.1.5

- Skills match the final 54-tool MCP surface: removed `use_sdk_write` (writes go through the `*_write` tools); `datasets_write` `create_dataset` needs a description.
- `datasets` skill filters by parameter on the server (`param: ["lot:15"]`) and by tag (`tag_id`).
- Plugin metadata: icon and privacy policy URL; descriptions say plainly that the plugin reads and writes and that deletes need the user to type the exact name.
- Listings: connector (MCP) submission section, tool list, example prompts, demo account plan. Registry publishes from GitHub Actions on a `v*` tag.

## 0.1.4

- Skills use the `<resource>_read` / `_write` / `_delete` MCP tools and say which actions write; no "read-only" claims.
- Icon and `privacyPolicyUrl` added to the plugin metadata.
