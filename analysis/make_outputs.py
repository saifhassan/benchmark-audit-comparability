"""LaTeX tables and figures 3 and 4, built from the outputs of analyze.py.

Usage: python analysis/make_outputs.py [data/audits.csv] [results]
"""
import sys, numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
csv_path = sys.argv[1] if len(sys.argv) > 1 else "data/audits.csv"
run = an = sys.argv[2] if len(sys.argv) > 2 else "results"
matplotlib.rcParams.update({"pdf.fonttype": 42, "font.size": 7, "font.family": "DejaVu Sans", "axes.linewidth": 0.6})
INK, MUTED, GRID = "#1a1a1a", "#666666", "#dddddd"
COL = {"A": "#2a78d6", "B": "#eb6834", "C": "#1baf7a", "F": "#eda100", "D": "#888888"}
MK = {"A": "o", "B": "s", "C": "^", "F": "D", "D": "X"}
NAME = {"B": "B  Flagged items only\n(lower bound)", "F": "F  Automated auditor", "A": "A  Every examined item\njudged", "C": "C  Model-failed items\nonly"}
df = pd.read_csv(csv_path, keep_default_na=False); df["rate"] = df.k_defective/df.n_examined
e1 = pd.read_csv(f"{run}/pooled_by_design.csv").set_index("design")
pairs = pd.read_csv(f"{run}/pairs.csv", keep_default_na=False)
pct = lambda x: f"{100*x:.1f}"

# ---- Figure: rates by design ----
fig, ax = plt.subplots(figsize=(3.35, 2.6))
order = ["B", "F", "A", "C"]; rng = np.random.default_rng(1)
for i, g in enumerate(order):
    d = df[df.design == g]; y = i + rng.uniform(-0.22, 0.22, len(d))
    ax.scatter(100*d.rate, y, s=14, marker=MK[g], facecolor=COL[g], edgecolor="white", linewidth=0.4, alpha=0.9, zorder=3)
    r = e1.loc[g]
    ax.plot([100*r.lo, 100*r.hi], [i+0.36, i+0.36], color=INK, lw=1.2, zorder=4)
    ax.scatter([100*r.pooled], [i+0.36], marker="|", s=60, color=INK, zorder=5, linewidth=1.4)
    ax.text(106, i+0.36, f"{100*r.pooled:.0f}%", va="center", ha="left", fontsize=6.5, color=INK, clip_on=False)
ax.set_yticks(range(4)); ax.set_yticklabels([NAME[g] for g in order], fontsize=6.5)
ax.set_xlim(-2, 103); ax.set_ylim(-0.5, 3.75); ax.set_xticks([0,20,40,60,80,100]); ax.set_xlabel("Reported defect rate (%)")
ax.xaxis.grid(True, color=GRID, lw=0.5); ax.set_axisbelow(True)
for s in ["top", "right", "left"]: ax.spines[s].set_visible(False)
ax.tick_params(axis="y", length=0)
ax.text(106, 3.95, "pooled", ha="left", va="bottom", fontsize=6, color=MUTED, clip_on=False)
fig.savefig(f"{an}/figures/fig3_rates_by_design.pdf", bbox_inches="tight"); fig.savefig(f"{an}/figures/fig3_rates_by_design.png", dpi=220, bbox_inches="tight"); plt.close(fig)

# ---- Figure: same benchmark, several audits ----
g = df[df.benchmark_key != ""].copy()
keys = ["MMLU HS Math", "CoNLL-2003 test", "ImageNet val", "GSM8K", "MedQA test", "BIRD Mini-Dev", "CritPt v1", "Humanity's Last Exam",
        "BFCL v4", "SWE-Bench Pro (public)", "SWE-bench Verified", "OSWorld", "Terminal-Bench"]
fig, ax = plt.subplots(figsize=(7.0, 3.1))
for i, k in enumerate(keys):
    d = g[g.benchmark_key == k]
    ax.plot([100*d.rate.min(), 100*d.rate.max()], [i, i], color="#bbbbbb", lw=1.0, zorder=1)
    for _, r in d.iterrows():
        sec = False
        ax.scatter(100*r.rate, i, s=30, marker=MK[r.design], facecolor="white" if sec else COL[r.design],
                   edgecolor=COL[r.design] if sec else "white", linewidth=1.0 if sec else 0.5, zorder=3)
    note = {"OSWorld": "different versions", "Terminal-Bench": "different versions", "BFCL v4": "different units",
            "CoNLL-2003 test": "different units", "ImageNet val": "one source, two designs"}.get(k, "")
    ax.text(101.5, i, f"{d.rate.max()/d.rate.min():.1f}x" + (f"  ({note})" if note else ""), va="center", fontsize=6, color=MUTED)
ax.set_yticks(range(len(keys))); ax.set_yticklabels(keys, fontsize=6.5); ax.invert_yaxis()
ax.set_xlim(-2, 100); ax.set_xlabel("Reported defect rate (%)")
ax.xaxis.grid(True, color=GRID, lw=0.5); ax.set_axisbelow(True)
for s in ["top", "right", "left"]: ax.spines[s].set_visible(False)
ax.tick_params(axis="y", length=0)
h = [Line2D([], [], marker=MK[c], color="none", markerfacecolor=COL[c], markeredgecolor="white", markersize=5.5, label=l)
     for c, l in [("A", "A every examined item judged"), ("B", "B flagged items only"), ("C", "C failed items only"), ("F", "F automated auditor"), ("D", "D selection not stated")]]
ax.legend(handles=h, loc="upper center", bbox_to_anchor=(0.5, 1.16), ncol=5, frameon=False, fontsize=6, handletextpad=0.2, columnspacing=1.0)
ax.text(101.5, -0.9, "highest / lowest", fontsize=6, color=MUTED, va="center")
fig.savefig(f"{an}/figures/fig4_same_benchmark.pdf", bbox_inches="tight"); fig.savefig(f"{an}/figures/fig4_same_benchmark.png", dpi=220, bbox_inches="tight"); plt.close(fig)

# ---- Tables ----
lab = {"B": "B: flagged items only (lower bound)", "F": "F: automated auditor", "A": "A: every examined item judged",
       "C": "C: model-failed items only", "D": "D: selection not stated", "E": "E: precision among flagged items"}
L = ["\\begin{tabular}{@{}lrrrrr@{}}", "\\toprule", "Audit design & Rows & Sources & Pooled rate (95\\% CI) & Range & $I^2$ \\\\", "\\midrule"]
for d in ["B", "F", "A", "C", "D", "E"]:
    r = e1.loc[d]
    L.append(f"{lab[d]} & {int(r['rows'])} & {int(r['sources'])} & {pct(r.pooled)} ({pct(r.lo)}--{pct(r.hi)}) & {pct(r.min_rate)}--{pct(r.max_rate)} & {r.I2:.0f} \\\\")
    if d == "C": L.append("\\midrule")
L += ["\\bottomrule", "\\end{tabular}"]
open(f"{an}/tables/tab_pooled.tex", "w").write("\n".join(L) + "\n")

hp = pairs[(~pairs.exclusion.str.contains("same source")) & (~pairs.involves_automated)].sort_values(["same_design", "ratio"], ascending=[False, True])
L = ["\\begin{tabular}{@{}llrrrl@{}}", "\\toprule", "Benchmark & Designs & Rate 1 & Rate 2 & Ratio & Caveat \\\\", "\\midrule"]
for _, r in hp.iterrows():
    cav = r.exclusion if r.exclusion else "--"
    L.append(f"{r.benchmark.replace('&','and')} & {r.design1}/{r.design2} & {pct(r.rate1)} ({r.k1}/{r.n1}) & {pct(r.rate2)} ({r.k2}/{r.n2}) & {r.ratio:.2f} & {cav} \\\\")
L += ["\\bottomrule", "\\end{tabular}"]
open(f"{an}/tables/tab_pairs.tex", "w").write("\n".join(L) + "\n")

au = pd.read_csv(f"{run}/auto_vs_human.csv", keep_default_na=False)
L = ["\\begin{tabular}{@{}lllrrrl@{}}", "\\toprule", "Benchmark & Auditor & Human design & Human & Automated & Auto/human & Caveat \\\\", "\\midrule"]
for _, r in au.iterrows():
    hr, ar = (r.rate2, r.rate1) if r.design1 == "F" else (r.rate1, r.rate2)
    L.append(f"{r.benchmark} & {r.auditor} & {r.human_design} & {pct(hr)} & {pct(ar)} & {r.auto_over_human:.2f} & {r.exclusion if r.exclusion else '--'} \\\\")
L += ["\\bottomrule", "\\end{tabular}"]
open(f"{an}/tables/tab_auto.tex", "w").write("\n".join(L) + "\n")

s = pd.read_csv(f"{run}/sensitivity.csv")
L = ["\\begin{tabular}{@{}lrrrrr@{}}", "\\toprule", "Run & B & F & A & C & Explained \\\\", "\\midrule"]
for _, r in s.iterrows():
    L.append(f"{r['run']} & {pct(r.pooled_B)} & {pct(r.pooled_F)} & {pct(r.pooled_A)} & {pct(r.pooled_C)} & {100*r.explained:.0f}\\% \\\\")
L += ["\\bottomrule", "\\end{tabular}"]
open(f"{an}/tables/tab_sensitivity.tex", "w").write("\n".join(L) + "\n")

c6 = pd.read_csv(f"{run}/within_audit_contrasts.csv")
L = ["\\begin{tabular}{@{}lrrr@{}}", "\\toprule", "Contrast within one audit & Higher & Lower & Ratio \\\\", "\\midrule"]
for _, r in c6.iterrows():
    L.append(f"{r.contrast} & {pct(r.rate_high)} & {pct(r.rate_low)} & {r.ratio:.2f} \\\\")
L += ["\\bottomrule", "\\end{tabular}"]
open(f"{an}/tables/tab_within.tex", "w").write("\n".join(L) + "\n")

# ---- Dataset table ----
num = lambda x: f"{int(x):,}".replace(",", "{,}")
L = ["\\begin{longtable}{@{}llrrrll@{}}", "\\toprule", "Row & Benchmark & Examined & Defective & Rate (\\%) & Design & Source \\\\", "\\midrule", "\\endhead"]
for _, r in df.iterrows():
    k = num(r.k_defective) + ("$^{d}$" if r.count_derived == "yes" else "")
    des = r.design + ("$^{*}$" if r.design != r.design_second else "")
    L.append(f"{r.row_id} & {r.benchmark.replace('&', chr(92)+'&')} & {num(r.n_examined)} & {k} & {100*r.k_defective/r.n_examined:.1f} & {des} & \\cite{{{r.citation_key}}} \\\\")
L += ["\\bottomrule", "\\end{longtable}"]
open(f"{an}/tables/tab_dataset.tex", "w").write("\n".join(L) + "\n")
print("tables and figures written")
