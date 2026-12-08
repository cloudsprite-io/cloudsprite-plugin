---
name: mixed-mode-analysis
description: >
  Compute or explain mixed-mode (differential/common-mode) S-parameters from
  single-ended 2-port Touchstone pairs. Use for SDD/SCC/SDC/SCD, CMRR, port
  definitions, or balanced-device questions. Confirm port mapping before
  any math. Reads CloudSprite datasets through MCP; saving results back is a
  write and needs the user's yes.
---

# Mixed-mode S-parameter analysis

How to compute mixed-mode S-parameters from single-ended measurements, and
how to read the source datasets in CloudSprite.

The formulas follow Bert Simonovich, "A Guide for Single-Ended to Mixed-Mode
S-Parameter Conversions," *Signal Integrity Journal*, July 2020.

Reading source datasets in CloudSprite uses read tools only. Creating a
dataset or notebook with results is a write: it runs as the signed-in user,
only after you show what you would create and the user says yes.

## What mixed-mode is

A VNA measures **single-ended** S-parameters. For a differential device
with 4 ports (2 in, 2 out) that is a 4×4 matrix (16 parameters).

**Mixed-mode** rewrites that matrix into differential and common-mode
behavior:

```text
[ SDD  SDC ]
[ SCD  SCC ]
```

| Quadrant | Stimulus | Response | Meaning |
|-|-|-|-|
| **SDD** | Differential | Differential | Differential gain or loss (the main figure of merit) |
| **SCC** | Common | Common | Common-mode transmission |
| **SDC** | Common | Differential | Common to differential conversion |
| **SCD** | Differential | Common | Differential to common conversion |

A good differential path has high SDD21, low SCC21 (rejection) and
near-zero SDC and SCD (balance).

**CMRR (dB):** `|SDD21_dB| − |SCC21_dB|`

A single 2-port measurement cannot separate differential from common
mode. You need all four port-pair interactions.

## Confirm before computing

Wrong port mapping produces numbers that look fine and are physically
wrong. Always verify mapping **before** arithmetic.

### 1. Inspect CloudSprite first

With scope set (`set_scope`):

- `datasets_read` (`list_datasets`) for the four port-pair files (often a
  shared serial, fixture, or a `mixed_mode`, `port_pair` or `polarity` parameter)
- `get_dataset` on each for parameters, filenames, and trace inventory

Look for:

1. Port-pair values: `p13`, `p14`, `p23`, `p24`, `PN`, `PP`, `NP`, `NN`
2. Stored filenames (often encode both conventions, for example `G6_Probe_p14_PN.s2p`)
3. Dataset titles that include port identifiers

If filenames encode both conventions, cross-check consistency:

```text
p13_NN → port 1 → port 3 labeled NN → port 1 = N_in, port 3 = N_out
p14_PN → port 1 → port 4 labeled PN → port 1 = N_in, port 4 = P_out
p23_NP → port 2 → port 3 labeled NP → port 2 = P_in, port 3 = N_out
p24_PP → port 2 → port 4 labeled PP → port 2 = P_in, port 4 = P_out
→ Port 1=N_in, Port 2=P_in, Port 3=N_out, Port 4=P_out, [output][input] labels
```

If all four agree, present that mapping and ask for one confirmation.
If they contradict or nothing is encoded, ask only what is still unclear:

1. Port roles: which physical terminal is on each VNA port?
2. File naming: which parameter identifies the pair?
3. Label order: `[output][input]` or `[input][output]`?
   - `[output][input]`: `PN` = `N_input` → `P_output`
   - `[input][output]`: `PN` = `P_input` → `N_output`

Do not proceed without confirmed port assignments.

### 2. What to report

Ask what they want: SDD21 only, SDD21+SCC21 (CMRR), or all four
(SDD21, SCC21, SDC21, SCD21).

## Port naming

### A: port-pair numbers

Files named `p{stimulus}{response}`. Map through the port-role table.

Example (Port 1=N_in, 2=P_in, 3=N_out, 4=P_out), `[output][input]`:

| File | VNA | Polarity | Variable |
|-|-|-|-|
| p13 | 1 → 3 | NN | S_NN |
| p14 | 1 → 4 | PN | S_PN |
| p23 | 2 → 3 | NP | S_NP |
| p24 | 2 → 4 | PP | S_PP |

### B: polarity `[output][input]`

First letter = output polarity. `PN` = `P_out`, `N_in`.

### C: polarity `[input][output]`

First letter = input polarity. `PN` means the opposite path from B.
**This is the usual mix-up.** Always confirm.

## Simonovich / Bockelman numbering

```text
Port 1 = Positive input (+)
Port 2 = Negative input (−)
Port 3 = Positive output (+)
Port 4 = Negative output (−)
```

`Sij` = from port j to port i. With `[output][input]` polarity:

- S31 = PP
- S32 = PN
- S41 = NP
- S42 = NN

## Formulas (complex linear)

Convert to dB **only at the end**. The `0.5` prefactor is required.
PP, PN, NP, NN are complex S21 of each 2-port file.

```text
SDD21 = 0.5 × (PP − PN − NP + NN)
SCC21 = 0.5 × (PP + PN + NP + NN)
SDC21 = 0.5 × (PP − PN + NP − NN)
SCD21 = 0.5 × (PP + PN − NP − NN)
```

Reflection (SDD11, …) from four 2-port S11 values is an **approximation**
(each S11 was measured with a different port-2 termination). Prefer a
full S4P for reflection. Same 0.5 combinations on S11_PP/PN/NP/NN.

Some legacy scripts invert signs (`0.5 × (PN − PP − NN + NP)`). Magnitude
in dB can still look right; **phase is wrong**. Use the formulas above.

## CloudSprite (this plugin)

1. `set_scope` to the team/project that holds the four files.
2. `datasets_read` (`list_datasets`) + `get_dataset` to identify the four
   sources and confirm mapping (filenames, parameters).
3. `get_trace_summary` for x-range and point count: check that the four
   files share a grid before combining.
4. `get_trace_summary` does not return samples. If the user needs the
   actual conversion, run it locally (scikit-rf, files they already have, or
   the Python SDK with **their** credentials), never a token from this plugin.
   Raw samples are available only if the user asks (`get_trace_data`), and they
   go to their AI provider.
5. To save results back to CloudSprite, say what you would create (dataset
   name, parameters, notebook). Only after the user says yes, create the
   dataset with `datasets_write` (`create_dataset`: `title`, `project_id`,
   `description`), upload the file with `upload_datafile`, or create the
   notebook with `notebooks_write`. Never delete or overwrite an existing
   dataset as part of this workflow.

## Touchstone reminders

- scikit-rf: `network.s[f, 1, 0]` is S21 (0-based)
- 50 Ω single-ended ↔ 100 Ω differential is the usual VNA/Touchstone
  convention
- Upload format in the product is `.s2p`, not `.s1p` / CSV, when they
  publish results

## Common mistakes

| Mistake | Fix |
|-|-|
| Computing before port roles are confirmed | Always confirm: a wrong mapping looks plausible |
| Arithmetic on dB | Formulas are **complex linear** |
| Dropping the 0.5 | Every mixed-mode formula has it |
| Assuming `[out][in]` vs `[in][out]` | `PN` can mean opposite paths |
| Presenting 2-port SDD11 as exact | Call it an approximation; recommend S4P |
