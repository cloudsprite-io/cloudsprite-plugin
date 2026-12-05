# Directory listing packet

Fill-in answers for the Claude plugin directory form and the Grok SHA-pin PR. Production `https://api.cloudsprite.io/mcp` has served MCP with OAuth since 2026-08-31. Self-serve GitHub install (`/plugin marketplace add cloudsprite-io/cloudsprite-plugin`) works without a listing.

Registry / PulseMCP / mcp.so / Grok JSON packets: [listings/](listings/). The Grok pin must be re-pinned to the `main` commit that contains the released version before a new PR (see [listings/README.md](listings/README.md)).

Submitter: a CloudSprite org owner on a paid Claude plan. Portal:

- Claude: https://claude.ai/directory/manage (Submit new, Plugin bundle). The old Console form at `platform.claude.com/plugins/submit` is no longer supported.
- Grok: PR to https://github.com/xai-org/plugin-marketplace (fork, one catalog entry), or https://grok.com/marketplace/submit-a-plugin

Run `claude plugin validate --strict .` and `scripts/audit.sh` before submitting. Plugin slug `cloudsprite` is **immutable** once listed.

## Claude form

| Field | Answer |
|-|-|
| Plugin name / slug | `cloudsprite` |
| Display name | CloudSprite |
| GitHub repository | https://github.com/cloudsprite-io/cloudsprite-plugin |
| Version | `0.1.4` (tag `v0.1.4`) |
| License | MIT |
| Homepage | https://cloudsprite.io |
| Documentation | https://docs.cloudsprite.io |
| Privacy policy | https://cloudsprite.io/privacy |
| Terms | https://cloudsprite.io/terms |
| Support | support@cloudsprite.io |
| Privacy contact | privacy@cloudsprite.io |
| Author | CloudSprite (Brushfield Ventures LLC d/b/a CloudSprite) |
| Short description | Talk to CloudSprite as the signed-in user: search and read datasets and docs, change data your role allows (deletes ask first), set scope, and file feedback. |
| Category | Test and measurement / RF / signal integrity |

### Long description (paste)

CloudSprite is a measurement-data platform for RF and signal-integrity work. This plugin connects Claude to the customer's CloudSprite account over remote MCP (Streamable HTTP). After OAuth, the model can search datasets, traces (summaries by default, raw data when asked), notebooks, and scripts in the bound org/team/project; search product docs and the Python SDK catalog; run mixed-mode and waveform-QC skills; and file confidential product feedback.

The connector reads and writes. It can read datasets, traces, notebooks and scripts, and it can create or change data the signed-in user has permission to change (dataset parameters, tags, notebooks, uploaded files) and file product feedback. Destructive actions ask the user to confirm first, and CloudSprite enforces the user's role on every call. Results are sent to the user's AI provider as part of the conversation. There are no API keys or tracker tokens in the repository. OAuth tokens stay in the client.

Install from GitHub (works before directory listing):

```text
/plugin marketplace add cloudsprite-io/cloudsprite-plugin
/plugin install cloudsprite@cloudsprite
```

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

Staff-only: `CLOUDSPRITE_MCP_URL` retargets Claude Code at another origin (for example `https://dev-api.cloudsprite.io/mcp`). Customers never set this.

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

## Grok SHA-pin (same repo)

Fork https://github.com/xai-org/plugin-marketplace, branch from `main`, add **one** remote entry to `.grok-plugin/marketplace.json`, regenerate `.grok-plugin/plugin-index.json`, run:

```text
python3 scripts/generate-plugin-index.py
python3 scripts/validate-catalog.py
python3 scripts/generate-plugin-index.py --check
```

`scripts/publish.sh` prints the JSON with the real 40-char SHA after a tag. Template:

```json
{
  "name": "cloudsprite",
  "description": "Talk to CloudSprite as the signed-in user: search and read datasets and docs, change data your role allows (deletes ask first), set scope, and file feedback.",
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
