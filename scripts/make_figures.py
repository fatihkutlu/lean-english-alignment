"""Reproduce Figures 1 and 2 of the paper from the released result files.

Usage:  python scripts/make_figures.py      (writes figures/fig1_interventions.pdf and figures/fig2_layers.pdf)
Requires: pandas, numpy, matplotlib.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter, MultipleLocator

ROOT = Path(__file__).resolve().parent.parent
A = ROOT / "lean_nl_proje" / "analiz"
OUT = ROOT / "figures"
OUT.mkdir(exist_ok=True)
SIG = "9e333a0a1d1d"

plt.rcParams.update({
    "font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9,
    "legend.fontsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7,
    "axes.spines.top": False, "axes.spines.right": False,
    "xtick.direction": "out", "ytick.direction": "out",
    "legend.frameon": False, "axes.titlelocation": "left",
    "savefig.dpi": 400, "savefig.bbox": "tight",
    "pdf.fonttype": 42, "ps.fonttype": 42,
})


def num(x, nd=2):
    return f"{x:.{nd}f}".replace("-", "\u2212")


def numfmt(nd):
    return FuncFormatter(lambda v, p: num(v, nd) if abs(v) > 1e-12 else "0")


def letter(ax, s, dx, dy):
    ax.text(dx, dy, s, transform=ax.transAxes, fontsize=10, fontweight="bold", ha="left", va="bottom")


# ---------------------------------------------------------------- Figure 1
D4 = pd.read_csv(A / f"D4_ana_{SIG}.csv")
d4 = D4[D4.kurulum == "ana"]
order = [("terim_silme", "Terminology removal", "term"),
         ("hipotez_dusurme", "Hypothesis dropping", "struct"),
         ("niceleyici_degisimi", "Quantifier change", "struct"),
         ("olumsuzlama", "Conclusion negation", "struct"),
         ("iliski_degisimi", "Relation change", "struct"),
         ("kontrol_hipotez_sirasi", "Hypothesis reordering (control)", "control")]
rows = []
for key, label, kind in order:
    g = d4[d4.mudahale == key]
    rows.append((label, kind, g.Delta.mean(), g.Delta.min(), g.Delta.max(), g.bicim_ici_duyarlilik.mean(), int(g.n.iloc[0])))

FOCAL, MUTED = "#1F5FA8", "#7A7A7A"
col = {"term": FOCAL, "struct": MUTED, "control": MUTED}
y = np.arange(len(rows))[::-1]
labels = [f"{r[0]}\n(n = {r[6]:,})" for r in rows]
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(5.66, 3.0), sharey=True,
                               gridspec_kw={"width_ratios": [1.12, 1], "wspace": 0.24})
for yi, r in zip(y, rows):
    c = col[r[1]]
    ax1.plot([r[3], r[4]], [yi, yi], color=c, lw=1.2, solid_capstyle="butt", zorder=2)
    if r[1] == "control":
        ax1.plot(r[2], yi, marker="D", ms=5, mfc="white", mec=c, mew=1.2, ls="none", zorder=3)
    else:
        ax1.plot(r[2], yi, marker="o", ms=5.5, color=c, ls="none", zorder=3)
    ax2.barh(yi, r[5], height=0.5, color=c, edgecolor="white" if r[1] != "control" else c,
             hatch=None if r[1] != "control" else "////", fill=r[1] != "control", lw=0.8)
    if r[1] != "term":
        ax2.plot([r[5], r[5]], [yi - 0.25, yi + 0.25], color="#3A3A3A", lw=1.2, solid_capstyle="butt", zorder=3)
for ax in (ax1, ax2):
    ax.axvline(0, color="#9A9A9A", lw=0.8, ls=(0, (3, 3)), zorder=1)
ax1.set_yticks(y)
ax1.set_yticklabels(labels)
ax1.set_xlim(-0.1, 0.62)
ax2.set_xlim(-0.04, 0.78)
ax1.set_ylim(-0.6, len(rows) - 0.4)
for ax in (ax1, ax2):
    ax.xaxis.set_major_locator(MultipleLocator(0.2))
    ax.xaxis.set_major_formatter(numfmt(1))
ax1.set_xlabel("Drop in corrected alignment, $\\Delta$")
ax2.set_xlabel("Within-format sensitivity, $\\delta$")
ax1.set_title("Only terminology removal markedly\nlowers alignment")
ax2.set_title("Low within-format sensitivity\nunder structural interventions")
t = rows[0]
ax1.annotate(num(t[2], 3), (t[2], y[0]), xytext=(0, 6), textcoords="offset points",
             ha="center", va="bottom", fontsize=7, color=FOCAL)
ax2.text(t[5] + 0.012, y[0], num(t[5], 3), va="center", ha="left", fontsize=7, color=FOCAL)
ax1.legend(handles=[Line2D([], [], marker="o", color=MUTED, ls="none", ms=5),
                    Line2D([], [], color=MUTED, lw=1.2)],
           labels=["Mean of 25\nencoder pairs", "Min\u2013max\nacross pairs"],
           loc="lower right", handlelength=1.4)
letter(ax1, "a", -0.09, 1.13)
letter(ax2, "b", -0.09, 1.13)
fig.savefig(OUT / "fig1_interventions.pdf")
plt.close(fig)

# ---------------------------------------------------------------- Figure 2
D6 = pd.read_csv(A / f"D6_ana_{SIG}.csv")
d6 = D6[D6.kurulum == "ana"].copy()
d6["layer"] = d6.F_katman.astype(str).str.extract(r"(\d+)", expand=False).astype(int)
style = {"qwen25": ("Qwen2.5-1.5B", "#C46A1B", "s"), "qwen25math": ("Qwen2.5-Math-1.5B", "#1F5FA8", "o")}
fig, ax = plt.subplots(figsize=(3.5, 2.7))
for key, (label, c, m) in style.items():
    g = d6[d6.F_model == key].sort_values("layer")
    ax.fill_between(g.layer, g["CKA*_alt"], g["CKA*_ust"], color=c, alpha=0.13, lw=0)
    ax.plot(g.layer, g["CKA*"], color=c, marker=m, ms=4, lw=1.4, label=label)
ax.set_xticks(sorted(d6.layer.unique()))
ax.set_xlabel("Layer")
ax.set_ylabel("Corrected alignment, CKA*")
ax.set_ylim(0.40, 0.70)
ax.yaxis.set_major_locator(MultipleLocator(0.1))
ax.yaxis.set_major_formatter(numfmt(1))
ax.margins(x=0.04)
ax.set_title("In both models, alignment peaks at the last\nlayer; intermediate estimates are less precise")
ax.legend(loc="upper center", handlelength=1.6)
fig.savefig(OUT / "fig2_layers.pdf")
plt.close(fig)
print("written:", OUT / "fig1_interventions.pdf", "and", OUT / "fig2_layers.pdf")
