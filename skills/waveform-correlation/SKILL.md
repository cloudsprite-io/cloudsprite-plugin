---
name: waveform-correlation
description: >
  Detect outlier waveforms in a CloudSprite project with pairwise Pearson
  correlation and describe a clean average of the good traces. Use for
  batch QC on S21, amplitude, or any repeated measurement. Reads through
  MCP; saving results is a write and asks first.
---

# Waveform correlation (QC)

Pairwise Pearson correlation across traces in a CloudSprite project:
score each trace, flag outliers, describe a clean average of the rest.

Finding traces and reading summaries uses read tools. Saving an average
dataset or an outlier notebook is a write: it runs as the signed-in user,
only after you show what you would create and the user says yes.

## Pearson r for waveform QC

Pearson r is linear similarity of two y-arrays: −1 (anti-correlated) to
+1 (same shape).

| r | Meaning |
|-|-|
| ≥ 0.99 | Nearly identical |
| 0.95–0.99 | Similar with natural variation |
| 0.90–0.95 | Noticeable differences |
| < 0.90 | Different shape, likely an outlier |

**Pairwise:** every trace vs every other. A trace's score = mean of its
row in the n×n r matrix, **excluding the diagonal**. Outliers are more
than σ standard deviations **below** the group mean (default σ = 2).

Do **not** average first and then compare to the average: outliers
skew the reference. Score pairwise, then average only the good traces.

## Ask (or derive) before running

### 1. Project and trace type

`search_read` `search_traces` (`project_id`, optionally `q`) in the bound
project. Trace names come back as `S21_dB` and so on. List the names present,
then ask which to correlate. If only one type exists across the set, use it.
`get_dataset` does not list traces.

### 2. Which datasets

A parameter (batch id), the whole project, or a name pattern. Confirm
the filter and the count. Filter on the server: `datasets_read`
`list_datasets` with `param: ["lot:15"]` (`<parameter title>:<value>`) or `q`.

### 3. X-axis alignment

If summaries show different x-ranges or point counts, ask:

- **Interpolate** to a common grid (full span), the default
- **Trim** to overlap only

### 4. Threshold σ

Default **2**. Only ask if they want tighter or looser detection.

Need ≥ 3 traces. Pairwise stats degenerate below that.

## Algorithm (local)

Work on **dB** for S-parameters (`20*log10(|S|)`), not linear magnitude.

```text
1. Align x (interpolate or trim)
2. y_matrix shape (n_traces, n_points)
3. r[i,j] = pearson(y_i, y_j); r[i,i] = 1
4. score_i = mean(r[i, j] for j != i)
5. threshold = mean(scores) − σ * std(scores)
6. outlier if score < threshold
7. clean average = mean of non-outlier rows
```

Always print each trace's score so the user sees the distribution.

If **every** trace flags as an outlier, σ is too tight; say so.

## CloudSprite (this plugin)

1. `set_scope` to the team/project.
2. `datasets_read` `list_datasets` with the batch/parameter/name filter. Add
   `include_parameters` to show each dataset's values.
3. `search_read` `search_traces` for the trace ids, names and dataset ids to
   score. `datasets_read` `list_data_files` lists a dataset's files.
4. `get_trace_summary` for x-range, point count, min, max and mean. That
   is enough to spot a file that differs sharply, **not** enough to compute
   Pearson r (that needs the samples).
5. For the actual r matrix the user runs local code (NumPy/SciPy) on
   files they already have, or the Python SDK with **their** credentials.
   Stored S21 traces are already magnitude in dB, which is what the score
   needs. `get_trace_data` (`trace_id`, `max_points`) returns decimated samples
   only when the user asks, and they go to their AI provider. Prefer local
   files.
6. Save results only after you show what you would create and the user says
   yes. Follow the conventions below.

## Publishing conventions

These match the QC steps in the CloudSprite docs.

- **Flag before you average.** Keep outliers in the project. QC never deletes,
  overwrites or archives datasets.
- **Tag outliers `outlier`.** Show the list first and wait for a yes. If the
  tag does not exist, `tags_write` `create_tag` (`team_id`, `name`); then
  `tags_write` `add_tag_to_dataset` (`dataset_id`, `tag_id`) for each dataset.
- **Publish the average.** Create the dataset with `datasets_write`
  `create_dataset` (`title` such as `s21-lot15-average`, `project_id`,
  `description`). The description is the audit trail: the method (Pearson r,
  σ, alignment), the source dataset names and ids of the good traces, and the
  outlier names and ids left out. Set the parameters `qc_sigma` (for example
  `2`) and the filter you used (for example `lot`) with `datasets_write`
  `create_parameter_value`.
- **Upload `.s2p`.** Convert the average from dB to linear
  (`10 ** (db / 20)`), put it in S21 of a 2-port file and floor the other terms
  at `1e-10 + 0j` (zero gives `-inf` dB and a blank chart). Send it with
  `upload_datafile`. CSV makes plain columns, not S-parameter traces.
- **Notebook: outliers plus the average.** `notebooks_write` `create_notebook`
  (`title`, `project_id`, `description`) with **no** `primary_dataset_id` (it
  adds S11, S12 and S22 as well). Add the S21 trace of each outlier dataset and
  of the average with `notebooks_write` `add_notebook_trace` and
  `source_trace_id` (from `search_traces`). Do not add every passing trace.
  Then `notebooks_write` `snapshot_notebook`.
- **Figure.** If the user wants one, `views_write` `create_figure` (call
  `views_read` `get_figure_support_matrix` first): the outliers and the average
  in dB against GHz, each trace labeled, y-range left on auto, title says what
  it shows ("S21 outliers vs lot 15 average").
- **Empty result.** If every trace is flagged, or the clean set is empty, do
  not publish an average. Say σ is too tight or the filter mixed families.

Write the average as a 2-port file (scikit-rf, run locally):

```python
import numpy as np
import skrf as rf

# freq_hz and avg_db come from the clean traces after alignment
s = np.full((len(freq_hz), 2, 2), 1e-10 + 0j)
s[:, 1, 0] = 10 ** (avg_db / 20)
net = rf.Network(frequency=rf.Frequency.from_f(freq_hz, unit="Hz"), s=s)
net.write_touchstone("s21-lot15-average")  # writes s21-lot15-average.s2p
```

## Minimum checks

- ≥ 3 traces
- Do not mix dB and linear y-units
- Exclude the diagonal from the mean score
- If alignment was skipped, say the r values are not meaningful

## Common mistakes

| Mistake | Fix |
|-|-|
| Correlating linear S21 | Convert to dB first |
| Skipping x alignment | Interpolate or trim before `pearsonr` |
| Including the diagonal in the score | Exclude `j == i` |
| Declaring outliers from summaries only | Summaries can hint; r needs samples |
