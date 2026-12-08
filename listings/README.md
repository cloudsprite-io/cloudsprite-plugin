# Listing packets

Prepared for api#303 / api#322. Prod MCP OAuth is live (2026-08-31).
Official registry **live**: `io.github.cloudsprite-io/cloudsprite` 0.1.3,
status active (published 2026-08-31; `description` <=100 chars). Re-publish
`server.json` on each version bump.

Grok marketplace PR #453 was **closed unreviewed** by Tom on 2026-09-30 (queue,
not a rejection). The catalog has no CloudSprite entry. A fresh PR needs a
re-pinned SHA; see [grok-pr.md](grok-pr.md).

New Claude portal: <https://claude.ai/directory/manage> (Submit new, Plugin
bundle). The Console form is no longer supported.

`https://api.cloudsprite.io/.well-known/oauth-authorization-server` returns 200
JSON and `/mcp` returns 401 until the client finishes PKCE. The Claude directory
forms need the demo account ([demo-account.md](demo-account.md)) and the example
prompts ([example-prompts.md](example-prompts.md)) before submit. Icon and
`privacyPolicyUrl` are in `.claude-plugin/`.

The connector reads and writes with the signed-in user's permissions; do not
describe it as read-only in any listing.

Self-serve GitHub install can stay:

```text
/plugin marketplace add cloudsprite-io/cloudsprite-plugin
```

Plugin slug `cloudsprite` is **immutable** once a directory lists it.

| Packet | File | Submit where |
|-|-|-|
| Official MCP registry | [server.json](server.json) | **Live** 0.1.3; `mcp-publisher publish` on each version bump |
| PulseMCP | [pulsemcp.md](pulsemcp.md) | Official registry first; PulseMCP form is paused and ingests the registry |
| mcp.so | [mcp-so.md](mcp-so.md) | <https://mcp.so/submit> |
| Claude directory | [../DIRECTORY.md](../DIRECTORY.md) | <https://claude.ai/directory/manage> |
| Demo account plan | [demo-account.md](demo-account.md) | Reviewer test account (Claude, OpenAI) |
| Tool list | [tool-list.md](tool-list.md) | 54-tool table for the connector form (final surface) |
| Example prompts and test cases | [example-prompts.md](example-prompts.md) | Claude form (>=3 prompts), OpenAI review (5 + 3 cases) |
| Grok marketplace | [grok-marketplace-entry.json](grok-marketplace-entry.json) | New PR (PR #453 closed) plus <https://grok.com/marketplace/submit-a-plugin> |

After this branch merges to `main`, re-pin the Grok `source.sha` to
`git rev-parse origin/main` (40 hex chars). The JSON in this folder is pinned
to an older `main` tip and is stale until re-pinned.

No secrets belong in this tree. IndexNow / DNS verification tokens live in
Cloudflare / Google / Bing, not here.
