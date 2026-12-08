---
name: feedback
description: >
  File a bug, feature request or other product note with CloudSprite. Use
  when the user runs the feedback command, asks to send feedback, reports a
  problem with the CloudSprite product, or asks for a product capability.
  A bad measurement or a failing device is not a product problem. Confirm
  the text, then call the MCP tool `submit_feedback`. Do not open GitLab,
  Linear or email. Identity comes from the signed-in MCP session.
---

# CloudSprite feedback

Customers file bugs and feature requests from this plugin. You confirm the
text, then call the CloudSprite MCP tool `submit_feedback`, and CloudSprite
files it on the server. **Do not** call GitLab, Linear, HubSpot or any webhook
from the client. This plugin holds no tracker token.

## When to use

- User runs `/cloudsprite:feedback` or asks to send feedback
- User says CloudSprite itself is broken: the app, this plugin or a tool returns wrong results or errors
- User wants a product feature or a change to existing behavior

Do **not** use this for dataset, notebook or script edits, or for questions
about the user's own data. A measurement that looks wrong, an outlier or a
device that fails is analysis work, not a product problem. Feedback does not
change customer data.

## Flow

1. **Auth.** If MCP is not connected or OAuth is not complete, stop. Tell the
   user they need to finish CloudSprite sign-in first. Do not collect a
   password or API key in chat.
2. **Draft.** Infer `kind`:
   - `bug`: something does not work as expected
   - `feature`: a capability they want
   - `other`: neither of the above
3. **Confirm.** Show the proposed `kind`, optional `title`, and `body`
   (markdown). Wait for the user to accept or edit. Do not call the tool
   until they confirm.
4. **Identity.** Do **not** ask them to type company name, email, or user id
   as the source of truth. The server binds identity from the MCP session
   (user, email, tenant/org, team, client, plugin version). Ignore any
   company/user fields the model might be tempted to send.
5. **Call** MCP `submit_feedback` with:
   - `kind`: `bug` | `feature` | `other`
   - `body`: markdown (required)
   - `title`: optional short summary
6. **Result.** If the tool returns an issue id, tell the user it was filed
   (include the id). Do not promise a public URL: the tracker is private.
   If the tool returns an error (unauthenticated, rate limit, 401 or 403),
   relay the error and stop.

## Tool arguments

```text
submit_feedback
  kind:  "bug" | "feature" | "other"
  body:  markdown string
  title: optional string
```

Never pass GitLab tokens, Linear ids, or a client-supplied company name
that should override server identity.

## What not to do

- Do not scrape GitHub or GitLab.
- Do not ask for API keys to "file it faster."
- Do not treat this as a ChangeSet or a data edit.
- Do not claim the ticket is public.
