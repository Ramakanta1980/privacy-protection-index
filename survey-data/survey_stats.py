"""Reinforce the N=54 survey section with 95% Wilson CIs, effect sizes, a
Holm-Bonferroni correction across the inferential family, and three additional
significant findings (Q1, Q7, Q9). Reads survey-data/survey_pooled.csv; all
numbers are recomputed from the archived counts (no new data)."""
import csv, math
from scipy.stats import chisquare, binomtest

SRC = r"C:/Users/sapna/Downloads/data-privacy/data-privacy/survey-data/survey_pooled.csv"

pooled = {}
for r in csv.DictReader(open(SRC, encoding="utf-8-sig")):
    pooled.setdefault(r["question"], {"n": int(r["pooled_n"]), "counts": [], "labels": []})
    pooled[r["question"]]["counts"].append(int(r["count"]))
    pooled[r["question"]]["labels"].append(r["choice"])

def wilson(k, n, z=1.96):
    if n == 0: return (0, 0)
    p = k / n; d = 1 + z*z/n
    c = (p + z*z/(2*n)) / d
    h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    return (100*(c-h), 100*(c+h))

def cohen_h(p, p0=0.5):
    return abs(2*math.asin(math.sqrt(p)) - 2*math.asin(math.sqrt(p0)))

def cramers_v(obs):  # GoF vs uniform, df=k-1
    n = sum(obs); k = len(obs)
    chi, _ = chisquare(obs, [n/k]*k)
    return math.sqrt(chi / (n*(k-1))), chi

print("=== Per-question: GoF chi^2 vs uniform, Cramer's V (effect size) ===")
gof = {}
for q in sorted(pooled, key=lambda x: int(x[1:])):
    obs = pooled[q]["counts"]; n = sum(obs)
    v, chi = cramers_v(obs)
    _, p = chisquare(obs, [n/len(obs)]*len(obs))
    gof[q] = p
    print(f"{q}: n={n:2d} counts={obs} chi2={chi:5.2f} p={p:.4f} V={v:.3f}")

print("\n=== Holm-Bonferroni across the GoF family ===")
items = sorted(gof.items(), key=lambda kv: kv[1])
m = len(items)
print(f"family size m={m}")
for rank, (q, p) in enumerate(items):
    adj = min(1.0, (m - rank) * p)
    sig = "sig" if adj < 0.05 else "n.s."
    print(f"  {q}: raw p={p:.4f}  Holm-adj={adj:.4f}  {sig}")

print("\n=== Headline proportions: Wilson 95% CI + binomial vs 0.5 + Cohen's h ===")
# (question, k successes, n, description)
heads = [
    ("Q2", pooled["Q2"]["counts"][1]+pooled["Q2"]["counts"][2], pooled["Q2"]["n"], "GDPR+ISO combined"),
    ("Q3", pooled["Q3"]["counts"][0], pooled["Q3"]["n"], "60:40 modal"),
    ("Q4", pooled["Q4"]["counts"][0], pooled["Q4"]["n"], "PbD across SDLC"),
    ("Q5", pooled["Q5"]["counts"][0]+pooled["Q5"]["counts"][1], pooled["Q5"]["n"], "endorse L1-L5"),
    ("Q7", pooled["Q7"]["counts"][0]+pooled["Q7"]["counts"][1], pooled["Q7"]["n"], "quant. governance yes"),
    ("Q8", pooled["Q8"]["counts"][0], pooled["Q8"]["n"], "DPO-led"),
    ("Q9", pooled["Q9"]["counts"][0]+pooled["Q9"]["counts"][1], pooled["Q9"]["n"], "has AI-gov team"),
    ("Q10", pooled["Q10"]["counts"][0], pooled["Q10"]["n"], "quant KPIs"),
]
for q, k, n, desc in heads:
    lo, hi = wilson(k, n); p = k/n
    bp = binomtest(k, n, 0.5).pvalue
    print(f"{q} {desc:22}: {k}/{n}={100*p:4.1f}%  95% CI [{lo:4.1f},{hi:4.1f}]  "
          f"binom p={bp:.4f}  h={cohen_h(p):.2f}")

print("\n=== New findings to add (Q1, Q7, Q9) ===")
q1 = pooled["Q1"]; i_other = q1["counts"].index(max(q1["counts"]))
lo,hi = wilson(q1["counts"][3], q1["n"])
print(f"Q1 sector '{q1['labels'][3]}': {q1['counts'][3]}/{q1['n']}={100*q1['counts'][3]/q1['n']:.0f}% CI[{lo:.0f},{hi:.0f}]")
for q,desc in [("Q7","quant-managed governance (yes fully/partially)"),("Q9","has AI-governance team")]:
    k = pooled[q]["counts"][0]+pooled[q]["counts"][1]; n = pooled[q]["n"]
    lo,hi = wilson(k,n); _,p = chisquare(pooled[q]["counts"], [n/4]*4)
    print(f"{q} {desc}: {k}/{n}={100*k/n:.0f}% CI[{lo:.0f},{hi:.0f}] GoF p={p:.4g}")
