"""Does the positional field transfer between laboratories, not just batches?

The first study used eight control-only plates from one source. If the field is
specific to a batch, it should be at least as specific to a site. This extends
the measurement to fifteen control-only plates across three independent JUMP
sources and asks the transfer question at both levels.
"""
import glob, itertools, os, sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "research")
import numpy as np, pandas as pd
from nullspace.design import add_row_col, edge_distance

GROUPS = {"source_3": "raw/dmso/*.parquet",
          "source_5": "raw/dmso5/*.parquet",
          "source_10": "raw/dmso10/*.parquet"}

plates = {}   # plate -> dict(source, field, feats, pos)
for src, pat in GROUPS.items():
    for f in sorted(glob.glob(pat)):
        df = pd.read_parquet(f).rename(columns={"Metadata_Well": "well"})
        name = df.Metadata_Plate.iloc[0]
        df = add_row_col(df)
        if df.row.max() + 1 != 16 or df.col.max() + 1 != 24:
            print(f"  skip {name}: geometry {df.row.max()+1}x{df.col.max()+1}")
            continue
        feats = [c for c in df.columns
                 if not c.startswith("Metadata") and c not in ("well", "row", "col")]
        X = df[feats].to_numpy(float)
        ok = np.isfinite(X).all(0) & (np.nanstd(X, 0) > 0)
        X, fn = X[:, ok], [feats[i] for i, k in enumerate(ok) if k]
        med = np.median(X, 0); mad = np.median(np.abs(X - med), 0) * 1.4826
        mad[mad == 0] = np.nan
        Z = (X - med) / mad
        good = np.isfinite(Z).all(0)
        plates[name] = dict(source=src, Z=Z[:, good].astype(np.float32),
                            feats=[fn[i] for i, k in enumerate(good) if k],
                            pos=df[["well", "row", "col"]].reset_index(drop=True))
print(f"plates loaded: {len(plates)} across {len({v['source'] for v in plates.values()})} sources")
for s in GROUPS:
    print(f"  {s}: {sum(1 for v in plates.values() if v['source']==s)}")

common = set(next(iter(plates.values()))["feats"])
for v in plates.values():
    common &= set(v["feats"])
common = sorted(common)
print(f"features shared by all plates: {len(common)}")

# align every plate to one well order and the common feature set
ref = next(iter(plates.values()))["pos"][["well", "row", "col"]].copy()
F = {}
for name, v in plates.items():
    order = v["pos"].set_index("well").index.get_indexer(ref.well)
    cols = [v["feats"].index(c) for c in common]
    F[name] = v["Z"][:, cols][order].astype(float)
ring = edge_distance(ref, 16, 24)

# ---- artifact magnitude per source -----------------------------------------
print("\n=== ARTIFACT MAGNITUDE BY SOURCE ===")
rows = []
for s in GROUPS:
    names = [n for n in F if plates[n]["source"] == s]
    if not names: continue
    acts, r2s = [], []
    for n in names:
        Z = F[n]
        acts.append(np.median(np.linalg.norm(Z, axis=1) / np.sqrt(Z.shape[1])))
        r = ring - ring.mean()
        beta = (Z * r[:, None]).sum(0) / (r @ r)
        resid = Z - np.outer(r, beta)
        r2s.append(float((1 - resid.var(0) / Z.var(0) > 0.10).mean()))
    rows.append(dict(source=s, plates=len(names),
                     median_activity=float(np.mean(acts)),
                     frac_features_ring_r2_gt10=float(np.mean(r2s))))
print(pd.DataFrame(rows).round(3).to_string(index=False))

# ---- transfer at three levels ----------------------------------------------
print("\n=== FIELD CORRELATION AND TRANSFER, THREE LEVELS ===")
names = list(F)
def level(a, b):
    sa, sb = plates[a]["source"], plates[b]["source"]
    return "same source" if sa == sb else "different source"

recs = []
for a, b in itertools.combinations(names, 2):
    r = float(np.corrcoef(F[a].ravel(), F[b].ravel())[0, 1])
    before = np.median(np.linalg.norm(F[b], axis=1)) / np.sqrt(F[b].shape[1])
    after = np.median(np.linalg.norm(F[b] - F[a], axis=1)) / np.sqrt(F[b].shape[1])
    lam = float((F[a].ravel() @ F[b].ravel()) / (F[a].ravel() @ F[a].ravel()))
    after_opt = np.median(np.linalg.norm(F[b] - lam * F[a], axis=1)) / np.sqrt(F[b].shape[1])
    recs.append(dict(level=level(a, b), r=r,
                     pct_removed_naive=100 * (1 - after / before),
                     pct_removed_optimal=100 * (1 - after_opt / before)))
t = pd.DataFrame(recs)
print(t.groupby("level").agg(
    pairs=("r", "size"), mean_r=("r", "mean"), max_r=("r", "max"),
    mean_pct_removed_naive=("pct_removed_naive", "mean"),
    mean_pct_removed_optimal=("pct_removed_optimal", "mean"),
    pairs_where_naive_helps=("pct_removed_naive", lambda s: int((s > 0).sum()))
).round(3).to_string())
t.to_csv("research/results/cross_source_transfer.csv", index=False)

print(f"\npairs above the 0.5 break-even: {int((t.r > 0.5).sum())} of {len(t)}")
print(f"naive transfer helps in: {int((t.pct_removed_naive > 0).sum())} of {len(t)} pairs")
print(f"best single pair, optimal shrinkage: {t.pct_removed_optimal.max():.1f}% removed")
