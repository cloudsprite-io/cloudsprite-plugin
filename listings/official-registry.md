# Official MCP Registry

**Published 2026-08-31:** `io.github.cloudsprite-io/cloudsprite` version `0.1.3`
is live on `https://registry.modelcontextprotocol.io`. Description must stay
≤100 characters (registry 422 otherwise).

Packet: [server.json](server.json)

- Name: `io.github.cloudsprite-io/cloudsprite` (GitHub-org namespace; `mcp-publisher login github` as a `cloudsprite-io` org member)
- Remote: Streamable HTTP `https://api.cloudsprite.io/mcp`
- Version: `0.1.5` is next (live is 0.1.4; bump with `plugin.json` on the next tagged plugin release)

Remote-only entries do **not** need an npm package. Do not add `headers` for an API key — clients must use OAuth discovery.

Optional later: DNS namespace `io.cloudsprite/mcp` after proving `cloudsprite.io` (TXT `_mcp-server-name.cloudsprite.io` or whatever `mcp-publisher login dns` prints). GitHub namespace is enough for the first publish.

## Publish from GitHub Actions (preferred)

`.github/workflows/publish-registry.yml` publishes `listings/server.json` with GitHub OIDC (`mcp-publisher login github-oidc`), so no personal token is needed and org ownership is checked by GitHub, not by a PAT. It runs on a `v*` tag push. For an existing tag, run it by hand from `main` (Actions, publish-registry, Run workflow, tag `v0.1.4`). It fails if `listings/server.json` or `plugin.json` does not match the tag. The mcp-publisher version and checksum are pinned in the workflow.

The interactive `mcp-publisher login github` flow cannot read organization roles (403 on `io.github.cloudsprite-io/*`), so do not use it for this namespace.

## Republish (version bump only)

```text
brew install mcp-publisher   # or the release tarball from modelcontextprotocol/registry

cd listings
mcp-publisher validate server.json
# If validate wants cwd server.json:
cp server.json /tmp/cloudsprite-server.json && cd /tmp
mcp-publisher login github
mcp-publisher validate
mcp-publisher publish
```

Confirm:

```text
curl "https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.cloudsprite-io/cloudsprite"
```

PulseMCP ingests this registry; prefer this publish over the paused PulseMCP form.
