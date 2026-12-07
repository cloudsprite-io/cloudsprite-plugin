# Changelog

## 0.1.5

- Skills match the final 54-tool MCP surface: removed `use_sdk_write` (writes go through the `*_write` tools); `datasets_write` `create_dataset` needs a description.
- `datasets` skill filters by parameter on the server (`param: ["lot:15"]`) and by tag (`tag_id`).
- Plugin metadata: icon and privacy policy URL; descriptions say plainly that the plugin reads and writes and that deletes need the user to type the exact name.
- Listings: connector (MCP) submission section, tool list, example prompts, demo account plan. Registry publishes from GitHub Actions on a `v*` tag.

## 0.1.4

- Skills use the `<resource>_read` / `_write` / `_delete` MCP tools and say which actions write; no "read-only" claims.
- Icon and `privacyPolicyUrl` added to the plugin metadata.
