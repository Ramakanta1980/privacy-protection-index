# Ethics, Consent, Scanning Boundaries, and IEEE Access Compliance Checklist

Aligned with:
- **IEEE PSPB Operations Manual Sections 8.1.1.E and 8.2.1.B.6** (human subjects, IRB/ethics statement, informed consent)
- **IEEE Generative AI Disclosure Policy** (specific AI tool name, affected sections, extent of use in Acknowledgments)
- **Internal Review of PPI Sampling Guidelines v1.0** (4 Oct 2026: passive vs. authorized scanning, privacy/anonymization, responsible disclosure, retention)

---

## 1. IEEE Access Pre-Submission Requirements

- [ ] **IRB / Ethics Statement (Mandatory for Delphi, SurveyMonkey, and Auditor Studies):**
  - Insert official name of the PES University / institutional ethics committee and approval or exemption protocol number.
  - *If no formal review was conducted*, state explicitly why it was omitted/exempt (e.g., anonymous voluntary expert opinion survey collecting no sensitive or identifiable data) — per IEEE PSPB policy.
  - Explicitly confirm informed consent was obtained from all human participants (Delphi panelists, SurveyMonkey respondents, blinded auditors, and organization representatives).
- [ ] **Generative AI Disclosure (Acknowledgments):**
  - Name the exact AI system(s) used (e.g., model/version).
  - List the exact manuscript sections / artifacts assisted (code refactoring, bibliographic verification, LaTeX formatting, statistical scripts).
  - Specify extent of use (basic grammar editing alone is exempt, whereas code/text/figure assistance must be disclosed).
- [ ] **Data & Code Availability:**
  - Verify visibility of `https://github.com/meh-me/data-privacy` (make public or archive a frozen release tag on **Zenodo / IEEE DataPort** to mint a permanent DOI).
  - Attach only **anonymized / coded** organization identifiers (`ORG-001`, ..., `ORG-020+`) and aggregate demographics; keep identifiable participant contact lists strictly private and offline.

---

## 2. Scanning Boundaries & Legal Compliance (DPDP Act 2023 / IT Act 2000)

| Channel | Data Collected | Authorization Required | Handling |
|---|---|---|---|
| **WRI / CRI / PNI** | Public HTTP headers, cookies, TLS, published privacy notices | Unauthenticated, passive, publicly accessible checks only (no login bypass, no active exploitation, no end-user PII stored) | Code organization names (`ORG-xxx`) before publication to avoid defamation/reputational harm |
| **SRI (`ppi-server-scan.sh`)** | Internal host OS, TLS, listening ports, headers | **Written authorization required** (signed consent below) + single-use HMAC-SHA256 token (15-min TTL) | Exclude `localhost`, `test.com`, and pooled fallback baselines |
| **OMI (`tom_questions_v2.py`)** | 40 graded-exposure (`0.00–1.00`) organizational controls | **Written authorization required** from DPO / authorized officer | Attach supporting evidence refs; record respondent role (no personal email in public dataset) |

- **Responsible Disclosure:** If passive or authorized scanning detects a critical exposure (e.g., unauthenticated database port or exposed credentials), notify the organization's security/DPO contact privately before any publication; withhold identifying details in the paper.
- **Data Retention:** Store anonymized research snapshots per PES University thesis reproducibility policy (minimum 3–5 years post-publication, encrypted access-controlled storage). Replace any `"risk of breach is nil"` language with `"minimal risk, as only coded non-personal metadata is retained."`

---

## 3. Written Organization Authorization & Consent Form (Template, N ≥ 20 Cohort)

> **Study Title:** Validation of the Privacy Protection Index (PPI) Framework  
> **Institution:** PESU Centre for Information Security, Forensics and Cyber Resilience (C-ISFCR), PES University, Bengaluru, India  
> **Principal Investigator / Contact:** Ramakanta Mohapatra (`Ramakantam@yahoo.com`) | Supervisor: Dr. Sapna Vikram Mewundi (`sapnavm@pes.edu`)  
> **IRB / Ethics Ref.:** `[INSERT OFFICIAL IRB / EXEMPTION NUMBER]`
>
> We hereby authorize the research team to:
> 1. Conduct passive, unauthenticated scans of our public web domain (`[DOMAIN]`), cookies, and published privacy notice.
> 2. Receive one HMAC-SHA256-signed host configuration telemetry submission (`ppi-server-scan.sh`) executed voluntarily by our administrator. *(Optional — check box: [ ] Included [ ] Excluded)*
> 3. Record our authorized representative's graded-exposure responses to the 40-item TOM v2 questionnaire and have 2–3 blinded privacy auditors evaluate our posture under NDA.
>
> **Anonymity & Withdrawal:** Our organization will be reported solely under a coded identifier (`ORG-___`) in publications and public datasets. No end-user personal data will be collected. We may withdraw prior to manuscript submission without penalty.
>
> Authorized Name & Title: ___________________________  Signature: ________________  Date: __________
