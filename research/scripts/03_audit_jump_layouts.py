"""Positional coverage of control wells across the whole JUMP corpus.

The artifact measurement used eight control-only plates. This asks a different
and much larger question: across every plate in JUMP, how much of the plate's
positional range do its vehicle-control wells actually occupy? Coverage is a
property of the layout alone, so it is computable from metadata for all 2,526
plates without touching a single image.
"""
import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "research")
import numpy as np, pandas as pd
from nullspace.design import add_row_col, edge_distance
from nullspace.contrasts import segregation_index

DMSO = "JCP2022_033924"

w = pd.read_csv("raw/jump_well.csv.gz", dtype={"Metadata_Plate": str})
p = pd.read_csv("raw/jump_plate.csv.gz", dtype=str)
m = w.merge(p, on=["Metadata_Source", "Metadata_Plate"], how="left").rename(columns={
    "Metadata_Well": "well", "Metadata_Plate": "plate", "Metadata_JCP2022": "treatment",
    "Metadata_Source": "source", "Metadata_Batch": "batch", "Metadata_PlateType": "ptype"})
m = add_row_col(m)
print(f"wells {len(m):,}  plates {m.plate.nunique():,}  sources {m.source.nunique()}")

rows = []
for (src, plate), g in m.groupby(["source", "plate"], sort=False):
    ctrl = g.treatment == DMSO
    n_ctrl = int(ctrl.sum())
    if n_ctrl == 0:
        rows.append(dict(source=src, plate=plate, ptype=g.ptype.iloc[0], n_wells=len(g),
                         n_ctrl=0, ring_cov=np.nan, col_cov=np.nan, row_cov=np.nan, seg_col=np.nan))
        continue
    n_rows, n_cols = int(g.row.max()) + 1, int(g.col.max()) + 1
    ring = edge_distance(g, n_rows, n_cols)
    rows.append(dict(
        source=src, plate=plate, ptype=g.ptype.iloc[0], n_wells=len(g), n_ctrl=n_ctrl,
        ring_cov=len(np.unique(ring[ctrl.to_numpy()])) / len(np.unique(ring)),
        col_cov=g.loc[ctrl, "col"].nunique() / g.col.nunique(),
        row_cov=g.loc[ctrl, "row"].nunique() / g.row.nunique(),
        seg_col=segregation_index(g, DMSO, "col"),
    ))
a = pd.DataFrame(rows)
a.to_csv("research/results/jump_layout_audit.csv", index=False)

has = a[a.n_ctrl > 0]
print(f"\nplates with vehicle controls: {len(has):,} of {len(a):,}")
print("\n=== POSITIONAL COVERAGE OF CONTROL WELLS, ALL JUMP PLATES ===")
print(has[["ring_cov", "col_cov", "row_cov", "seg_col"]].describe(
    percentiles=[.05, .25, .5, .75, .95]).round(3).to_string())

print("\n=== by plate type ===")
print(has.groupby("ptype").agg(
    plates=("plate", "size"), median_ctrl=("n_ctrl", "median"),
    median_ring_cov=("ring_cov", "median"), median_col_cov=("col_cov", "median"),
    median_seg=("seg_col", "median")).round(3).to_string())

print("\n=== by source (compound plates only) ===")
cp = has[has.ptype == "COMPOUND"]
print(cp.groupby("source").agg(
    plates=("plate", "size"), median_ctrl=("n_ctrl", "median"),
    median_ring_cov=("ring_cov", "median"), median_col_cov=("col_cov", "median")
).round(3).to_string())

for thr in (0.3, 0.5):
    f = (cp.ring_cov < thr).mean()
    print(f"\ncompound plates with ring coverage below {thr}: {100*f:.1f}%  ({int((cp.ring_cov<thr).sum()):,} plates)")
print(f"compound plates whose controls occupy <= 2 distinct columns: "
      f"{100*(cp.col_cov*cp.n_wells.map(lambda n: 1)).pipe(lambda s: (cp.col_cov<=2/24)).mean():.1f}%")
