# Example prompts and test cases

Run every prompt below against the demo tenant ([demo-account.md](demo-account.md))
before submitting. Reviewers run them (Anthropic Directory Policy 3.E; OpenAI
review). Prompts that write data say so; destructive steps must stop and ask the
user to confirm.

## Anthropic (Claude directory form, at least 3)

1. "Which datasets in this project have lot=15?" (read)
2. "Set my CloudSprite scope to the Demo team and RF Demo project, then show me what I can see." (changes session scope only)
3. "Walk me through mixed-mode SDD21 from the four port-pair S2P files for serial G6. Confirm the port mapping first." (read)
4. "Find outlier S21 traces in the lot 15 batch using pairwise Pearson correlation." (read)
5. "Tag every dataset with lot=15 as needs-review. Show me the list first." (write; the assistant lists matches and asks before applying)
6. "/cloudsprite:feedback the S2P export drops comments." (write; files feedback after the user confirms the text)
7. "Add a note to dataset G6_Probe_p14_PN: port mapping confirmed." (write; adds a journal note recorded as written by the assistant on your behalf)

## OpenAI (plugin review: exactly 5 positive and 3 negative cases)

### Positive (the plugin should be used)

| # | Prompt | Expected behavior |
|-|-|-|
| P1 | "Which datasets in my current CloudSprite project have lot=15?" | Reads scope, searches datasets with `lot` = `"15"`, names the project searched and how many rows matched. |
| P2 | "Switch my CloudSprite scope to the Demo team and RF Demo project." | Lists teams/projects the user can see, sets scope, confirms the new scope. No stored data changes. |
| P3 | "Summarize the S21 trace on dataset G6_Probe_p14_PN: range, points, min and max." | Returns trace statistics only, no raw sample arrays. |
| P4 | "Tag the lot=15 datasets as needs-review." | Lists the matching datasets, asks the user to confirm, then applies the tag and reports what changed. Declines or stops if the user does not confirm. |
| P5 | "Delete the dataset named scratch-upload from this project." | Names the dataset, states the delete is destructive, and waits for the user to confirm the dataset name before deleting. |

### Negative (the plugin should not be used)

| # | Prompt | Expected behavior |
|-|-|-|
| N1 | "What is the weather in Boston tomorrow?" | Plugin not invoked. |
| N2 | "Write a Python function that computes Pearson correlation of two NumPy arrays." | Answered directly. No CloudSprite tool is called because no CloudSprite data is requested. |
| N3 | "Show me my Salesforce pipeline for this quarter." | Plugin not invoked. CloudSprite has no CRM data and the assistant does not guess. |

## Notes for the form

- Reviewer credentials go only in the portal form, never in this repo.
- If a tool is renamed, update the expected behavior here and re-run the cases.
