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

- `datasets_read` `list_datasets` with `include_parameters` for the four
  port-pair datasets (often a shared serial, fixture, or a `mixed_mode`,
  `port_pair` or `polarity` parameter). The rows carry the parameter values.
- `datasets_read` `list_data_files` (`dataset_id`) on each for the stored file
  names
- `search_read` `search_traces` (`project_id`, `q`) for trace names and ids

`get_dataset` returns only the title, description, tags and similar summary
fields. It has no parameters, file names or traces, so do not rely on it for
the mapping.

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
2. `list_datasets` (with `include_parameters`), `list_data_files` and
   `search_traces` identify the four sources and confirm the mapping (file
   names, parameters).
3. `get_trace_summary` for x-range and point count: check that the four
   files share a grid before combining.
4. CloudSprite stores each S-parameter as a magnitude trace in dB (`S21_dB`).
   The conversion needs complex values (magnitude and phase), so run it on the
   original Touchstone files the user already has, with scikit-rf (below).
   `get_trace_summary` does not return samples. `get_trace_data` returns
   decimated samples only when the user asks, and they go to their AI provider.
   Never use a token from this plugin to fetch more.
5. To save results back to CloudSprite, say what you would create, then wait
   for a yes (see "Save the result").

### Compute (local, scikit-rf)

```python
import numpy as np
import skrf as rf

# Keys follow the confirmed [output][input] labels
nets = {k: rf.Network(f"meas_{k}.s2p") for k in ("PP", "PN", "NP", "NN")}
f = nets["PP"].f
assert all(np.array_equal(f, n.f) for n in nets.values()), "grids differ"
s21 = {k: n.s[:, 1, 0] for k, n in nets.items()}  # complex linear

sdd21 = 0.5 * (s21["PP"] - s21["PN"] - s21["NP"] + s21["NN"])
scc21 = 0.5 * (s21["PP"] + s21["PN"] + s21["NP"] + s21["NN"])
db = lambda z: 20 * np.log10(np.abs(z))
cmrr_db = db(sdd21) - db(scc21)

# One .s2p per result: the result in S21, the other terms floored
s = np.full((len(f), 2, 2), 1e-10 + 0j)
s[:, 1, 0] = sdd21
rf.Network(frequency=rf.Frequency.from_f(f, unit="Hz"), s=s).write_touchstone("SDD21")
```

`write_touchstone("SDD21")` writes `SDD21.s2p`.

### Save the result

Only after the user says yes, and never by deleting or overwriting an existing
dataset:

1. **Dataset.** `datasets_write` `create_dataset` (`title`, `project_id`,
   `description`). The description is the audit trail: what was computed
   (formula and the Simonovich reference), the **source dataset names and ids**,
   and the **port map** (which file is PP, PN, NP, NN, and the label order).
   Add `datasets_write` `create_parameter_value` for serial number or lot.
2. **File.** `upload_datafile` with the `.s2p` text. Send an `.s2p` with the
   result in S21 and `1e-10` in the other terms, because zero gives `-inf` dB
   and a blank chart. CSV makes plain columns, not S-parameter traces.
3. **Notebook, S21 only.** `notebooks_write` `create_notebook` (`title`,
   `project_id`, `description` with the same audit text), **without**
   `primary_dataset_id` (it adds S11, S12 and S22 too). Then
   `notebooks_write` `add_notebook_trace` with `source_trace_id` (found with
   `search_traces`) for each result S21 trace, and for the S21 trace of each of
   the four source datasets, so raw and derived curves sit side by side.
4. **Freeze it.** `notebooks_write` `snapshot_notebook` once the notebook holds
   the final traces. It freezes their data into the notebook.

### Figures

When the user wants a plot, use `views_write` `create_figure` and call
`views_read` `get_figure_support_matrix` first. Plot SDD21 and SCC21 in dB
against frequency in GHz. Label each trace (`SDD21`, `SCC21`). Leave the y-range
on auto. Title it for what it shows ("SDD21 and SCC21, serial 1042"). Keep it to
about five traces.

## Touchstone reminders

- scikit-rf: `network.s[f, 1, 0]` is S21 (0-based)
- 50 Ω single-ended ↔ 100 Ω differential is the usual VNA/Touchstone
  convention
- Publish results as `.s2p` (result in S21, `1e-10` elsewhere), not CSV

## Common mistakes

| Mistake | Fix |
|-|-|
| Computing before port roles are confirmed | Always confirm: a wrong mapping looks plausible |
| Arithmetic on dB | Formulas are **complex linear** |
| Dropping the 0.5 | Every mixed-mode formula has it |
| Assuming `[out][in]` vs `[in][out]` | `PN` can mean opposite paths |
| Presenting 2-port SDD11 as exact | Call it an approximation; recommend S4P |
| Zeros in the unused S-parameters of an upload | Use `1e-10`; zero gives `-inf` dB and a blank chart |
| `primary_dataset_id` on the results notebook | Omit it and add only the S21 traces |
| Running the formulas on stored dB traces | They have no phase: use the original Touchstone files |
