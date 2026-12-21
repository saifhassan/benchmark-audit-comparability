"""Schematic method figures. No measured numbers appear in these figures."""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
matplotlib.rcParams.update({"pdf.fonttype": 42, "font.size": 7, "font.family": "DejaVu Sans"})
INK, MUTED, BLUE, ORANGE, GREY = "#1a1a1a", "#666666", "#2f6fb0", "#d9822b", "#c9c9c9"
out = sys.argv[1]

def box(ax, x, y, w, h, text, fc="white", ec=INK, fs=7, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.04",
                                fc=fc, ec=ec, lw=0.8))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            color=INK, fontweight="bold" if bold else "normal")

def arrow(ax, x1, y1, x2, y2):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", lw=0.8, color=INK, shrinkA=0, shrinkB=0))

# ---- Fig 1: teaser (double column, 7 in) ----
fig, ax = plt.subplots(figsize=(7.0, 2.3))
ax.set_xlim(0, 14); ax.set_ylim(0, 4.6); ax.axis("off")
# benchmark grid: 6 x 10 items, some defective (illustrative)
import random
random.seed(3)
cells = [(i, j) for i in range(10) for j in range(5)]
defect = set(random.sample(cells, 12))
failed = set(random.sample(sorted(defect), 9)) | set(random.sample([c for c in cells if c not in defect], 4))
flagged = set(random.sample(sorted(defect), 5)) | set(random.sample([c for c in cells if c not in defect], 2))
def grid(x0, y0, inspected, title, sub):
    for (i, j) in cells:
        insp = (i, j) in inspected
        fc = ORANGE if ((i, j) in defect and insp) else (BLUE if insp else "white")
        ax.add_patch(Rectangle((x0 + i * 0.26, y0 + j * 0.26), 0.22, 0.22, fc=fc,
                               ec=INK if insp else GREY, lw=0.4))
    ax.text(x0 + 1.3, y0 + 1.72, title, ha="center", va="bottom", fontsize=7, fontweight="bold")
    ax.text(x0 + 1.3, y0 + 1.42, sub, ha="center", va="bottom", fontsize=6, color=MUTED)
ax.text(0.1, 4.35, "One benchmark, three audit designs", fontsize=8, fontweight="bold", va="center")
grid(0.3, 1.2, set(cells), "A  Judge every item", "rate = defective / all")
grid(3.9, 1.2, flagged, "B  Check flagged items", "rate = confirmed / all")
grid(7.5, 1.2, failed, "C  Check failed items", "rate = defective / failed")
# bars
bx = 11.4
ax.text(bx + 0.9, 3.35, "Reported 'defect rate'", ha="center", fontsize=7, fontweight="bold")
for k, (lab, h) in enumerate([("B", 0.35), ("A", 0.95), ("C", 1.75)]):
    ax.add_patch(Rectangle((bx + k * 0.65, 1.2), 0.45, h, fc=GREY, ec=INK, lw=0.6))
    ax.text(bx + k * 0.65 + 0.225, 1.05, lab, ha="center", va="top", fontsize=7)
ax.plot([bx - 0.15, bx + 1.95], [1.2, 1.2], color=INK, lw=0.8)
ax.text(bx + 0.9, 0.55, "bar heights illustrative", ha="center", fontsize=6, color=MUTED, style="italic")
# legend
ax.add_patch(Rectangle((0.3, 0.35), 0.22, 0.22, fc=ORANGE, ec=INK, lw=0.4)); ax.text(0.62, 0.46, "inspected, judged defective", fontsize=6, va="center")
ax.add_patch(Rectangle((4.3, 0.35), 0.22, 0.22, fc=BLUE, ec=INK, lw=0.4)); ax.text(4.62, 0.46, "inspected, judged sound", fontsize=6, va="center")
ax.add_patch(Rectangle((7.9, 0.35), 0.22, 0.22, fc="white", ec=GREY, lw=0.4)); ax.text(8.22, 0.46, "not inspected", fontsize=6, va="center")
fig.savefig(f"{out}/fig1_teaser.pdf", bbox_inches="tight"); fig.savefig(f"{out}/fig1_teaser.png", dpi=200, bbox_inches="tight"); plt.close(fig)

# ---- Fig 2: overview (double column) ----
fig, ax = plt.subplots(figsize=(7.0, 2.7))
ax.set_xlim(0, 14); ax.set_ylim(0, 5.4); ax.axis("off")
stages = ["1  Search\npublished audits\n(written protocol)",
          "2  Screen\ninclusion rules,\ndecisions logged",
          "3  Extract\nexamined, defective,\nselection, judge, unit",
          "4  Code design\nA to F",
          "Dataset\n(one row per\naudit result)"]
w, gap = 2.5, 0.3
for i, text in enumerate(stages):
    x = 0.1 + i * (w + gap)
    box(ax, x, 3.5, w, 1.5, text, fs=6, fc="#eef3f9" if i == 4 else "white", bold=(i == 4))
    if i < 4:
        arrow(ax, x + w, 4.25, x + w + gap, 4.25)
an = ["EXP-01/02/07\nRate by design;\nvariance explained",
      "EXP-03/06\nSame benchmark,\ntwo audits",
      "EXP-04\nAutomated vs\nhuman audits",
      "EXP-05\nWhat audits\nreport"]
xd = 0.1 + 4 * (w + gap) + w / 2
ax.plot([xd, xd], [3.5, 2.85], color=INK, lw=0.8)
ax.plot([1.6, xd], [2.85, 2.85], color=INK, lw=0.8)
for i, text in enumerate(an):
    x = 0.1 + i * 3.5
    box(ax, x, 1.0, 3.0, 1.3, text, fs=6)
    arrow(ax, x + 1.5, 2.85, x + 1.5, 2.3)
ax.text(0.1, 0.55, "Controls: second extraction pass; cluster bootstrap and leave-one-out over sources;", fontsize=6, color=MUTED)
ax.text(0.1, 0.2, "runs without derived or second-hand rows; designs never pooled together.", fontsize=6, color=MUTED)
fig.savefig(f"{out}/fig2_overview.pdf", bbox_inches="tight"); fig.savefig(f"{out}/fig2_overview.png", dpi=200, bbox_inches="tight"); plt.close(fig)
print("figures written")
