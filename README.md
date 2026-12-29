# Privacy Protection Index (PPI) — Reproducibility Release

Supporting code, data, and statistical instruments for the paper:

> **Beyond Compensatory Averaging: A Pre-Fusion Statutory-Gated Privacy Protection Index**
> R. Mohapatra, S. V. Mewundi, and P. B. Honnavalli
> PESU Centre for Information Security, Forensics and Cyber Resilience (C-ISFCR),
> Department of Computer Science and Engineering, PES University, Bengaluru, India.
> *Submitted to IEEE Access, 2026.*

This repository holds the **reproducibility materials** referenced in the paper's
"Open Release" section. It contains no production credentials or deployment
secrets; the production portal application is maintained in a separate repository,
and internal/authenticated host scans require signed written authorization.

## Contents

| Path | What it is |
|---|---|
| `paper/` | The manuscript and supplement (LaTeX source + compiled PDF). |
| `survey-data/` | The anonymous practitioner survey (N=54): pooled + per-collector CSVs, the recovery-and-analysis script, and documentation of how every Table 4 statistic is reproduced from the raw SurveyMonkey exports. |
| `study_kit/` | Blank, ready-to-run instruments for the empirical validation the paper specifies: the two-round domain-weight Delphi (instruments + scorer), expert-validation and PNI-benchmark templates and scorers, and the ethics/consent guidelines. **These contain zero fabricated results** — they are the machinery to collect real data. |
| `figures/` | The three production web-survey figures used in the paper, plus the scripts that generate them. |

## Reproduce the survey statistics

```bash
cd survey-data
python analyze_survey.py        # needs pdfplumber, numpy, scipy
```

Point `SRC` in the script at the folder holding the seven raw SurveyMonkey
collector exports. It writes the tidy CSVs and recomputes the chi-square /
binomial tests reported in the paper. See `survey-data/README.md` for the full
provenance, the bar-chart geometry recovery method, and the exact Table 4
cross-check.

## Run the (as-yet-unfielded) validation instruments

The paper is explicit that external criterion validity has **not** yet been
established. `study_kit/` provides the instruments to establish it honestly:

```bash
cd study_kit
python compute_delphi_stats.py delphi_round1_round2_template.csv
```

With the blank template this prints a notice; populate it with a real
expert panel (see `delphi_instrument_round1.md` / `delphi_instrument_round2.md`)
and it reports tie-corrected Kendall's *W*, per-round medians/IQRs, consensus
flags, and normalized domain weights. See `study_kit/README.md`.

## Integrity note

An earlier draft referenced an unverified N=18 Delphi panel; because no raw
round-by-round sheets existed, those statistics were **withdrawn** and the
framework's domain weights are reported as author-assigned statutory priors
pending the real Delphi above. The survey results, by contrast, are fully
reproduced from their archived raw exports.

## License

Code and data in this repository are released for academic reproducibility.
Please cite the paper above if you use them.
