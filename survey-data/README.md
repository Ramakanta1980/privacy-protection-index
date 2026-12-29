# Practitioner survey data pack (N = 54)

This folder grounds the paper's §III practitioner survey (Table 4) in the **raw
SurveyMonkey exports**. It contains zero fabricated data: every number is
recovered directly from the seven `Data_All_261221*.pdf` collector exports.

## Provenance

Seven SurveyMonkey collectors, one anonymous 10-item questionnaire (Q1–Q10),
exported 2026-12-21:

| Collector | n (Q1) |
|---|---|
| General (unlabeled) | 16 |
| Group 6 | 13 |
| Group 4 | 13 |
| Group 3 | 4 |
| Group 5 | 4 |
| Group 1 | 2 |
| Group 2 | 2 |
| **Total** | **54** |

Per-question totals vary slightly (51–54) because of item non-response, exactly
as the paper reports (Q3 n=53, Q5 n=53, etc.).

## How the counts were recovered

The exports render each question as a horizontal bar chart. The **answer counts
are not in the PDF text layer** (only the per-question response total and the
axis ticks are). `analyze_survey.py` therefore recovers each count from the chart
geometry:

- **Which answer** a bar belongs to is given by its fill colour (SurveyMonkey
  assigns colour by answer position: green = 1, blue = 2, yellow = 3, teal = 4).
- **The percentage** is the bar's width, calibrated by a least-squares fit to the
  printed axis-tick positions (`0%…40%` etc.).
- **The count** is `round(pct/100 × n)`, with largest-remainder rounding so
  single-select counts sum exactly to `n`.

**Validation:** Q1 is the only question whose numeric table *is* in the text
layer. The geometric method reproduces it exactly (BFSI 2, Healthcare 1,
Consumer 1, Other 12 / 16 for the General collector), which is why the recovered
Q2–Q10 counts can be trusted.

## Reproduce

```
python analyze_survey.py   # needs pdfplumber, numpy, scipy
```

Point `SRC` in the script at the folder holding the seven PDFs. Outputs
`survey_raw_counts.csv` (per-collector) and `survey_pooled.csv` (aggregated),
and prints the chi-square / binomial tests.

## Pooled results (all 54 respondents) and paper cross-check

Every statistic in Table 4 of the paper is reproduced **exactly** from this data:

| Q | Finding | Recovered | Paper | Match |
|---|---|---|---|---|
| Q2 | GDPR used | 21/53 = 39.6% | 39.6% | ✓ |
| Q2 | ISO/IEC 27701:2025 used | 13/53 = 24.5% | 24.5% | ✓ |
| Q2 | GDPR + ISO combined | 34/53 = 64.2% | 64.2% | ✓ |
| Q3 | 60:40 modal | 17/53 = 32.1% | 32.1% | ✓ |
| Q3 | 60:40 or 70:30 | 30/53 = 56.6% | 56.6% | ✓ |
| Q3 | χ² vs uniform | 2.47 (p=0.48) | 2.47 / 0.48 | ✓ |
| Q4 | PbD consistently across SDLC | 34/52 = 65.4% | 65.4% | ✓ |
| Q5 | Endorse L1–L5 (proposed + minor-adj) | 36/53 = 67.9% | 67.9% | ✓ |
| Q5 | χ² vs uniform / binomial | 14.09 (p=0.0028) / p=0.013 | same | ✓ |
| Q6 | "Hard to evaluate org+tech controls" | 22/52 = 42.3% | 42.3% (p=0.037) | ✓ |
| Q8 | Team led by DPO | 31/53 = 58.5% | 58.5% | ✓ |
| Q10 | Defined quantitative KPIs | 29/54 = 53.7% | 53.7% | ✓ |

**New (not yet in Table 4, available if you want to add them):**

| Q | Finding | Recovered |
|---|---|---|
| Q1 | "Other (education/legal/IT)" sector | 34/54 = 63% (BFSI 26%) |
| Q7 | Quantitatively-managed governance "Yes, fully/partially" | 37/51 = 73% (χ²=12.9, p=0.005) |
| Q9 | Has AI-governance team (dedicated or assigned) | 44/53 = 83% (χ²=25.4, p<0.001) |

## Important: this is a single-round survey, not a Delphi

These seven files are the **N=54 practitioner opinion survey**. They are **one
round**, and none of the 10 questions asks panelists to rank or weight the eight
privacy domains (D01–D08). They therefore **cannot** be used to compute a
two-round Delphi, Kendall's *W*, or empirically calibrated domain weights — and
must not be relabeled as such. The real two-round Delphi is set up separately in
`../study_kit/` (blank instrument + scorer), to be fielded to a domain-ranking
panel.
