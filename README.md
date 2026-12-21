# Benchmark Audits Are Not Comparable

Data and code for the paper

> **Benchmark Audits Are Not Comparable: How Audit Design Shapes the Reported Defect Rate**
> Saif Hassan, Muhammad Arslan, Akif Quddus Khan, Muhammad Fahad

Audits of AI benchmarks report very different "defect rates", often for the same benchmark.
This repository treats published audits as data: 76 benchmark-level audit results from 30
sources, each coded by how the audit chose the items it inspected, together with the code that
produces every number, table and figure in the paper.

## Main result

| Audit design | Rows | Sources | Pooled defect rate (95% CI) |
|---|---|---|---|
| B: only flagged items inspected, whole-set denominator (lower bound) | 32 | 11 | 8.4% (5.9–11.9) |
| A: every examined item judged | 13 | 11 | 20.8% (10.6–36.9) |
| C: only model-failed items inspected, rate among failures | 8 | 5 | 79.8% (65.7–89.1) |
| F: automated auditor | 7 | 3 | 19.7% (11.1–32.4), range 4.2–83% |

The ordering B < A < C holds in every sensitivity run and every leave-one-source-out run.
Intervals that respect clustering by source are wide, and design explains an estimated 35% of
between-audit heterogeneity (bootstrap interval 0–63%). The analysis is exploratory.

![Reported defect rate by audit design](results/figures/fig3_rates_by_design.png)

## Repository layout

```
data/
  audits.csv        dataset v4: one row per benchmark per audit (76 rows)
  sources.csv       the 30 sources, with links
  references.bib    bibliography entries for the sources (keys match citation_key)
docs/
  PROTOCOL.md       inclusion rules, search terms, design codebook, analysis plan
analysis/
  analyze.py                pooling, meta-regression, sensitivity, agreement, reporting gaps
  make_outputs.py           LaTeX tables and Figures 3-4
  make_method_figures.py    schematic Figures 1-2
results/            outputs of the three scripts (CSV, tables/, figures/)
```

## Reproduce

Python 3.10 or later.

```bash
pip install -r requirements.txt
python analysis/analyze.py                         # writes results/*.csv, prints a summary
python analysis/make_outputs.py                    # writes results/tables and Figures 3-4
python analysis/make_method_figures.py results/figures   # Figures 1-2
```

The run takes under a minute on a laptop. The bootstrap uses a fixed seed (20261113, 2,000
source-cluster resamples); `results/stdout.txt` holds the expected console output.

| Paper | Output file |
|---|---|
| Table 1, Figure 3 | `results/pooled_by_design.csv`, `results/tables/tab_pooled.tex` |
| Table 2, Figure 4 | `results/pairs.csv`, `results/tables/tab_pairs.tex` |
| Table 3 | `results/sensitivity.csv`, `results/leave_one_source_out.csv` (the run "without rows marked low confidence in the second coding" is produced when the dataset carries a `second_coding_confidence` column) |
| Table 4 | `results/within_audit_contrasts.csv` |
| Table 5 | `results/auto_vs_human.csv`, `results/auto_vs_auto.csv` |
| Table 6 | `data/audits.csv`, `results/tables/tab_dataset.tex` |
| Section 3, second coding | `results/coding_agreement.csv`, `results/results-summary.csv` |
| Section 4.3 | `results/reporting_gaps.csv` |

## The dataset

`data/audits.csv` columns:

| Column | Meaning |
|---|---|
| `row_id` | Row identifier used in the paper (R01–R78; 76 rows, some numbers unused) |
| `source_id`, `citation_key` | Source of the audit; see `data/sources.csv` and `data/references.bib` |
| `benchmark` | Benchmark, version or subset as audited |
| `benchmark_key` | Shared key for benchmarks with more than one audit result; empty otherwise |
| `n_examined`, `k_defective`, `rate` | Items examined, items judged defective, and k/n |
| `design` | Adjudicated audit design code (A–F, below); used in all main analyses |
| `design_first`, `design_second` | The two independent design codings before adjudication |
| `judge_type` | `human`, `hybrid` or `automated` |
| `selection`, `selection_stated` | How examined items were chosen, and whether the source states it |
| `judge`, `judge_described` | Who judged, and whether the source describes it |
| `defect_definition` | What the source counted as defective |
| `domain`, `year` | Domain of the benchmark; year of the audit |
| `count_derived` | `yes` if the defect count was derived from a reported percentage |
| `where_in_source` | Section, table or page holding the numbers |
| `note` | Caveats for the row |

Design codes:

| Code | Design | What the rate estimates |
|---|---|---|
| A | Every examined item is judged; items are the whole set or a sample not chosen by model outcome | Defect rate of the set or stratum sampled |
| B | Only flagged or suspect items are inspected; the denominator is the whole set | A lower bound on the defect rate |
| C | Only items that models failed are inspected; rate among those items | Share of failures attributable to the benchmark |
| D | Selection of examined items not stated | Unknown |
| E | Rate among flagged items | Precision of the flagging rule |
| F | Judgement made by an automated system without a person confirming each item | The system's flag rate at its threshold |

The two codings agree on 50 of 76 rows (Cohen's κ = 0.57). Rows where `design` differs from
`design_second` are the ones marked with an asterisk in Table 6 of the paper.

## Limitations

The dataset is a structured sample of published audits, not an exhaustive one; designs are not
assigned at random; and "defective" is defined differently across sources. See Section 6 of the
paper before reusing the pooled rates.

## Citation

If you use the dataset or code, please cite the paper (see `CITATION.cff`).

## License

Code: MIT (`LICENSE`). Dataset in `data/`: CC BY 4.0 (`LICENSE-DATA`). The audits themselves
remain the work of their authors; cite the original sources when using individual rows.
