"""SRI-by-sector figure for the PPI paper (IEEE single-column, 300 DPI)."""
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

SRC = r"web_summary.csv"  # pooled SRI survey data; place this CSV alongside the script
OUT = r"C:/Users/sapna/Downloads/data-privacy/data-privacy/fig_sri_sector.png"

rows = list(csv.DictReader(open(SRC, encoding="utf-8")))
sec = {}
for r in rows:
    if r["group"] == "sector" and r["metric"] == "SRI mean":
        sec[r["value"]] = {"mean": float(r["result"]), "n": int(r["n"])}
    if r["group"] == "sector" and r["metric"] == "SRI sd":
        sec.setdefault(r["value"], {})["sd"] = float(r["result"]) if r["result"] else 0.0
overall = next(float(r["result"]) for r in rows
               if r["group"] == "all" and r["metric"] == "SRI mean")

# drop the single-site insurance cell (no SD, noisy) to keep the figure honest
order = [k for k in sorted(sec, key=lambda k: sec[k]["mean"]) if sec[k]["n"] >= 2]
labels = [k.capitalize() for k in order]
means = [sec[k]["mean"] for k in order]
sds = [sec[k].get("sd", 0.0) for k in order]
ns = [sec[k]["n"] for k in order]

plt.rcParams.update({
    "font.family": "serif", "font.size": 8,
    "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
})
fig, ax = plt.subplots(figsize=(3.45, 3.05))
y = range(len(order))
# shade bars by value (sequential, grayscale-safe single hue)
cmap = plt.cm.Blues
colors = [cmap(0.35 + 0.5 * (m - min(means)) / (max(means) - min(means))) for m in means]
ax.barh(y, means, color=colors, edgecolor="#1a3a5c", linewidth=0.5,
        xerr=sds, error_kw=dict(ecolor="#555555", elinewidth=0.7, capsize=2))
# overall-mean reference line
ax.axvline(overall, color="#b22222", linewidth=0.9, linestyle="--", zorder=3)
ax.text(overall + 0.6, len(order) - 0.35, f"Overall {overall:.1f}",
        color="#b22222", fontsize=7, rotation=90, va="top", ha="left")
# value + n labels at bar base
for yi, (m, n) in enumerate(zip(means, ns)):
    ax.text(1.5, yi, f"{m:.1f}  (n={n})", va="center", ha="left",
            fontsize=6.6, color="#0b0b0b")
ax.set_yticks(list(y))
ax.set_yticklabels(labels)
ax.set_xlim(0, 100)
ax.set_xlabel("Server Risk Index (SRI), higher is better")
ax.xaxis.set_major_locator(MultipleLocator(20))
ax.grid(axis="x", color="#dddddd", linewidth=0.5, zorder=0)
ax.set_axisbelow(True)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.tight_layout(pad=0.4)
fig.savefig(OUT, dpi=300)
print("wrote", OUT, "sectors:", len(order))
