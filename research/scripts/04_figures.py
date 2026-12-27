"""Figures for the write-up.

Every figure is single-hue: ink for data, the limit red reserved for a threshold
or a highlighted case and always carrying a direct label, so identity is never
colour alone. Groups are separated by position, not by hue, which also avoids a
red/green pair that fails deuteranopic separation.
"""
import glob, pickle, sys, warnings, itertools
warnings.filterwarnings("ignore")
sys.path.insert(0, "research")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from nullspace.design import edge_distance

INK, LIMIT, SURF, GRID, FAINT = "#1a1f19", "#b5302a", "#f2f5ee", "#c2d0b8", "#5c6654"
plt.rcParams.update({
    "figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.facecolor": SURF,
    "font.size": 9, "axes.edgecolor": FAINT, "axes.labelcolor": INK,
    "xtick.color": FAINT, "ytick.color": FAINT, "text.color": INK,
    "axes.spines.top": False, "axes.spines.right": False,
    "grid.color": GRID, "grid.linewidth": .6, "figure.dpi": 150,
})
OUT = "research/results/figures"
import os; os.makedirs(OUT, exist_ok=True)

D = pickle.load(open("data/fields.pkl", "rb"))
fields, batches = D["fields"], sorted(D["fields"])
ref = fields[batches[0]]["ref"]
ring = edge_distance(ref, 16, 24)

# ---- Fig 1: artifact magnitude by ring, per plate and averaged -------------
fig, ax = plt.subplots(figsize=(6.4, 3.4))
rings = np.unique(ring)
for b in batches:
    f = fields[b]["field"].astype(float)
    act = [np.median(np.linalg.norm(f[ring == r], axis=1) / np.sqrt(f.shape[1])) for r in rings]
    ax.plot(rings, act, color=INK, alpha=.32, lw=1.2, marker="o", ms=3)
allf = np.mean([fields[b]["field"].astype(float) for b in batches], axis=0)
mean_act = [np.median(np.linalg.norm(allf[ring == r], axis=1) / np.sqrt(allf.shape[1])) for r in rings]
ax.plot(rings, mean_act, color=INK, lw=2.4, marker="o", ms=6, zorder=5)
ax.annotate("mean of three batches", xy=(rings[3], mean_act[3]), xytext=(3.4, mean_act[3] + .22),
            color=INK, fontsize=8.5, arrowprops=dict(arrowstyle="-", color=FAINT, lw=.8))
ax.set_xlabel("ring index   (0 = plate border, 7 = centre)")
ax.set_ylabel("apparent activity (robust SD)")
ax.set_title("Position alone produces phenotype in identical wells", loc="left",
             fontsize=10.5, fontweight="bold", pad=10)
ax.grid(axis="y"); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig(f"{OUT}/fig1_artifact_by_ring.png"); plt.close(fig)

# ---- Fig 2: field similarity, within vs between batch ----------------------
per, feats, pos, BATCH = D["per_plate"], D["feats"], D["pos"], D["batch"]
common = D["common"]
idx = {p: [feats[p].index(c) for c in common] for p in per}
coef = {}
for p in per:
    r = edge_distance(pos[p], 16, 24); rc = r - r.mean()
    Z = per[p][:, idx[p]].astype(float)
    coef[p] = (Z * rc[:, None]).sum(0) / (rc @ rc)
within, between = [], []
for a, b in itertools.combinations(list(per), 2):
    r = float(np.corrcoef(coef[a], coef[b])[0, 1])
    (within if BATCH[a] == BATCH[b] else between).append(r)
fieldcorr = [float(np.corrcoef(fields[a]["field"].ravel(), fields[b]["field"].ravel())[0, 1])
             for a, b in itertools.combinations(batches, 2)]

fig, ax = plt.subplots(figsize=(6.4, 3.4))
rng = np.random.default_rng(3)
for i, (vals, label) in enumerate([(within, "same batch"), (between, "different batch"),
                                   (fieldcorr, "full 2-D field,\ndifferent batch")]):
    x = i + rng.uniform(-.09, .09, len(vals))
    ax.scatter(x, vals, s=34, color=INK, alpha=.72, zorder=3, edgecolor=SURF, linewidth=.8)
    ax.plot([i - .22, i + .22], [np.mean(vals)] * 2, color=INK, lw=2.4, zorder=4)
    ax.text(i, -0.045, label, ha="center", va="top", fontsize=8.6, color=FAINT)
ax.axhline(.5, color=LIMIT, ls=(0, (5, 4)), lw=1.4, zorder=2)
ax.text(2.46, .515, "break-even 0.50", color=LIMIT, fontsize=8.4, ha="right")
ax.text(2.46, .455, "below: subtracting a reference\nfield adds artifact", color=LIMIT,
        fontsize=7.8, ha="right", va="top")
ax.set_xlim(-.5, 2.5); ax.set_ylim(0, .95); ax.set_xticks([])
ax.set_ylabel("correlation of the positional field")
ax.set_title("The artifact does not reproduce across batches", loc="left",
             fontsize=10.5, fontweight="bold", pad=10)
ax.grid(axis="y"); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig(f"{OUT}/fig2_field_similarity.png"); plt.close(fig)

# ---- Fig 3: layout comparison at fixed control count -----------------------
lay = pd.read_csv("research/results/layout_experiment.csv")
agg = lay.groupby("layout")[["spurious_activity", "ring_coverage", "n_controls"]].mean().sort_values("spurious_activity")
names = {"ring_stratified": "ring-stratified", "random": "random", "checkerboard": "checkerboard",
         "jump_cols_2_23": "JUMP (columns 2 and 23)", "single_column": "single column",
         "outer_ring": "outer ring"}
fig, ax = plt.subplots(figsize=(6.4, 3.3))
ys = np.arange(len(agg))[::-1]
cols = [LIMIT if k == "jump_cols_2_23" else INK for k in agg.index]
ax.barh(ys, agg.spurious_activity, color=cols, height=.6)
for y, (k, row) in zip(ys, agg.iterrows()):
    # Control count is shown per bar: three of these layouts share 32 wells, but
    # outer-ring uses 76 and single-column 16, so the comparison is not at a
    # constant n and the figure must not imply that it is.
    ax.text(row.spurious_activity + .012, y,
            f"{row.spurious_activity:.3f}   n={int(row.n_controls)}", va="center",
            fontsize=8.4, color=INK)
    ax.text(-.012, y, names[k], va="center", ha="right", fontsize=8.8,
            color=LIMIT if k == "jump_cols_2_23" else INK,
            fontweight="bold" if k == "jump_cols_2_23" else "normal")
ax.set_yticks([]); ax.set_xlim(0, 1.34)
ax.set_xlabel("spurious phenotypic activity (robust SD)")
ax.set_title("Where the controls sit changes how much phenotype position invents", loc="left",
             fontsize=10.5, fontweight="bold", pad=10)
ax.grid(axis="x"); ax.set_axisbelow(True)
ax.spines["left"].set_visible(False)
fig.subplots_adjust(left=.30); fig.savefig(f"{OUT}/fig3_layouts.png", bbox_inches="tight"); plt.close(fig)

# ---- Fig 4: coverage across the whole JUMP corpus --------------------------
aud = pd.read_csv("research/results/jump_layout_audit.csv")
cp = aud[(aud.ptype == "COMPOUND") & aud.ring_cov.notna()]
fig, ax = plt.subplots(figsize=(6.4, 3.2))
bins = np.linspace(0, 1, 17)
ax.hist(cp.ring_cov, bins=bins, color=INK, edgecolor=SURF, linewidth=1.1)
ax.axvline(.5, color=LIMIT, ls=(0, (5, 4)), lw=1.4)
frac = (cp.ring_cov < .5).mean()
# The mass sits to the LEFT of the limit, so the annotation must sit there too.
ax.text(.47, ax.get_ylim()[1] * .92, f"{100*frac:.0f}% of plates are here", color=LIMIT,
        fontsize=9.0, ha="right", va="top", fontweight="bold")
ax.text(.47, ax.get_ylim()[1] * .80,
        "a positional correction fitted on\nthese controls must extrapolate",
        color=LIMIT, fontsize=7.9, ha="right", va="top")
ax.annotate("", xy=(.30, ax.get_ylim()[1] * .62), xytext=(.47, ax.get_ylim()[1] * .62),
            arrowprops=dict(arrowstyle="->", color=LIMIT, lw=1.1))
ax.set_xlabel("positional coverage of control wells (share of ring range occupied)")
ax.set_ylabel(f"compound plates  (n = {len(cp):,})")
ax.set_title("Nearly every JUMP compound plate confines its controls", loc="left",
             fontsize=10.5, fontweight="bold", pad=10)
ax.grid(axis="y"); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig(f"{OUT}/fig4_coverage_audit.png"); plt.close(fig)

print("within-batch mean r  :", round(float(np.mean(within)), 3), f"(n={len(within)})")
print("between-batch mean r :", round(float(np.mean(between)), 3), f"(n={len(between)})")
print("full-field between   :", round(float(np.mean(fieldcorr)), 3), f"(n={len(fieldcorr)})")
print("plates <0.5 coverage :", f"{100*frac:.1f}%")
for f in sorted(glob.glob(f"{OUT}/*.png")): print("wrote", f)

# ---- Fig 5: transfer across 105 plate pairs, three sources ----------------
cs = pd.read_csv("research/results/cross_source_transfer.csv")
fig, (axA, axB) = plt.subplots(1, 2, figsize=(7.6, 3.4), gridspec_kw={"width_ratios": [1, 1.12]})
rng2 = np.random.default_rng(5)
order = ["same source", "different source"]
for i, lv in enumerate(order):
    v = cs.loc[cs.level == lv, "r"].to_numpy()
    axA.scatter(i + rng2.uniform(-.13, .13, len(v)), v, s=22, color=INK, alpha=.6,
                edgecolor=SURF, linewidth=.6, zorder=3)
    axA.plot([i - .24, i + .24], [v.mean()] * 2, color=INK, lw=2.4, zorder=4)
    axA.text(i, -.055, f"{lv}\nn={len(v)}", ha="center", va="top", fontsize=8.4, color=FAINT)
axA.axhline(.5, color=LIMIT, ls=(0, (5, 4)), lw=1.4)
axA.text(1.46, .52, "break-even 0.50", color=LIMIT, fontsize=8.2, ha="right")
axA.set_xlim(-.55, 1.55); axA.set_ylim(-.05, .62); axA.set_xticks([])
axA.set_ylabel("field correlation between plates")
axA.grid(axis="y"); axA.set_axisbelow(True)
axA.set_title("No pair reaches break-even", loc="left", fontsize=9.6, fontweight="bold", pad=8)

v = cs.pct_removed_naive.to_numpy()
axB.hist(v, bins=22, color=INK, edgecolor=SURF, linewidth=1.0)
axB.axvline(0, color=LIMIT, lw=1.6)
axB.text(2, axB.get_ylim()[1] * .93, "0 of 105 pairs\nfall on this side", color=LIMIT,
         fontsize=8.6, ha="left", va="top", fontweight="bold")
axB.set_xlabel("artifact removed by transferring the field (%)")
axB.set_ylabel("plate pairs")
axB.grid(axis="y"); axB.set_axisbelow(True)
axB.set_title("Every transfer made it worse", loc="left", fontsize=9.6, fontweight="bold", pad=8)
fig.tight_layout(); fig.savefig(f"{OUT}/fig5_cross_source.png"); plt.close(fig)
print("cross-source pairs:", len(cs), "| helping:", int((cs.pct_removed_naive > 0).sum()))
print("wrote", f"{OUT}/fig5_cross_source.png")
