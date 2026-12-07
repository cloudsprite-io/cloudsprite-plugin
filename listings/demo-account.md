# Demo account plan

Anthropic (Policy 3.D) and OpenAI both require a standard test account with
sample data that works without MFA, SMS or email codes, or magic links, and does
not expire. **Nothing here is created in production by this repo.** Tom or Ned
runs these steps in a non-customer demo tenant and pastes credentials only into
the review form.

## Account

| Item | Value |
|-|-|
| Org | `CloudSprite Directory Review` (non-customer, flagged internal) |
| Team | `Demo` |
| Project | `RF Demo` |
| Reviewer user | `directory-review@<demo mailbox>`; password sign-in, no MFA, no expiry |
| Role | Member of `Demo` with write access limited to `RF Demo`, so reviewers can exercise write prompts and cannot reach any other tenant |

## Sample data (non-customer, synthetic or public)

The files are committed in [sample-data/](sample-data/README.md) with the parameters to set on upload.

1. Mixed-mode port-pair set for serial `G6`: four 2-port S2P files named
   `G6_Probe_p13_PN.s2p`, `G6_Probe_p14_PN.s2p`, `G6_Probe_p23_PN.s2p`,
   `G6_Probe_p24_PN.s2p`, with parameters `serial=G6` and `port_pair` set.
2. S21 batch: 8 to 12 S2P files with parameter `lot=15` and one deliberately
   bad trace (so outlier detection has something to find), plus 3 files with
   `lot=16`.
3. One throwaway dataset named `scratch-upload` for the delete test case.
4. One empty notebook named `Demo notebook`.

Generate the files with scikit-rf or a short script from a synthetic transmission
line model. Do not use customer measurements.

## Steps

1. Create the org, team and project in the app, or ask support to.
2. Create the reviewer user and add it to the team with the role above.
3. Upload the sample files through the app and set the parameters listed.
4. Sign in as the reviewer in a clean browser profile and run every prompt in
   [example-prompts.md](example-prompts.md) through the plugin. Fix anything that fails.
5. Before each submission, reset the data: delete anything the reviewer created,
   re-upload `scratch-upload`, and remove stray tags.
6. Record the demo video (OpenAI requires a reviewer-accessible recording) against
   this tenant.

## Notes

- Keep the account alive after submission; reviewers retry for weeks.
- The account password rotates only when the form is updated.
- If a separate demo environment is preferred over a prod demo tenant, the plugin
  still points at `https://api.cloudsprite.io/mcp`; reviewers need the production
  endpoint, so the demo tenant must live in production.
