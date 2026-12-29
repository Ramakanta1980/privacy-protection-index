"""Transport-security panel (India vs Global) for the PPI paper."""
import csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

SRC = r"web_summary.csv"  # pooled SRI survey data; place this CSV alongside the script
OUT = r"C:/Users/sapna/Downloads/data-privacy/data-privacy/fig_sri_transport.png"

# (csv metric, display label); top-to-bottom order as listed
METRICS = [
    ("% TLS 1.3", "TLS 1.3 negotiated"),
    ("% http->https redirect", "HTTP\u2192HTTPS redirect"),
    ("% valid certificate", "Valid certificate"),
    ("% accepts TLS 1.0/1.1", "Accepts legacy TLS 1.0/1.1 \u25bc"),
    ("% Server header reveals version", "Server reveals version \u25bc"),
]
rows = list(csv.DictReader(open(SRC, encoding="utf-8")))


def val(group, value, metric):
    for r in rows:
        if r["group"] == group and r["value"] == value and r["metric"] == metric:
            return float(r["result"]) if r["result"] else 0.0
    return 0.0


labels = [lab for _, lab in METRICS]
india = [val("region", "India", m) for m, _ in METRICS]
glob = [val("region", "Global", m) for m, _ in METRICS]
# plot bottom..top, so reverse to keep listed order top-down
labels, india, glob = labels[::-1], india[::-1], glob[::-1]

plt.rcParams.update({
    "font.family": "serif", "font.size": 8,
    "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
})
fig, ax = plt.subplots(figsize=(3.45, 2.5))
y = np.arange(len(labels))
h = 0.38
c_in, c_gl = "#2166ac", "#92c5de"
ax.barh(y + h / 2, india, height=h, color=c_in, edgecolor="#13324f",
        linewidth=0.4, label="India (n=38)")
ax.barh(y - h / 2, glob, height=h, color=c_gl, edgecolor="#4a7a97",
        linewidth=0.4, label="Global (n=20)")
for yi, (vi, vg) in enumerate(zip(india, glob)):
    ax.text(vi + 1.5, yi + h / 2, f"{vi:.0f}", va="center", fontsize=6, color="#13324f")
    ax.text(vg + 1.5, yi - h / 2, f"{vg:.0f}", va="center", fontsize=6, color="#2a556b")
ax.set_yticks(list(y))
ax.set_yticklabels(labels)
ax.set_xlim(0, 100)
ax.set_xlabel("Sites (%)")
ax.xaxis.set_major_locator(MultipleLocator(20))
ax.grid(axis="x", color="#dddddd", linewidth=0.5, zorder=0)
ax.set_axisbelow(True)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.legend(loc="lower right", fontsize=6.5, frameon=False, handlelength=1.1)
fig.tight_layout(pad=0.4)
fig.savefig(OUT, dpi=300)
print("wrote", OUT)
