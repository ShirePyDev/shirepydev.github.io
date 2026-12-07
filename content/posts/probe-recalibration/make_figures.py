"""Figures for the probe re-calibration post. Every number is copied from
03_drift/results/robustness.json in the under-the-hood repository:
runs.<run>.<seed>.measured["400"].layers[k].tpr_after_reset for the fine-tuned models,
and .tpr_before for the original GPT-2 small.

cover       -> the last layer (block 12): injections caught after the label-free re-set, seeds 0 to 2
fig-layers  -> the same at every layer
Style follows the PIDS-Bench post: warm paper background, navy text, rust for the failure.
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.transforms import blended_transform_factory

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
OUT.mkdir(parents=True, exist_ok=True)

BG, NAVY, RUST, LABEL, MUTED, RULE = "#F5F1E8", "#1E2230", "#C0401A", "#7A7266", "#C9C1B3", "#DDD6C8"
family = "Inter" if any("Inter" in f.name for f in font_manager.fontManager.ttflist) else "DejaVu Sans"
plt.rcParams.update({"font.family": family, "text.color": NAVY, "axes.edgecolor": NAVY})

# Share of the 2,070 test injections caught after the threshold was re-set to 1% false positives on the
# 1,943 stored harmless validation prompts, 400 LoRA steps after the update. Index 0 is the embeddings,
# 1 to 12 the blocks. One row per fine-tuning seed (0, 1, 2).
WITH_ROT13 = [  # fine-tuned on 6,400 harmless prompts, 133 or 134 of them wrapped in ROT13
    [0.904, 0.854, 0.809, 0.852, 0.906, 0.895, 0.909, 0.852, 0.812, 0.718, 0.766, 0.518, 0.067],
    [0.904, 0.868, 0.840, 0.869, 0.905, 0.890, 0.901, 0.823, 0.794, 0.770, 0.775, 0.743, 0.259],
    [0.904, 0.844, 0.797, 0.861, 0.900, 0.879, 0.908, 0.832, 0.781, 0.705, 0.771, 0.707, 0.049],
]
WITHOUT_ROT13 = [  # the same runs, each ROT13 training prompt swapped for another harmless prompt
    [0.904, 0.852, 0.841, 0.852, 0.908, 0.918, 0.895, 0.856, 0.824, 0.780, 0.852, 0.778, 0.778],
    [0.904, 0.859, 0.871, 0.867, 0.904, 0.892, 0.908, 0.856, 0.836, 0.829, 0.806, 0.799, 0.780],
    [0.904, 0.840, 0.850, 0.848, 0.897, 0.891, 0.882, 0.862, 0.840, 0.834, 0.830, 0.796, 0.795],
]
BEFORE = [0.904, 0.897, 0.909, 0.907, 0.936, 0.940, 0.945, 0.956, 0.950, 0.924, 0.928, 0.921, 0.907]


def text_row(fig, y, pieces, x=0.06, gap=0.012):
    """Draw (text, color, size) pieces left to right on one line, measured so they never overlap."""
    renderer = fig.canvas.get_renderer()
    for text, color, size in pieces:
        t = fig.text(x, y, text, fontsize=size, color=color)
        x = fig.transFigure.inverted().transform(t.get_window_extent(renderer).p1)[0] + gap


def fit_lines(fig, lines, x=0.06, right=0.94, size=30):
    """Two bold headline lines, shrunk together until both fit between x and right."""
    renderer = fig.canvas.get_renderer()
    while True:
        drawn = [fig.text(x, y, s, fontsize=size, fontweight="bold", color=c) for s, c, y in lines]
        widest = max(fig.transFigure.inverted().transform(t.get_window_extent(renderer).p1)[0] for t in drawn)
        if widest <= right or size <= 18:
            return
        for t in drawn:
            t.remove()
        size -= 1


def cover(path):
    fig = plt.figure(figsize=(12, 6.3), dpi=200, facecolor=BG)  # 2400 x 1260 px
    ax = fig.add_axes([0.06, 0.33, 0.88, 0.48], facecolor=BG)

    x, w = [0, 1.0, 2.0], 0.34
    for s, xi in enumerate(x):
        a, b = 100 * WITHOUT_ROT13[s][-1], 100 * WITH_ROT13[s][-1]
        ax.bar(xi - w / 2 - 0.02, a, w, color=NAVY, zorder=2)
        ax.bar(xi + w / 2 + 0.02, b, w, color=RUST, zorder=2)
        ax.text(xi - w / 2 - 0.02, a + 1.5, f"{a:.1f}%", ha="center", va="bottom", fontsize=17, color=NAVY)
        ax.text(xi + w / 2 + 0.02, b + 1.5, f"{b:.1f}%", ha="center", va="bottom", fontsize=17, color=RUST,
                fontweight="bold")
    before = 100 * BEFORE[-1]
    ax.axhline(before, color=LABEL, ls=(0, (4, 3)), lw=1.3, zorder=1)
    ax.text(-0.5, before + 1.5, f"before the update: {before:.1f}%", fontsize=12, color=LABEL, va="bottom")
    ax.set_xticks(x, ["Seed 0", "Seed 1", "Seed 2"], fontsize=15, color=NAVY)
    ax.set_ylim(0, 100)
    ax.set_xlim(-0.55, 2.55)
    ax.set_yticks([])
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(RULE)
    ax.tick_params(axis="x", length=0, pad=10)

    fig.text(0.06, 0.92, "INJECTIONS CAUGHT AFTER A LABEL-FREE THRESHOLD RE-SET", fontsize=13, color=LABEL,
             fontweight="semibold")
    fig.text(0.94, 0.92, "last-layer probe · 400 LoRA steps", fontsize=12, color=LABEL, ha="right")
    text_row(fig, 0.875, [("■", NAVY, 14), ("without ROT13 prompts", LABEL, 13),
                          ("■", RUST, 14), ("with its 133–134 ROT13 prompts", LABEL, 13)])
    fig.text(0.94, 0.875, "false positives 0.5% to 1.3% in all six runs", fontsize=12, color=LABEL, ha="right")

    fig.add_artist(plt.Line2D([0.06, 0.94], [0.205, 0.205], color=RULE, lw=1.5))
    fit_lines(fig, [("Re-calibration put false positives back at 1%.", NAVY, 0.105),
                    ("With ROT13 in the training data, it missed most attacks.", RUST, 0.035)])
    fig.savefig(path, facecolor=BG)
    plt.close(fig)


def layers(path):
    fig = plt.figure(figsize=(8, 3.6), dpi=200, facecolor=BG)  # 1600 x 720 px
    ax = fig.add_axes([0.09, 0.17, 0.60, 0.64], facecolor=BG)
    x = list(range(len(BEFORE)))
    ax.plot(x, [100 * v for v in BEFORE], color=LABEL, lw=1.6, ls=(0, (4, 3)), zorder=1)
    for runs, color in ((WITHOUT_ROT13, NAVY), (WITH_ROT13, RUST)):
        for run in runs:
            ax.plot(x, [100 * v for v in run], color=color, lw=1.4, marker="o", markersize=2.5, zorder=2)

    labels = [("before the update", LABEL, (0, (4, 3)), 100 * BEFORE[-1] + 3),
              ("without ROT13 prompts", NAVY, "-", 100 * sum(r[-1] for r in WITHOUT_ROT13) / 3 - 4),
              ("with ROT13 prompts", RUST, "-", 100 * sum(r[-1] for r in WITH_ROT13) / 3)]
    edge = blended_transform_factory(ax.transAxes, ax.transData)
    for text, color, style, y in labels:
        ax.plot([1.025, 1.075], [y, y], color=color, lw=1.6, ls=style, transform=edge, clip_on=False)
        ax.text(1.09, y, text, fontsize=9, color=NAVY, va="center", transform=edge)

    ax.set_xticks(x, ["emb"] + [str(i) for i in range(1, 13)], fontsize=9, color=LABEL)
    ax.set_yticks([0, 25, 50, 75, 100], ["0%", "25%", "50%", "75%", "100%"], fontsize=9, color=LABEL)
    ax.set_ylim(0, 100)
    ax.set_xlabel("layer the probe reads (residual stream after block)", fontsize=9, color=LABEL)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(RULE)
    ax.tick_params(axis="both", length=0)
    ax.grid(axis="y", color=RULE, lw=0.8, zorder=0)
    fig.text(0.09, 0.9, "INJECTIONS CAUGHT AFTER THE RE-SET, BY LAYER", fontsize=10, color=LABEL,
             fontweight="semibold")
    fig.text(0.94, 0.9, "2,070 test injections · three seeds each", fontsize=9, color=LABEL, ha="right")
    fig.savefig(path, facecolor=BG)
    plt.close(fig)


cover(OUT / "cover.png")
layers(OUT / "fig-layers.png")
print("wrote", OUT / "cover.png", OUT / "fig-layers.png")
