# PPI Domain-Weight Delphi — Round 2 instrument

Round 2 is where a Delphi becomes a Delphi: the **same panelists** from Round 1
re-allocate their 100 points **after seeing the anonymous group result**. This is
what builds (or fails to build) consensus, and what the paper's withdrawn draft
never had raw sheets for. Do not skip it.

## Step 1 — send each panelist their personalized feedback

For every domain, circulate the Round 1 **group median** and **IQR** (from
`compute_delphi_stats.py`), next to **that panelist's own Round 1 number**. Use
this block (fill the brackets from the Round 1 output):

```
Domain                  Group R1 median [IQR]     Your R1 points
D01 Data Collection        [__]   [__–__]            [__]
D02 Data Subject Rights    [__]   [__–__]            [__]
D03 Transparency           [__]   [__–__]            [__]
D04 Security Safeguards    [__]   [__–__]            [__]
D05 Storage Limitation     [__]   [__–__]            [__]
D06 Accuracy               [__]   [__–__]            [__]
D07 Accountability         [__]   [__–__]            [__]
D08 Data Transfer          [__]   [__–__]            [__]
```

## Step 2 — the Round 2 task

> Having seen the panel's Round 1 result, **distribute 100 points again** across
> the eight domains. You may keep or change your Round 1 numbers. **If any of your
> Round 2 numbers falls outside the group IQR for that domain, add one line of
> justification** (standard Delphi practice — it keeps dissent visible instead of
> forcing false consensus).

```
D01 : ____   D02 : ____   D03 : ____   D04 : ____
D05 : ____   D06 : ____   D07 : ____   D08 : ____     TOTAL : 100
```

Out-of-IQR justifications:
> …

## Step 3 — record and score

Enter Round 2 allocations into columns `r2_D01 … r2_D08` of the same CSV; mark any
panelist who did not return Round 2 as `dropped_out_r2 = yes`. Then:

```
python compute_delphi_stats.py delphi_round1_round2_template.csv
```

You now get, for **both** rounds: tie-corrected Kendall's $W$, per-domain median
and IQR, the Round 1 → Round 2 shift ($\Delta$), dropout count/rate, Cronbach's
$\alpha$, a **consensus flag per domain** (IQR within threshold), and the
**normalized mean weights** ($\sum = 1.00$) ready to paste into Table 3 — plus a
LaTeX block.

## Consensus & reporting conventions (state these in the paper)

- **Convergence:** report $W_{\text{R1}} \to W_{\text{R2}}$; rising $W$ and
  shrinking IQRs indicate consensus building.
- **Consensus threshold:** a domain is "consensus" if its Round 2 IQR
  $\le$ the pre-set threshold (default 10 points; set it *before* Round 2).
- **Stopping rule:** stop after Round 2 (fixed two-round design) regardless of
  outcome; do **not** run extra rounds to manufacture agreement.
- **Report honestly:** publish the final $W$, dropout rate, and any domains that
  did **not** reach consensus. A modest $W$ reported truthfully is publishable;
  an inflated one is not.

Only after this is populated with real panel data should the Table 3 weights be
replaced and the §III "withdrawn Delphi" disclosure be updated.
