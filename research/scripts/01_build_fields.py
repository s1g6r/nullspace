"""Measure the positional artifact field from DMSO-only JUMP plates.

Every well on these plates holds the same vehicle control, so structure that
survives per-plate robust standardisation is apparatus, not biology. Plates are
averaged within batch to suppress well-level noise before the field is used.
"""
import glob, pickle, sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "research")
import numpy as np, pandas as pd
from nullspace.design import add_row_col

BATCH = {"DMSOC16": "CP_25", "DMSOC17": "CP_25", "DMSOC18": "CP_25",
         "DMSOCP34": "CP59", "DMSOCP35": "CP59", "DMSOCP36": "CP59",
         "DMSOCP38": "CP60", "DMSOCP39": "CP60"}

per_plate, feats_by_plate, pos = {}, {}, {}
for f in sorted(glob.glob("raw/dmso/*.parquet")):
    df = pd.read_parquet(f).rename(columns={"Metadata_Well": "well"})
    plate = df.Metadata_Plate.iloc[0]
    df = add_row_col(df)
    feats = [c for c in df.columns
             if not c.startswith("Metadata") and c not in ("well", "row", "col")]
    X = df[feats].to_numpy(float)
    ok = np.isfinite(X).all(0) & (np.nanstd(X, 0) > 0)
    X, fn = X[:, ok], [feats[i] for i, k in enumerate(ok) if k]
    med = np.median(X, 0)
    mad = np.median(np.abs(X - med), 0) * 1.4826
    mad[mad == 0] = np.nan
    Z = (X - med) / mad
    good = np.isfinite(Z).all(0)
    per_plate[plate] = Z[:, good].astype(np.float32)
    feats_by_plate[plate] = [fn[i] for i, k in enumerate(good) if k]
    pos[plate] = df[["well", "row", "col"]].reset_index(drop=True)
    print(f"{plate}: {per_plate[plate].shape[0]} wells, {per_plate[plate].shape[1]} features")

common = set(feats_by_plate[next(iter(feats_by_plate))])
for p in feats_by_plate:
    common &= set(feats_by_plate[p])
common = sorted(common)
print("common features:", len(common))

fields = {}
for b in sorted(set(BATCH.values())):
    ps = [p for p in per_plate if BATCH[p] == b]
    ref = pos[ps[0]][["well", "row", "col"]].copy()
    mats = []
    for p in ps:
        order = pos[p].set_index("well").index.get_indexer(ref.well)
        cols = [feats_by_plate[p].index(c) for c in common]
        mats.append(per_plate[p][:, cols][order])
    fields[b] = {"ref": ref, "field": np.mean(mats, 0).astype(np.float32),
                 "plates": ps}
    print(f"batch {b}: averaged {len(ps)} plates")

pickle.dump({"fields": fields, "common": common, "batch": BATCH,
             "per_plate": per_plate, "feats": feats_by_plate, "pos": pos},
            open("data/fields.pkl", "wb"))
print("wrote data/fields.pkl")
