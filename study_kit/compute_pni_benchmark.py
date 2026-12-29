"""Compute Cohen's kappa (rater1 vs rater2) and per-class F1 (heading-match-v1 vs consensus).

Usage:
    python3 compute_pni_benchmark.py pni_annotation_sheet.csv pni_scanner_reference.csv
"""
import csv, sys
from collections import Counter

CLASSES = ("present", "partial", "absent")
FIELDS = ("legal_basis", "purpose", "subject_rights", "retention",
          "cross_border_transfer", "consent_withdrawal", "dpo_contact", "children_controls")

def cohen_kappa(a, b):
    n = len(a)
    if not n: return 0.0
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum((ca[c] / n) * (cb[c] / n) for c in CLASSES)
    return (po - pe) / (1.0 - pe) if pe < 1.0 else 1.0

def per_class_f1(gold, pred):
    out = {}
    for c in CLASSES:
        tp = sum(g == c and p == c for g, p in zip(gold, pred))
        fp = sum(g != c and p == c for g, p in zip(gold, pred))
        fn = sum(g == c and p != c for g, p in zip(gold, pred))
        prec = tp / (tp + fp) if (tp + fp) else 0.0
        rec = tp / (tp + fn) if (tp + fn) else 0.0
        out[c] = round(2 * prec * rec / (prec + rec), 3) if (prec + rec) else 0.0
    return out

def main(ann_path, ref_path):
    ann = list(csv.DictReader(open(ann_path, encoding="utf-8-sig")))
    ref = {r["org_code"]: r for r in csv.DictReader(open(ref_path, encoding="utf-8-sig"))}
    done = [r for r in ann if r.get("rater1_legal_basis", "").strip() and r.get("rater2_legal_basis", "").strip()]
    if len(done) < 10:
        print(f"Found {len(done)} double-annotated notices — target >=100 notices before reporting kappa/F1.")
        return
    for f in FIELDS:
        r1 = [r[f"rater1_{f}"].strip().lower() for r in done]
        r2 = [r[f"rater2_{f}"].strip().lower() for r in done]
        adj = [r[f"adjudicated_{f}"].strip().lower() or r1[i] for i, r in enumerate(done)]
        pred = [ref[r["org_code"]][f].strip().lower() for r in done]
        print(f"{f:22s}: kappa={cohen_kappa(r1, r2):.3f} | F1={per_class_f1(adj, pred)}")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "pni_annotation_sheet.csv",
         sys.argv[2] if len(sys.argv) > 2 else "pni_scanner_reference.csv")
