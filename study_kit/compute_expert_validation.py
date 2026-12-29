"""Compute ICC(2,1), Spearman rho (bootstrap 95% CI), and gate precision/recall/F1.

Usage:
    python3 compute_expert_validation.py expert_validation_template.csv
"""
import csv, math, random, statistics, sys

def spearman(xs, ys):
    def ranks(a):
        s = sorted((v, i) for i, v in enumerate(a))
        r = [0.0] * len(a)
        i = 0
        while i < len(s):
            j = i
            while j < len(s) and s[j][0] == s[i][0]:
                j += 1
            av = 0.5 * (i + j - 1) + 1.0
            for k in range(i, j):
                r[s[k][1]] = av
            i = j
        return r
    rx, ry = ranks(xs), ranks(ys)
    n = len(xs)
    mx, my = sum(rx) / n, sum(ry) / n
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return num / den if den else 0.0

def icc_2_1(ratings):
    """Two-way random, absolute agreement, single measures ICC(2,1).
    ratings: n subjects x k raters."""
    n = len(ratings)
    k = len(ratings[0])
    grand = sum(sum(r) for r in ratings) / (n * k)
    rm = [sum(r) / k for r in ratings]
    cm = [sum(ratings[i][j] for i in range(n)) / n for j in range(k)]
    SSR = k * sum((m - grand) ** 2 for m in rm)
    SSC = n * sum((m - grand) ** 2 for m in cm)
    SST = sum((ratings[i][j] - grand) ** 2 for i in range(n) for j in range(k))
    SSE = SST - SSR - SSC
    MSR = SSR / (n - 1)
    MSC = SSC / (k - 1)
    MSE = SSE / ((n - 1) * (k - 1))
    num = MSR - MSE
    den = MSR + (k - 1) * MSE + (k / n) * (MSC - MSE)
    return num / den if den else 0.0

def main(path):
    rows = [r for r in csv.DictReader(open(path, encoding="utf-8-sig")) if r.get("ppi_final", "").strip() and r.get("auditor1_score", "").strip()]
    if len(rows) < 5:
        print(f"Found {len(rows)} populated rows — collect N>=20 consenting orgs and 2-3 blinded auditors first.")
        return
    has3 = all(r.get("auditor3_score", "").strip() for r in rows)
    mat = [[float(r["auditor1_score"]), float(r["auditor2_score"])] + ([float(r["auditor3_score"])] if has3 else []) for r in rows]
    exp_mean = [statistics.mean(x) for x in mat]
    ppi_final = [float(r["ppi_final"]) for r in rows]
    ppi_ungated = [float(r["ppi_ungated"]) for r in rows if r.get("ppi_ungated", "").strip()]

    icc_aud = icc_2_1(mat)
    icc_ppi = icc_2_1([[e, p] for e, p in zip(exp_mean, ppi_final)])
    rho = spearman(exp_mean, ppi_final)
    rng = random.Random(42)
    boots = []
    n = len(rows)
    for _ in range(2000):
        idx = [rng.randrange(n) for _ in range(n)]
        boots.append(spearman([exp_mean[i] for i in idx], [ppi_final[i] for i in idx]))
    boots.sort()
    ci_lo, ci_hi = boots[int(0.025 * len(boots))], boots[int(0.975 * len(boots))]

    # Majority-vote expert gate ground truth vs PPI pre-fusion gate
    tp = fp = fn = tn = 0
    for r in rows:
        votes = [int(r["auditor1_gate"]), int(r["auditor2_gate"])] + ([int(r["auditor3_gate"])] if has3 else [])
        gt = 1 if sum(votes) >= (len(votes) / 2.0) else 0
        pr = int(r["ppi_pre_gate"])
        if gt == 1 and pr == 1: tp += 1
        elif gt == 0 and pr == 1: fp += 1
        elif gt == 1 and pr == 0: fn += 1
        else: tn += 1
    prec = tp / (tp + fp) if (tp + fp) else 0.0
    rec = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0

    print(f"N = {n} organizations ({'3' if has3 else '2'} blinded auditors)")
    print(f"Inter-auditor ICC(2,1) = {icc_aud:.3f} | PPI vs Expert Mean ICC(2,1) = {icc_ppi:.3f}")
    print(f"Spearman rho = {rho:.3f} (95% bootstrap CI [{ci_lo:.3f}, {ci_hi:.3f}])")
    print(f"Gate Precision = {prec:.3f}, Recall = {rec:.3f}, F1 = {f1:.3f} (TP={tp}, FP={fp}, FN={fn}, TN={tn})")
    print("\nReady-to-paste Abstract sentence:")
    print(f"We evaluate PPI on {n} organizations against blinded expert ratings, obtaining "
          f"ICC = {icc_ppi:.2f}, Spearman rho = {rho:.2f} (95% CI [{ci_lo:.2f}, {ci_hi:.2f}]) "
          f"and gate precision/recall = {prec:.2f}/{rec:.2f}.")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "expert_validation_template.csv")
