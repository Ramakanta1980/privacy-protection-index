"""Security-header adoption figure (India vs Global) for the PPI paper."""
import csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

SRC = r"web_summary.csv"  # pooled SRI survey data; place this CSV alongside the script
OUT = r"C:/Users/sapna/Downloads/data-privacy/data-privacy/fig_sri_headers.png"

# metric label in csv -> short display label
HEAD = [
    ("% hsts header", "HSTS"),
    ("% x_frame_options header", "X-Frame-Options"),
    ("% x_content_type_options header", "X-Content-Type-Options"),
    ("% csp header", "Content-Security-Policy"),
    ("% x_xss_protection header", "X-XSS-Protection"),
    ("% referrer_policy header", "Referrer-Policy"),
    ("% permissions_policy header", "Permissions-Policy"),
]
rows = list(csv.DictReader(open(SRC, encoding="utf-8")))


def val(group, value, metric):
    for r in rows:
        if r["group"] == group and r["value"] == value and r["metric"] == metric:
            return float(r["result"]) if r["result"] else 0.0
    return 0.0


allv = [val("all", "all", m) for m, _ in HEAD]
india = [val("region", "India", m) for m, _ in HEAD]
glob = [val("region", "Global", m) for m, _ in HEAD]
labels = [lab for _, lab in HEAD]
order = np.argsort(allv)  # ascending -> plotted bottom..top so highest on top
labels = [labels[i] for i in order]
india = [india[i] for i in order]
glob = [glob[i] for i in order]

plt.rcParams.update({
    "font.family": "serif", "font.size": 8,
    "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
})
fig, ax = plt.subplots(figsize=(3.45, 3.05))
y = np.arange(len(labels))
h = 0.38
c_in, c_gl = "#2166ac", "#92c5de"  # colourblind-safe dark/light blue
ax.barh(y + h / 2, india, height=h, color=c_in, edgecolor="#13324f",
        linewidth=0.4, label="India (n=36)")
ax.barh(y - h / 2, glob, height=h, color=c_gl, edgecolor="#4a7a97",
        linewidth=0.4, label="Global (n=16)")
for yi, (vi, vg) in enumerate(zip(india, glob)):
    ax.text(vi + 1.5, yi + h / 2, f"{vi:.0f}", va="center", fontsize=6, color="#13324f")
    ax.text(vg + 1.5, yi - h / 2, f"{vg:.0f}", va="center", fontsize=6, color="#2a556b")
ax.set_yticks(list(y))
ax.set_yticklabels(labels)
ax.set_xlim(0, 100)
ax.set_xlabel("Sites presenting header (%)")
ax.xaxis.set_major_locator(MultipleLocator(20))
ax.grid(axis="x", color="#dddddd", linewidth=0.5, zorder=0)
ax.set_axisbelow(True)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.legend(loc="lower right", fontsize=6.5, frameon=False, handlelength=1.1)
fig.tight_layout(pad=0.4)
fig.savefig(OUT, dpi=300)
print("wrote", OUT)
