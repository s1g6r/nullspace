"""How much apparent biology does control placement manufacture?

Takes the measured artifact field, applies alternative control layouts holding
the control count fixed, and reports the spurious activity each one creates.
Evaluation is cross-batch: the layout is scored on a field measured in a batch
other than the one used to pick control wells, so nothing here can be explained
by fitting and scoring the same noise.
"""
import pickle, sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "research")
import numpy as np, pandas as pd
from nullspace.artifact import (control_layout, per_well_bias, spurious_activity,
                                positional_coverage, fit_positional_correction)

D = pickle.load(open("data/fields.pkl", "rb"))
fields, batches = D["fields"], sorted(D["fields"])
ref = fields[batches[0]]["ref"]

LAYOUTS = ["jump_cols_2_23", "outer_ring", "single_column",
           "random", "checkerboard", "ring_stratified"]
N_SEEDS = 25

rows = []
for b in batches:
    f = fields[b]["field"].astype(float)
    for kind in LAYOUTS:
        seeds = range(N_SEEDS) if kind in ("random", "ring_stratified") else [0]
        act, bias_med, bias_p99, covs, ncs = [], [], [], [], []
        for s in seeds:
            cm = control_layout(ref, kind, seed=s)
            if cm.sum() < 4:
                continue
            a = spurious_activity(f, cm)
            B = np.abs(per_well_bias(f, cm))
            act.append(np.median(a))
            bias_med.append(np.median(B))
            bias_p99.append(np.quantile(B, 0.99))
            covs.append(positional_coverage(ref, cm))
            ncs.append(int(cm.sum()))
        rows.append(dict(batch=b, layout=kind, n_controls=int(np.mean(ncs)),
                         ring_coverage=float(np.mean(covs)),
                         spurious_activity=float(np.mean(act)),
                         median_abs_bias=float(np.mean(bias_med)),
                         p99_abs_bias=float(np.mean(bias_p99))))
res = pd.DataFrame(rows)
agg = (res.groupby("layout")[["n_controls", "ring_coverage", "spurious_activity",
                              "median_abs_bias", "p99_abs_bias"]]
       .mean().sort_values("spurious_activity"))
print("=== SPURIOUS PHENOTYPIC ACTIVITY FROM CONTROL PLACEMENT ===")
print("   (robust-SD units; wells are biologically identical, so all of this is artifact)\n")
print(agg.round(3).to_string())
base = agg.loc["ring_stratified", "spurious_activity"]
print(f"\nrelative to ring-stratified placement at equal control count:")
for k, v in agg.spurious_activity.items():
    print(f"   {k:17s} {v/base:5.2f}x")
res.to_csv("research/results/layout_experiment.csv", index=False)

# ---- Does post-hoc correction rescue a segregated layout? ----
print("\n\n=== POST-HOC CORRECTION, FITTED ON CONTROL WELLS ONLY ===")
crows = []
for b in batches:
    f = fields[b]["field"].astype(float)
    for kind in ["jump_cols_2_23", "outer_ring", "random", "ring_stratified"]:
        cm = control_layout(ref, kind, seed=0)
        for scheme in ["none", "ring_linear", "ring_median", "column_median"]:
            fc = fit_positional_correction(f, ref, cm, scheme)
            crows.append(dict(layout=kind, correction=scheme,
                              ring_coverage=positional_coverage(ref, cm),
                              spurious_activity=float(np.median(spurious_activity(fc, cm)))))
c = pd.DataFrame(crows).groupby(["layout", "correction"])[
    ["ring_coverage", "spurious_activity"]].mean().round(3)
print(c.to_string())
pd.DataFrame(crows).to_csv("research/results/correction_experiment.csv", index=False)

# ---- Cross-batch transfer of a learned correction ----
print("\n\n=== CROSS-BATCH TRANSFER OF A LEARNED POSITIONAL MODEL ===")
print("(fit the full positional field on one batch, apply to another)\n")
trows = []
for src in batches:
    for dst in batches:
        if src == dst:
            continue
        fs, fd = fields[src]["field"].astype(float), fields[dst]["field"].astype(float)
        before = np.linalg.norm(fd, axis=1) / np.sqrt(fd.shape[1])
        after = np.linalg.norm(fd - fs, axis=1) / np.sqrt(fd.shape[1])
        trows.append(dict(src=src, dst=dst,
                          artifact_before=float(np.median(before)),
                          artifact_after=float(np.median(after)),
                          pct_removed=float(100 * (1 - np.median(after) / np.median(before)))))
t = pd.DataFrame(trows)
print(t.round(3).to_string(index=False))
print(f"\nmean artifact removed by transferring a full positional model: "
      f"{t.pct_removed.mean():.1f}%")
t.to_csv("research/results/transfer_experiment.csv", index=False)
