"""Compute tie-corrected Kendall's W, R1/R2 median, IQR, shift, Cronbach's alpha,
per-domain consensus flags, normalized weights (sum=1.00) vs. the current author
priors, and LaTeX for Table 3.

Usage:
    python compute_delphi_stats.py delphi_round1_round2_template.csv

Contains zero fabricated data: it only computes on whatever real panel rows are
present. An empty template prints a notice and exits.
"""
import csv, statistics, sys

DOMAINS = [f"D0{i}" for i in range(1, 9)]
DOMAIN_NAMES = {
    "D01": "Data Collection", "D02": "Data Subject Rights", "D03": "Transparency",
    "D04": "Security Safeguards", "D05": "Storage Limitation", "D06": "Accuracy",
    "D07": "Accountability", "D08": "Data Transfer",
}
# Current baseline author-assigned priors (Table 3) for side-by-side comparison.
AUTHOR_PRIORS = {"D01": 0.15, "D02": 0.15, "D03": 0.15, "D04": 0.10,
                 "D05": 0.10, "D06": 0.10, "D07": 0.20, "D08": 0.05}
CONSENSUS_IQR_THRESHOLD = 10.0  # points; set BEFORE Round 2, report it in the paper


def rank_with_ties(vals):
    idx = sorted(range(len(vals)), key=lambda i: -vals[i])  # higher weight = rank 1
    ranks = [0.0] * len(vals)
    tie_groups = []
    i = 0
    while i < len(vals):
        j = i
        while j < len(vals) and vals[idx[j]] == vals[idx[i]]:
            j += 1
        avg = 0.5 * (i + j - 1) + 1.0
        for k in range(i, j):
            ranks[idx[k]] = avg
        if j - i > 1:
            tie_groups.append(j - i)
        i = j
    return ranks, tie_groups


def kendall_w_tie_corrected(matrix):
    """matrix: m panelists x k domains of raw weights or ratings."""
    m = len(matrix)
    k = len(matrix[0])
    if m < 2:
        return 0.0, 0.0
    col_sums = [0.0] * k
    T_total = 0.0
    for row in matrix:
        r, ties = rank_with_ties(row)
        for j in range(k):
            col_sums[j] += r[j]
        T_total += sum(t**3 - t for t in ties)
    mean_r = sum(col_sums) / k
    S = sum((s - mean_r) ** 2 for s in col_sums)
    denom = m**2 * (k**3 - k) - m * T_total
    W = (12.0 * S / denom) if denom > 0 else 0.0
    chi2 = m * (k - 1) * W
    return W, chi2


def cronbach_alpha(matrix):
    """matrix: m panelists (cases) x k domains (items)."""
    m = len(matrix)
    k = len(matrix[0])
    if m < 2:
        return float("nan")
    item_var = [statistics.variance([row[j] for row in matrix]) for j in range(k)]
    tot_var = statistics.variance([sum(row) for row in matrix])
    if tot_var == 0:
        return float("nan")
    return (k / (k - 1)) * (1 - sum(item_var) / tot_var)


def iqr(xs):
    s = sorted(xs)
    n = len(s)
    q1 = s[n // 4] if n >= 4 else s[0]
    q3 = s[(3 * n) // 4] if n >= 4 else s[-1]
    return statistics.median(s), q1, q3


def round_block(matrix, name):
    m = len(matrix)
    w, chi2 = kendall_w_tie_corrected(matrix)
    alpha = cronbach_alpha(matrix)
    # For 100-point allocations every row sums to 100 (ipsative), so Cronbach's
    # alpha is undefined; Kendall's W is the correct consensus statistic here.
    alpha_str = f"{alpha:.3f}" if alpha == alpha else "n/a (sum-constrained; use W)"
    print(f"{name}: m={m}, tie-corrected Kendall W={w:.4f}, chi2={chi2:.2f} (df=7), "
          f"Cronbach alpha={alpha_str}")
    stats = {}
    for j, d in enumerate(DOMAINS):
        med, q1, q3 = iqr([row[j] for row in matrix])
        stats[d] = {"median": med, "q1": q1, "q3": q3, "iqr": q3 - q1,
                    "mean": statistics.mean(row[j] for row in matrix)}
    return w, chi2, alpha, stats


def main(path):
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))

    def full(prefix):
        return [[float(r[f"{prefix}_{d}"]) for d in DOMAINS] for r in rows
                if all(r.get(f"{prefix}_{d}", "").strip() for d in DOMAINS)]

    r1, r2 = full("r1"), full("r2")
    if not r1:
        print("Template is empty - populate r1_D01..r1_D08 (and later r2_*) with "
              "real panel allocations from delphi_instrument_round1.md, then re-run.")
        return

    _, _, _, s1 = round_block(r1, "Round 1")
    sfinal = s1
    if r2:
        _, _, _, s2 = round_block(r2, "Round 2")
        drop = len(r1) - len(r2)
        print(f"Dropouts R1->R2: {drop} ({100*drop/len(r1):.1f}%)")
        sfinal = s2

    print("\nPer-domain (points, 0-100):")
    for d in DOMAINS:
        line = f"  {d} {DOMAIN_NAMES[d]:20s} median={sfinal[d]['median']:.1f} " \
               f"IQR={sfinal[d]['iqr']:.1f}"
        if r2:
            line += f"  delta(R1->R2 median)={s2[d]['median']-s1[d]['median']:+.1f}"
        line += "  consensus=" + ("YES" if sfinal[d]['iqr'] <= CONSENSUS_IQR_THRESHOLD else "no")
        print(line)

    total_mean = sum(sfinal[d]['mean'] for d in DOMAINS)
    print(f"\nNormalized mean weights (sum=1.00) vs current author priors "
          f"(IQR threshold={CONSENSUS_IQR_THRESHOLD:g} pts):")
    print(f"  {'ID':4s} {'Delphi w':>9s} {'Prior w':>9s} {'diff':>7s}")
    delphi_w = {}
    for d in DOMAINS:
        w = sfinal[d]['mean'] / total_mean if total_mean else 0.0
        delphi_w[d] = w
        print(f"  {d:4s} {w:9.3f} {AUTHOR_PRIORS[d]:9.2f} {w-AUTHOR_PRIORS[d]:+7.3f}")
    print(f"  SUM  {sum(delphi_w.values()):9.3f} {sum(AUTHOR_PRIORS.values()):9.2f}")

    print("\nLaTeX (Delphi-calibrated weight column for Table 3):")
    for d in DOMAINS:
        print(f"  {d} & {delphi_w[d]:.3f} \\\\")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "delphi_round1_round2_template.csv")
