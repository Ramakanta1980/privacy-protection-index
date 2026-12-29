# Experiments

- `ablation.py` — component ablation of the pre-fusion statutory-gated PPI on the
  five canonical synthetic profiles (Table 11 inputs) plus a targeted critical-only
  probe. Removes one mechanism at a time (min-channel gate, critical-control gate,
  95-point ceiling) and recomputes each profile. The "Full" column reproduces the
  paper's Table 12 pre-fusion row exactly, validating the harness. Run:
  `python ablation.py`
