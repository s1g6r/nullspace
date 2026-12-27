"""Vectorised per-plate auditing.

contrast_report walks one contrast at a time, which is clear but far too slow
for thousands of plates with hundreds of perturbations each. The algebra
parallelises cleanly: build the basis of the nuisance space once per plate,
then project every contrast against it in a single matrix product.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .design import encode_nuisance, encode_treatment
from .identifiability import _orthonormal_basis, RANK_TOL


def alias_vs_reference(
    wells: pd.DataFrame,
    reference: str,
    treatment: str = "treatment",
    nuisance=("row", "col"),
    include_edge: bool = False,
    min_ref_wells: int = 2,
) -> pd.DataFrame:
    """Alias fraction of every level against `reference`, all at once.

    Returns one row per treatment level with its alias fraction, variance
    inflation and well count. Levels with no wells, and plates whose reference
    is too thin to support a comparison, are reported rather than dropped.
    """
    X, xn = encode_treatment(wells, treatment)
    Z, _ = encode_nuisance(wells, nuisance, include_edge)
    if reference not in xn:
        return pd.DataFrame()
    counts = wells[treatment].value_counts()
    if int(counts.get(reference, 0)) < min_ref_wells:
        return pd.DataFrame()

    ridx = xn.index(reference)
    others = [i for i in range(len(xn)) if i != ridx]
    if not others:
        return pd.DataFrame()

    # V[:, k] is the contrast "level others[k] minus reference".
    V = np.zeros((len(xn), len(others)))
    V[others, np.arange(len(others))] = 1.0
    V[ridx, :] = -1.0

    XV = X @ V                                   # n_wells x n_contrasts
    denom = np.einsum("ij,ij->j", XV, XV)
    Q = _orthonormal_basis(Z)
    if Q.shape[1] == 0:
        alias = np.zeros(len(others))
    else:
        P = Q.T @ XV
        num = np.einsum("ij,ij->j", P, P)
        with np.errstate(divide="ignore", invalid="ignore"):
            alias = np.where(denom > RANK_TOL, num / np.maximum(denom, RANK_TOL), 1.0)
    alias = np.clip(alias, 0.0, 1.0)

    names = [xn[i] for i in others]
    n_w = np.array([int(counts.get(nm, 0)) for nm in names], dtype=float)
    return pd.DataFrame(
        {
            "treatment": names,
            "alias_fraction": alias,
            "variance_inflation": np.where(alias >= 1.0, np.inf, 1.0 / (1.0 - alias)),
            "n_wells": n_w.astype(int),
            "effective_n": n_w * (1.0 - alias),
        }
    )


def audit_plates(
    wells: pd.DataFrame,
    reference: str,
    plate_col: str = "plate",
    nuisance=("row", "col"),
    include_edge: bool = False,
    plates: list | None = None,
) -> pd.DataFrame:
    """Run alias_vs_reference per plate and stack the results."""
    frames = []
    ids = plates if plates is not None else wells[plate_col].unique()
    for pid in ids:
        sub = wells[wells[plate_col] == pid]
        r = alias_vs_reference(sub, reference, nuisance=nuisance,
                               include_edge=include_edge)
        if len(r):
            r.insert(0, plate_col, pid)
            frames.append(r)
    if not frames:
        return pd.DataFrame()
    return pd.concat(frames, ignore_index=True)


def summarise(df: pd.DataFrame, by: str | list[str] | None = None) -> pd.DataFrame:
    """Headline numbers: how aliased, and how much of it is beyond saving."""
    def _agg(g):
        return pd.Series(
            {
                "n_contrasts": len(g),
                "median_alias": g.alias_fraction.median(),
                "mean_alias": g.alias_fraction.mean(),
                "p90_alias": g.alias_fraction.quantile(0.90),
                "frac_severe_ge50": (g.alias_fraction >= 0.5).mean(),
                "frac_unidentifiable": (g.alias_fraction >= 0.999).mean(),
                "median_vif": g.variance_inflation.replace(np.inf, np.nan).median(),
            }
        )
    if by is None:
        return _agg(df).to_frame("value").T
    return df.groupby(by, group_keys=False).apply(_agg, include_groups=False).reset_index()
