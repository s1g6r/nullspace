"""Numbers behind the 3D film on the site (film/plate/src/data.json).

Run after 01_build_fields.py, which needs the control-only plates in raw/dmso/.
Writes per-well activity for one real plate (DMSOCP38), the batch-averaged
fields under each control layout, the ring-linear correction, the 105 transfer
pairs and the ring coverage of all 1,872 compound plates.
"""
import csv, json, pickle, sys
sys.path.insert(0, "research")
import numpy as np
from nullspace.artifact import control_layout, fit_positional_correction, spurious_activity

d = pickle.load(open("data/fields.pkl", "rb"))
KINDS = ["jump_cols_2_23", "outer_ring", "single_column", "random", "checkerboard", "ring_stratified"]
grid = {k: np.zeros((16, 24)) for k in KINDS}
linear, layouts, medians = np.zeros((16, 24)), {}, {k: [] for k in KINDS}


def activity(F, mask):
    return np.linalg.norm(F - F[mask].mean(0), axis=1) / np.sqrt(F.shape[1])


n = len(d["fields"])
for f in d["fields"].values():
    ref, F = f["ref"].reset_index(drop=True), f["field"].astype(float)
    for k in KINDS:
        m = control_layout(ref, k)
        g = np.zeros((16, 24)); g[ref.row, ref.col] = activity(F, m)
        grid[k] += g / n
        medians[k].append(np.median(spurious_activity(F, m)))
        layouts[k] = [[int(r), int(c)] for r, c in zip(ref.row[m], ref.col[m])]
    m = control_layout(ref, "jump_cols_2_23")
    g = np.zeros((16, 24)); g[ref.row, ref.col] = activity(fit_positional_correction(F, ref, m, "ring_linear"), m)
    linear += g / n
print({k: round(float(np.mean(v)), 3) for k, v in medians.items()})

p = "DMSOCP38"
Z = d["per_plate"][p][:, [d["feats"][p].index(c) for c in d["common"]]]
plate = np.zeros((16, 24)); plate[d["pos"][p].row, d["pos"][p].col] = np.linalg.norm(Z, axis=1) / np.sqrt(Z.shape[1])

pairs = list(csv.DictReader(open("research/results/cross_source_transfer.csv")))
audit = [r for r in csv.DictReader(open("research/results/jump_layout_audit.csv"))
         if r["ptype"] == "COMPOUND" and int(float(r["n_ctrl"] or 0)) > 0]
flat = lambda g: [round(float(x), 3) for x in g.ravel()]
json.dump({"plate": flat(plate), "jump": flat(grid["jump_cols_2_23"]), "strat": flat(grid["ring_stratified"]),
           "linear": flat(linear), "layJ": layouts["jump_cols_2_23"], "layS": layouts["ring_stratified"], "lays": layouts,
           "pairs": [round(-float(x["pct_removed_naive"]), 1) for x in pairs],
           "pairSame": [int(x["level"] == "same source") for x in pairs],
           "cov": [round(float(r["ring_cov"]), 2) for r in audit]},
          open("film/plate/src/data.json", "w"), separators=(",", ":"))
