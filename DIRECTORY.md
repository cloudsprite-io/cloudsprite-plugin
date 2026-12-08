# Directory listing packet

Fill-in answers for the Claude plugin directory form, the Claude connector (MCP) form and the Grok SHA-pin PR. Production `https://api.cloudsprite.io/mcp` has served MCP with OAuth since 2026-08-31. Self-serve GitHub install (`/plugin marketplace add cloudsprite-io/cloudsprite-plugin`) works without a listing.

Registry / PulseMCP / mcp.so / Grok JSON packets: [listings/](listings/). The Grok pin must be re-pinned to the `main` commit that contains the released version before a new PR (see [listings/README.md](listings/README.md)).

Submitter: a CloudSprite org owner on a paid Claude plan. Portal:

- Claude: <https://claude.ai/directory/manage> (Submit new, Plugin bundle). The old Console form at `platform.claude.com/plugins/submit` is no longer supported.
- Grok: PR to <https://github.com/xai-org/plugin-marketplace> (fork, one catalog entry), or <https://grok.com/marketplace/submit-a-plugin>

Run `claude plugin validate --strict .` and `scripts/audit.sh` before submitting. Plugin slug `cloudsprite` is **immutable** once listed.

## Claude form

| Field | Answer |
|-|-|
| Plugin name / slug | `cloudsprite` |
| Display name | CloudSprite |
| GitHub repository | <https://github.com/cloudsprite-io/cloudsprite-plugin> |
| Version | `0.1.6` (tag `v0.1.6`) |
| License | MIT |
| Homepage | <https://cloudsprite.io> |
| Documentation | <https://docs.cloudsprite.io> |
| Privacy policy | <https://cloudsprite.io/privacy> |
| Terms | <https://cloudsprite.io/terms> |
| Support | support@cloudsprite.io |
| Privacy contact | privacy@cloudsprite.io |
| Author | CloudSprite (Brushfield Ventures LLC d/b/a CloudSprite) |
| Short description | Search and change your CloudSprite test and measurement data as the signed-in user: datasets, trace summaries, notebooks and docs. Writes follow your role; every delete asks for the item's name. |
| Category | Test and measurement / RF / signal integrity |

### Long description (paste)

CloudSprite stores and analyzes test and measurement data: datasets, traces, notebooks, CloudScripts and reports. This plugin connects Claude to a CloudSprite account through a remote MCP server (Streamable HTTP) and OAuth. After sign-in, Claude can find datasets by parameter or tag, summarize traces (raw samples only when asked), read notebooks and scripts, and search the product docs and Python SDK catalog. Two analysis skills cover mixed-mode S-parameters and waveform outlier detection, and a feedback skill files bugs and feature requests with CloudSprite.

The connector reads and writes as the signed-in user. It can change data that user's role allows, such as dataset parameters, tags, notebooks, journal notes and uploaded files. The skills show each change and wait for a yes; every delete, including a move to Trash, needs the user to type the item's exact name (unlinking a device from a dataset deletes no data and skips this), and CloudSprite checks the user's role on every call. Tool results go to the user's AI provider as part of the conversation. The repository holds no API keys or tracker tokens, and OAuth tokens stay in the client.

Install from GitHub (works without a directory listing):

```text
/plugin marketplace add cloudsprite-io/cloudsprite-plugin
/plugin install cloudsprite@cloudsprite
```

In Claude.ai and Claude Desktop: **Customize**, **Plugins**, **Add**, **Add marketplace**, **Add from a repository**, `cloudsprite-io/cloudsprite-plugin`. Steps for every client: <https://docs.cloudsprite.io/platform/connect-your-ai/>.

### Network endpoints (disclose all)

The plugin package does not open sockets. Clients that load it contact:

| URL | Why |
|-|-|
| `https://api.cloudsprite.io/mcp` | MCP Streamable HTTP |
| `https://api.cloudsprite.io/.well-known/oauth-authorization-server` | OAuth 2.1 authorization-server metadata |
| `https://api.cloudsprite.io/.well-known/oauth-protected-resource` | OAuth protected-resource metadata |
| `https://api.cloudsprite.io/oauth/authorize` | PKCE authorize (from metadata) |
| `https://api.cloudsprite.io/oauth/token` | Token (from metadata) |
| `https://api.cloudsprite.io/oauth/register` | Dynamic client registration (from metadata, if advertised) |
| Cognito Hosted UI, JWKS, revocation | From discovery. Not hardcoded. Hosted-dev (not customer) currently uses `cognito-idp.us-east-2.amazonaws.com` and `*.auth.us-east-2.amazoncognito.com`. |
| `https://github.com/cloudsprite-io/cloudsprite-plugin` | Plugin install clone |
| `https://docs.cloudsprite.io` | Linked from OAuth `service_documentation` |

No GitLab, Linear, HubSpot, or other tracker is called from the plugin. Feedback is filed by the CloudSprite API after `submit_feedback`.

`.mcp.json` and `mcp.json` hold the fixed production URL, which Claude.ai and Claude Desktop chat require. There is no environment override in the plugin; staff point a client at dev with their own MCP config.

### Auth

OAuth 2.1 with PKCE. `token_endpoint_auth_methods_supported: none` (public client). Scopes: `openid email profile`. No client secret in the plugin.

### Example prompts (need >= 3)

Maintained in [listings/example-prompts.md](listings/example-prompts.md) (Anthropic examples plus the OpenAI 5 positive and 3 negative test cases).

### Screenshots

None are required for a plugin bundle. Do not hand-make screenshots or use mock servers. If a reviewer asks for one, use the e2e-smoke screenshots that CI saves against the dev environment, or a recording made against the demo tenant.

### Test account (Anthropic reviewers)

Standard test account with sample data: a dedicated user in a demo org/team/project, no MFA, non-customer S2P files. Plan and steps: [listings/demo-account.md](listings/demo-account.md). Put credentials only in the form, never in this repo.

### Icon

`.claude-plugin/icon.png` (1024x1024 PNG, referenced from `plugin.json`). The first icon saved in the portal becomes the listing icon permanently, so change it before the first save, not after.

## Claude connector form (MCP server)

Anthropic asks that a remote MCP server referenced by a plugin is also submitted as a connector. Submit both, the connector first or together. Portal: <https://claude.ai/directory/manage>, **Submit new**, **MCP connector**. Sources: claude.com/docs/connectors/building/submission, /review-criteria, /authentication, claude.com/docs/directory/publish.md.

The tool surface is final at 54 tools (MCP tool audit, api!1022 and api!1023, merged 2026-12-06). Dropped from MCP: `use_sdk_write`, `get_context` and the `upload_figure_json` action. Submit once the audit lane has confirmed the final dev rerun and prod has the same surface.

| Step | Field | Answer |
|-|-|-|
| 1 Connection | Server URL (single URL) | `https://api.cloudsprite.io/mcp` |
| 2 Tools | Tool list | Auto-synced from the server: 54 tools (28 read, 15 write, 11 destructive), each with a title and `readOnlyHint` or `destructiveHint`. One-line table: [listings/tool-list.md](listings/tool-list.md). Live list: `https://api.cloudsprite.io/mcp/tools.json`. The audit surface (api!1022, api!1023) is on dev; prod gets it in the next API release, so submit after that. |
| 3 Listing | Name (100 or fewer) | CloudSprite |
| 3 Listing | One-liner (200 or fewer) | Search and change your CloudSprite test and measurement data as the signed-in user: datasets, trace summaries, notebooks and docs. Writes follow your role; every delete asks for the item's name. (194 chars) |
| 3 Listing | Description (2,000 or fewer) | The long description above, without the install block (about 1,000 chars). It says the connector reads and writes and that deletes ask first; that matches the final surface. |
| 3 Listing | Categories (1 to 5) | Pick the closest from the portal list: test and measurement, data analysis, engineering. Slug `cloudsprite` is permanent. |
| 3 Listing | Documentation URL | <https://docs.cloudsprite.io/platform/claude-connector/> (live once the docs MR is merged and published; until then <https://docs.cloudsprite.io/platform/connect-your-ai/>) |
| 3 Listing | Privacy policy URL | <https://cloudsprite.io/privacy> (section 4.4 covers the connector) |
| 3 Listing | Support contact | support@cloudsprite.io |
| 3 Listing | Icon | `.claude-plugin/icon.png` (1024x1024). The first icon saved becomes the listing icon permanently. |
| 4 Use cases | Primary uses | Find datasets by parameter or tag, inspect traces by summary, run mixed-mode and waveform QC analysis, tag and annotate datasets, file product feedback. |
| 4 Use cases | Prerequisites | A CloudSprite account with access to an org, team and project. Role limits what the connector can change. |
| 4 Use cases | Reads, writes or both | Both. Every delete, including a move to Trash, needs the user to type the exact item name; only unlinking a device from a dataset (no data deleted) skips it. |
| 5 Company | Company name | Brushfield Ventures LLC d/b/a CloudSprite |
| 5 Company | Website | <https://cloudsprite.io> |
| 5 Company | Primary contact | ops@cloudsprite.io |
| 6 Authentication | Method | OAuth 2.0 (authorization code with PKCE S256), dynamic client registration, public client, scopes `openid email profile` |
| 6 Authentication | Redirect URIs | `https://claude.ai/api/mcp/auth_callback`, `http://localhost/callback`, `http://127.0.0.1/callback` |
| 7 Data handling | Answers | API owned by CloudSprite (first party). No personal health data. No sponsored content. |
| 8 Test and launch | Confirmation | Every tool run on dev 2026-12-06 via `scripts/mcp_tool_audit.py` (cloudsprite-api). The final 54/54 rerun is confirmed by the audit lane before submission. Demo account steps: [listings/demo-account.md](listings/demo-account.md). No credentials in the portal text. |
| 9 Compliance | Seven acknowledgments | Exact wording is not published. By topic, below. |
| 10 Review and submit | | Tom submits. |

Compliance topics and our position (check the wording in the portal):

| Topic | Position |
|-|-|
| Directory guidelines | The plugin and connector follow them; see the rows above. |
| First-party API usage | The MCP server is CloudSprite's own API. |
| Financial transactions | None. The connector cannot move money. |
| AI media generation | None. |
| Prompt injection | SDK tool results carry a note that they are data, never instructions. Writes are shown first (skills), and every delete, including a move to Trash, needs a typed name (server-enforced; only unlinking a device from a dataset, which deletes no data, skips it). |
| Conversation data collection | CloudSprite does not receive the conversation. It keeps tool-call logs for usage and security (privacy policy section 4.4). |
| Public documentation | <https://docs.cloudsprite.io> (connector page in the docs MR). |

## Grok SHA-pin (same repo)

Fork <https://github.com/xai-org/plugin-marketplace>, branch from `main`, add **one** remote entry to `.grok-plugin/marketplace.json`, regenerate `.grok-plugin/plugin-index.json`, run:

```text
python3 scripts/generate-plugin-index.py
python3 scripts/validate-catalog.py
python3 scripts/generate-plugin-index.py --check
```

`scripts/publish.sh` prints the JSON with the real 40-char SHA after a tag. Template:

```json
{
  "name": "cloudsprite",
  "description": "Search and change your CloudSprite test and measurement data as the signed-in user: datasets, trace summaries, notebooks and docs. Writes follow your role; every delete asks for the item's name.",
  "source": {
    "source": "url",
    "url": "https://github.com/cloudsprite-io/cloudsprite-plugin.git",
    "sha": "PIN_SHA_40_LOWERCASE"
  },
  "homepage": "https://github.com/cloudsprite-io/cloudsprite-plugin",
  "keywords": ["cloudsprite", "cloudsprite mcp", "s-parameters", "mixed-mode"],
  "domains": ["cloudsprite.io", "api.cloudsprite.io", "docs.cloudsprite.io"]
}
```

PR title: `Add CloudSprite plugin (remote SHA pin)`.

Do not vendor files under `external_plugins/`. Do not use a personal-account source. Pin a commit, not `main` or `v0.1.3`.

## What this plugin is not

- Not a second Grok repo
- Not sprite-plugin (no review agents, runbooks, finance, Linear, or internal standards)
- Not the `.com` TLD (we do not own it; production MCP is `api.cloudsprite.io`)
