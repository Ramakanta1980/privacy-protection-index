# PPI External Validation & Archival Study Kit (`study_kit/`)

Everything here contains **zero fabricated data**. Populate the blank CSV columns with real human/organizational records, then run the matching script to produce publication-ready statistics.

## Files
1. **Delphi (domain-weight calibration, #6):** a real two-round design — fill it with a live panel; do **not** reuse the single-round N=54 opinion survey for this.
   - `delphi_instrument_round1.md` — Round 1 panelist form: distribute 100 points across the 8 domains (D01–D08). Needs **N ≥ 18** experts.
   - `delphi_instrument_round2.md` — Round 2 form: re-allocate after seeing the anonymous group median/IQR; justify out-of-IQR answers. Defines the consensus threshold and stopping rule.
   - `delphi_round1_round2_template.csv` — 18-panelist blank data-entry sheet (`r1_D01..r1_D08`, `r2_D01..r2_D08`, `dropped_out_r2`, `author_affiliation_tie`).
   - `python compute_delphi_stats.py delphi_round1_round2_template.csv` → tie-corrected Kendall's $W_{\text{tie}}$ per round, Round 1/2 median, IQR, $\Delta$(R1→R2), dropout rate, per-domain consensus flag, and **normalized mean weights (sum = 1.00)** side-by-side with the current Table 3 priors, plus a LaTeX weight column. (Cronbach's $\alpha$ is reported as n/a for 100-point allocations — it is sum-constrained; $W$ is the correct consensus statistic.)
2. **Multi-Org Cohort & Blinded Experts (#14, #15):**
   - `expert_validation_template.csv` — 20-row blank template (`ORG-001`..`ORG-020`) for 2–3 blinded auditors + PPI outputs.
   - `python3 compute_expert_validation.py expert_validation_template.csv` → ICC(2,1), Spearman $\rho$ with 2,000-bootstrap 95% CI, gate precision/recall/F1, and exact Abstract sentence.
3. **PNI & PII-Field Human Benchmark (#16):**
   - `pni_annotation_sheet.csv` — **95 real crawled privacy-notice URLs** from the prototype backup with blank `rater1_*`, `rater2_*`, `adjudicated_*` columns (blinded from scanner output!).
   - `pni_scanner_reference.csv` — `heading-match-v1` scanner verdicts kept separate for blinded evaluation.
   - `pii_field_audit_template.csv` — blank template for human spot-checking detected PII form fields.
   - `python3 compute_pni_benchmark.py pni_annotation_sheet.csv pni_scanner_reference.csv` → Cohen's $\kappa$ and per-class F1.
4. **Ethics, Consent & IEEE Access Guidelines (#24, #25):**
   - `ethics_consent_and_ieee_guidelines.md` — IEEE PSPB 8.1.1.E/8.2.1.B.6 + Generative AI disclosure checklist + Sampling Guidelines v1.0 review fixes + written consent form template.

## Publishing Code & Anonymized Data (#25)
1. Confirm `backend/exports/` contains no identifiable emails/credentials before making public.
2. Tag a release (e.g., `v2026.12-v3`) on GitHub (`https://github.com/meh-me/data-privacy` once set public) and link it to **Zenodo** (or upload to **IEEE DataPort**) to mint a permanent DOI.
3. Paste the minted DOI into Section VIII item 5 of `IEEE_ACCESS_PPI_Journal_Paper.tex`.
