# PPI Domain-Weight Delphi — Round 1 instrument

**Purpose.** Calibrate the eight PPI statutory privacy-domain weights
($w_{01}\dots w_{08}$, used in Table 3 of the paper) from an expert panel,
replacing the author-assigned baseline priors. This is a **two-round** Delphi;
this is Round 1.

**Panel.** Target **N ≥ 18** privacy experts (DPO/CIPP/CIPM/CISO/privacy-
counsel/privacy-engineering). Record each panelist's role, recruitment channel,
and any co-authorship / employment tie to the research group (for the conflict
disclosure the paper promises).

**Confidentiality.** Responses are individually confidential; only aggregated
statistics are reported. No identifiable contact list is attached to the data
(see `ethics_consent_and_ieee_guidelines.md`).

---

## The task

Below are the eight privacy domains. **Distribute exactly 100 points** across the
eight domains to reflect how much each should weigh in an organization's overall
privacy-protection score. More points = more important. You may give 0.
**Your eight numbers must sum to 100.** (Points ÷ 100 become the domain weight.)

| ID | Domain | Scope (DPDP 2023 / Rules 2025; GDPR) |
|---|---|---|
| D01 | **Data Collection** | Lawful basis, purpose limitation, consent, children's data. DPDP Sec. 4–6, 9; GDPR Art. 5–6, 8 |
| D02 | **Data Subject Rights** | Access, correction, erasure, withdraw consent. DPDP Sec. 6(4), 11–14; GDPR Art. 15–22 |
| D03 | **Transparency** | Standalone itemized privacy notice. DPDP Sec. 5, 6(3), Rule 3; GDPR Art. 12–14 |
| D04 | **Security Safeguards** | Encryption, access control, MFA. DPDP Sec. 8(5); GDPR Art. 32 |
| D05 | **Storage Limitation** | Retention schedules, purge on purpose end. DPDP Sec. 8(7); GDPR Art. 5(1)(e), 17 |
| D06 | **Accuracy** | Data kept accurate/complete/updated. DPDP Sec. 8(3); GDPR Art. 5(1)(d) |
| D07 | **Accountability** | DPO (SDF), DPIA, breach reporting (72 h). DPDP Sec. 8(6), Rule 7, Sec. 10; GDPR Art. 33, 37–39 |
| D08 | **Data Transfer** | Cross-border transfer restrictions. DPDP Sec. 16(1); GDPR Art. 44–49 |

### Your Round 1 allocation (must total 100)

```
D01 Data Collection      : ____
D02 Data Subject Rights  : ____
D03 Transparency         : ____
D04 Security Safeguards  : ____
D05 Storage Limitation   : ____
D06 Accuracy             : ____
D07 Accountability       : ____
D08 Data Transfer        : ____
                   TOTAL : 100
```

**Optional — one line of rationale** for your top-weighted and lowest-weighted
domain (qualitative, for the conflict/consensus appendix):

> …

---

## Recording responses

Enter each panelist's eight numbers into `delphi_round1_round2_template.csv`,
columns `r1_D01 … r1_D08` (one row per panelist `P01…P18`), and fill
`role_category`, `recruitment_channel`, `author_affiliation_tie` (yes/no).
Leave the `r2_*` columns blank until Round 2.

Then run:

```
python compute_delphi_stats.py delphi_round1_round2_template.csv
```

It reports the Round 1 panel size, tie-corrected Kendall's $W$, and the per-
domain median and IQR. Those medians/IQRs are the feedback you circulate in
Round 2 (`delphi_instrument_round2.md`).
