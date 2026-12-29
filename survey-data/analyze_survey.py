"""Reproducible analysis of the real N=54 SurveyMonkey PPI survey (7 collectors).

Reads the 7 Data_All_261221*.pdf exports, recovers per-answer counts from the
bar-chart geometry (bar colour = answer position; bar width, calibrated against
the printed axis ticks, = percentage), aggregates to pooled counts, writes tidy
CSVs, and recomputes the chi-square / binomial tests reported in the paper.

Validated: file (1) Q1 recovers the only text-table page exactly
(BFSI 2, Health 1, CPR 1, Other 12 / 16).
"""
import csv, glob, os, re
import numpy as np
try:
    from scipy.stats import chisquare, binomtest
    HAVE_SCIPY = True
except Exception:
    HAVE_SCIPY = False

SRC = r"C:/Users/sapna/Downloads/attachments"
OUTDIR = r"C:/Users/sapna/Downloads/data-privacy/data-privacy/survey-data"
os.makedirs(OUTDIR, exist_ok=True)

COLORS = {(0.0, 0.749, 0.4353): 1, (0.3137, 0.4863, 0.7137): 2,
          (0.9765, 0.7451, 0.0): 3, (0.4196, 0.7843, 0.8039): 4}
LABELS = {
    "Q1": ["BFSI (incl. payments)", "Healthcare & pharma",
           "Consumer products/retail/e-commerce", "Other (education/legal/IT)"],
    "Q2": ["NIST Privacy Framework", "GDPR", "ISO/IEC 27701:2025", "Other"],
    "Q3": ["60:40", "70:30", "50:50", "40:60"],
    "Q4": ["Consistently across all SDLC", "In some projects/stages",
           "Initiated", "Not sure"],
    "Q5": ["Appropriate as proposed", "Appropriate, ranges need adjustment",
           "Optimising range 80-100", "Not sure"],
    "Q6": ["No standardized framework/KPIs", "Hard to evaluate org+tech controls",
           "Limited visibility into posture", "Insufficient privacy resources"],
    "Q7": ["Yes, fully", "Yes, partially", "No", "Not sure"],
    "Q8": ["Led by DPO", "Led by CISO", "Led by another role", "No dedicated team"],
    "Q9": ["Dedicated AI governance team", "Assigned to existing team", "No", "Not sure"],
    "Q10": ["Defined quantitative metrics, reviewed", "Some activities, limited metrics",
            "Informal/occasional review", "No systematic measurement"],
}
QTEXT = {
    "Q1": "Industry sector", "Q2": "Privacy frameworks used",
    "Q3": "Org:Tech weighting preference", "Q4": "Privacy-by-Design in SDLC",
    "Q5": "Maturity levels & PPI ranges appropriateness", "Q6": "Main challenges",
    "Q7": "Quantitatively-managed governance", "Q8": "Privacy team leadership",
    "Q9": "AI governance", "Q10": "Progress measurement",
}


def cidx(fill):
    if not fill:
        return None
    for c, i in COLORS.items():
        if all(abs(fill[k] - c[k]) < 0.03 for k in range(3)):
            return i
    return None


def group_of(pdf):
    import pdfplumber  # noqa
    t = pdf.pages[0].extract_text() or ""
    return t.split(" - ")[0].strip() if t.startswith("Group") else "General"


def extract(path):
    import pdfplumber
    res = {}
    with pdfplumber.open(path) as pdf:
        grp = group_of(pdf)
        for pg in pdf.pages:
            t = pg.extract_text() or ""
            m = re.search(r"\b(Q\d+)\s+(\d+)\s+responses", t)
            if not m:
                continue
            q, n = m.group(1), int(m.group(2))
            ticks = sorted({(int(w['text'][:-1]), (w['x0'] + w['x1']) / 2)
                            for w in pg.extract_words()
                            if re.fullmatch(r"\d{1,3}%", w['text'])})
            if len(ticks) < 2:
                continue
            pcts = np.array([p for p, _ in ticks]); xs = np.array([x for _, x in ticks])
            b, a = np.polyfit(pcts, xs, 1)
            bars = {}
            for r in pg.rects:
                ci = cidx(r.get('non_stroking_color'))
                if ci and (r['x1'] - r['x0']) > 1:
                    bars[ci] = max(bars.get(ci, 0.0), (r['x1'] - a) / b)
            pcts = [bars.get(i, 0.0) for i in range(1, 5)]
            multi = sum(pcts) > 115  # select-all-that-apply question
            raw = [p / 100 * n for p in pcts]
            if multi:
                counts = {i + 1: int(round(raw[i])) for i in range(4)}
            else:  # largest-remainder rounding so counts sum to n exactly
                fl = [int(x) for x in raw]
                rem = n - sum(fl)
                order = sorted(range(4), key=lambda i: raw[i] - fl[i], reverse=True)
                for k in range(rem):
                    fl[order[k]] += 1
                counts = {i + 1: fl[i] for i in range(4)}
            res[q] = {"n": n, "counts": counts, "multi": multi}
    return grp, res


files = sorted(glob.glob(os.path.join(SRC, "Data_All_261221*.pdf")))
rows = []
pooled = {q: {i: 0 for i in range(1, 5)} for q in LABELS}
pooled_n = {q: 0 for q in LABELS}
per_group = {}
for f in files:
    grp, res = extract(f)
    per_group[grp] = res
    for q, d in res.items():
        pooled_n[q] += d["n"]
        for i in range(1, 5):
            c = d["counts"][i]
            pooled[q][i] += c
            rows.append({"group": grp, "question": q, "q_text": QTEXT[q],
                         "choice_index": i, "choice": LABELS[q][i - 1],
                         "count": c, "question_n": d["n"]})

with open(os.path.join(OUTDIR, "survey_raw_counts.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=["group", "question", "q_text", "choice_index",
                                       "choice", "count", "question_n"])
    w.writeheader(); w.writerows(rows)

with open(os.path.join(OUTDIR, "survey_pooled.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["question", "q_text", "choice", "count", "pct", "pooled_n"])
    for q in LABELS:
        n = pooled_n[q]
        for i in range(1, 5):
            c = pooled[q][i]
            w.writerow([q, QTEXT[q], LABELS[q][i - 1], c,
                        f"{100*c/n:.1f}" if n else "", n])

print("collectors:", {g: r.get('Q1', {}).get('n') for g, r in per_group.items()})
print("total N =", sum(r.get('Q1', {}).get('n', 0) for r in per_group.values()))
print()
for q in LABELS:
    obs = [pooled[q][i] for i in range(1, 5)]
    n = pooled_n[q]
    multi = any(per_group[g].get(q, {}).get("multi") for g in per_group)
    tag = " [multi-select]" if multi else ""
    line = f"{q} {QTEXT[q]:36s} n={n:2d}{tag}  " + "  ".join(
        f"{LABELS[q][i]}={obs[i]}({100*obs[i]/n:.0f}%)" for i in range(4))
    print(line)
    if HAVE_SCIPY and n and not multi:
        tot = sum(obs)
        chi, p = chisquare(obs, [tot / 4] * 4)
        print(f"      chi2(unif, df=3)={chi:.2f}, p={p:.4f}")

# Specific paper claims
print("\n--- paper-claim checks ---")
n3 = pooled_n["Q3"]
print(f"Q3 60:40 = {pooled['Q3'][1]}/{n3} = {100*pooled['Q3'][1]/n3:.1f}% (paper 32.1%)")
print(f"Q3 60:40+70:30 = {pooled['Q3'][1]+pooled['Q3'][2]}/{n3} = {100*(pooled['Q3'][1]+pooled['Q3'][2])/n3:.1f}% (paper 56.6%)")
n5 = pooled_n["Q5"]
endorse = pooled['Q5'][1] + pooled['Q5'][2]
print(f"Q5 endorse(L1-L5) = {endorse}/{n5} = {100*endorse/n5:.1f}% (paper 67.9%)")
if HAVE_SCIPY:
    print("  binom(endorse,n5,0.5) p =", f"{binomtest(endorse, n5, 0.5).pvalue:.4f}", "(paper 0.013)")
print("wrote CSVs to", OUTDIR)
