"""Figures for the probe re-calibration post. Every number is copied from
03_drift/results/robustness.json in the under-the-hood repository:
runs.<run>.<seed>.measured["400"].layers[k].tpr_after_reset for the fine-tuned models,
and .tpr_before for the original GPT-2 small.

fig-layers  -> injections caught after the label-free re-set, at every layer, seeds 0 to 2
(cover.png is a designed graphic, not drawn here; its numbers come from the same file.)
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


layers(OUT / "fig-layers.png")
print("wrote", OUT / "fig-layers.png")
