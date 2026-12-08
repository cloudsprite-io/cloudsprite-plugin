# CloudSprite plugin

The public plugin for [CloudSprite](https://cloudsprite.io), the test and measurement data platform. It connects your AI assistant to your CloudSprite account through a remote MCP server and adds five skills that tell the assistant how to use it. One repository and one plugin slug (`cloudsprite`) serve Claude Code, Claude.ai, Claude Desktop, Grok Build and [Agent Plugins](https://agent-plugins.org/specification) clients such as Cursor, GitHub Copilot, VS Code and Codex.

You sign in with your CloudSprite account (OAuth). This repository holds no API keys or other secrets, and your client keeps the tokens.

## Install

Every client has its steps on [Connect your AI to CloudSprite](https://docs.cloudsprite.io/platform/connect-your-ai/).

**Claude Code**

```text
/plugin marketplace add cloudsprite-io/cloudsprite-plugin
/plugin install cloudsprite@cloudsprite
```

Enable the `cloudsprite` plugin if it is off. The first tool call opens a browser; sign in with your CloudSprite account.

**Claude.ai and Claude Desktop**

1. Open **Customize** in the left sidebar, then the **Plugins** tab.
2. Click **Add**, then **Add marketplace**, then **Add from a repository**, and enter `cloudsprite-io/cloudsprite-plugin`.
3. In **Discover**, select CloudSprite and click **Add**.
4. Under **Connectors**, connect CloudSprite and sign in with your CloudSprite account.

**Cursor, GitHub Copilot, VS Code, Codex, Grok or any MCP client:** see the [docs page](https://docs.cloudsprite.io/platform/connect-your-ai/). A client without plugin support can add the MCP server directly:

| Setting | Value |
|-|-|
| Server URL | `https://api.cloudsprite.io/mcp` |
| Transport | Streamable HTTP |
| OAuth discovery | `https://api.cloudsprite.io/.well-known/oauth-authorization-server` |

ChatGPT is not supported yet: its OAuth redirect is not registered, so sign-in fails.

After you connect, ask the assistant to call `set_scope` with your organization, team and project. Search and tools stay inside that scope.

## What the assistant can do

The assistant acts as you, with your CloudSprite role:

- **Read:** your organizations, teams and projects; datasets, trace summaries, notebooks and scripts; product docs and the Python SDK catalog.
- **Write:** change data your role allows, such as dataset parameters, tags, notebooks, journal notes and uploaded files, and file product feedback.
- **Delete:** every delete, including a move to Trash, needs you to type the exact name of the item. Unlinking a device from a dataset deletes no data and does not ask.

The skills tell the assistant to show you each change and wait for a yes before it writes. CloudSprite checks your role on every call, so the assistant cannot do anything you could not do in the web app. Tool results go to your AI provider as part of the conversation; see the [privacy policy](https://cloudsprite.io/privacy).

## Skills

| Skill | Use it to |
|-|-|
| `platform-howtos` | Sign in, set scope, and learn which tool does what |
| `datasets` | Find datasets by parameter or tag and change them after you confirm |
| `mixed-mode-analysis` | Compute differential and common-mode S-parameters from 2-port files |
| `waveform-correlation` | Flag outlier traces with pairwise Pearson correlation |
| `feedback` | File a bug or feature request with CloudSprite (`/cloudsprite:feedback`) |

In Claude Code, run a skill as `/cloudsprite:<skill>`. In chat the assistant picks a skill when your request matches it.

## Network endpoints

The plugin opens no connections itself. A client that loads it contacts:

| URL | Purpose |
|-|-|
| `https://api.cloudsprite.io/mcp` | MCP tools (Streamable HTTP) |
| `https://api.cloudsprite.io/.well-known/oauth-authorization-server` | OAuth 2.1 server metadata |
| `https://api.cloudsprite.io/.well-known/oauth-protected-resource` | OAuth protected-resource metadata |
| Authorization, token, revocation and JWKS URLs | Taken from the OAuth metadata, not hard-coded |
| `https://github.com/cloudsprite-io/cloudsprite-plugin` | Plugin install (clone) |

The plugin does not call GitLab, Linear, HubSpot or any issue tracker. The CloudSprite API files feedback after the `submit_feedback` tool call.

## Development

- `scripts/audit.sh` checks the file allowlist, manifests, MCP URL and secrets. Maintainers release with `scripts/publish.sh` after the audit passes. Tags are `v` plus the `version` in `plugin.json`.
- `.mcp.json` and `mcp.json` hold a fixed production URL. Claude.ai and Claude Desktop ignore an MCP server whose URL is not fixed, so do not add variables.
- Prose lint: the Vale job in `.github/workflows/vale.yml` lints the README, `DIRECTORY.md`, skills and listings. Run it locally with Docker:

  ```text
  docker run --rm -v "$PWD:/w" -w /w jdkato/vale:v3.30.0 README.md DIRECTORY.md skills listings
  ```

Directory submission notes: [DIRECTORY.md](DIRECTORY.md).

## Support

- Docs: [docs.cloudsprite.io](https://docs.cloudsprite.io)
- Email: [support@cloudsprite.io](mailto:support@cloudsprite.io)
- Privacy: [privacy@cloudsprite.io](mailto:privacy@cloudsprite.io)

## License

[MIT](LICENSE). Copyright © 2026 Brushfield Ventures LLC d/b/a CloudSprite.

Use of the CloudSprite service is covered by the [Terms of Service](https://cloudsprite.io/terms) and [Privacy Policy](https://cloudsprite.io/privacy).
