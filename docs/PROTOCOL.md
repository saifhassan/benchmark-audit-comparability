# Protocol

All analyses are exploratory: the hypotheses and the design taxonomy were written after a pilot
on part of the data. The dataset was frozen on 13 November 2026.

## Question

Across published audits of AI benchmarks: (1) how much of the variation in reported defect rates
is explained by audit design, (2) how far do independent audits of the same benchmark agree, and
(3) what do audits fail to report?

## Inclusion

A source is included if all of these hold:

1. It examines the items, tasks, labels or graders of an existing, publicly named AI or ML
   evaluation benchmark.
2. It reports, for at least one benchmark, how many items were examined and how many were judged
   defective, or a percentage from which a count can be derived with the denominator stated.
3. The judgement of "defective" was made or confirmed by humans, or by an automated procedure
   whose precision against humans is reported in the same source.
4. It is publicly readable: paper, preprint, official blog post or official documentation.
5. Published between 2015-01-01 and the search date.

## Exclusion

- Audits of training data only, with no evaluation set.
- Contamination or memorisation studies with no item-level defect judgement.
- Benchmark papers reporting only their own pre-release quality control.
- Robustness or perturbation studies where no item is judged defective.
- Error analyses reported in passing inside papers whose subject is a model or a method.
- Secondary reports when the primary source is available.
- Sources where neither a count nor a denominator can be recovered.

## Search

Sources: arXiv, ACL Anthology, OpenReview, CVF open access, official pages of organisations that
publish audits, and backward citation searching from the closest prior work. Forward citation
searching was not done systematically.

Core terms: "annotation errors" benchmark; "label errors" test set; benchmark audit;
"re-annotation" benchmark; "benchmark is broken"; "flawed tasks" benchmark; "verified subset"
benchmark; "grader errors" benchmark; "evaluator errors" human adjudication benchmark;
"corrected version" benchmark errors; "ground truth errors" benchmark.

Domain query groups (eighteen): code generation; software engineering agents; text-to-SQL;
question answering; mathematics; science; medical; multimodal and vision-language; image
classification; named entity recognition and relation extraction; natural language inference;
summarisation; retrieval; speech; tool use and agents; safety; cybersecurity; tabular.

## Extraction

One row per benchmark per audit: items examined, items judged defective, how examined items were
selected, who judged, the unit and definition of a defect, and where in the source each number
appears. A second, independent pass compared every count with the source.

## Design coding

Codes A–F as defined in the README. Each row was coded twice, the second time without sight of
the first coding; disagreements were adjudicated, and both codings are kept in the dataset
(`design_first`, `design_second`, adjudicated `design`).

## Analysis

- **Row-level effect.** Logit of k/n with variance 1/k + 1/(n−k). A 0.5 continuity correction is
  applied only to rows with k = 0 or k = n.
- **Pooled rate per design.** DerSimonian–Laird random-effects pooled logit, back-transformed,
  with 95% CI and I². Designs are never pooled with one another; D and E are reported for
  completeness only.
- **Heterogeneity explained by design.** Weighted least squares of row logits on design
  indicators (designs A, B, C, F) with a method-of-moments residual τ². Share explained =
  1 − τ²(design model) / τ²(intercept-only model), truncated at 0.
- **Uncertainty.** Rows from one source are not independent: percentile intervals from a
  source-cluster bootstrap (2,000 resamples, fixed seed) and leave-one-source-out ranges.
- **Same benchmark, more than one audit.** Ratio of the higher to the lower reported rate;
  concordance = both rates on the same side of 20%. A pair is eligible for the summary if the
  sources are independent and the benchmark version and unit match. A minimum of six eligible
  pairs was set for any summary statistic. Two rows from the same source are never treated as
  independent audits; they are reported as within-audit contrasts.
- **Automated against human audits.** Comparison of published headline rates, not of auditor
  accuracy.
- **Reporting gaps.** Share of rows and sources lacking a directly reported count, a stated
  selection rule or a described judge.

## Sensitivity runs

Without derived counts; alternative codings of individual sources and rows (including each of
the two original codings applied to every row); without stratum-only and convenience samples;
leave-one-source-out.

## What the analyses can and cannot support

| Analysis | Can support | Cannot support |
|---|---|---|
| Pooled rates, meta-regression, sensitivity | Reported rates depend on design in the published record | That design causes the difference |
| Pairs and within-audit contrasts | Agreement or disagreement for the listed benchmarks | Agreement in general |
| Automated against human | Direction of the difference in headline rates | Accuracy of any automated auditor |
| Reporting gaps | What audits report | Why |

## Confirmatory extension (not run)

Freeze the taxonomy and analysis code; collect audits not in the dataset, including those
published after 13 November 2026; test whether their rates fall in the order B, A, C.
