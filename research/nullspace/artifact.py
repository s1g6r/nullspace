"""Measuring positional artifact and the bias control placement induces.

The estimand. Under an additive model y_i = beta_i + a(pos_i) + eps_i, a screen
reports the control-referenced score

    s_i = y_i - mean_{c in C} y_c

whose expectation is beta_i + ( a(pos_i) - abar_C ). The bracketed term is the
bias, and it is a property of *which* wells were compared, not of how many, so
it does not shrink with replication.

An earlier version of this analysis summarised bias as
|mean_i a(pos_i) - abar_C|, averaging over treatment wells before taking the
absolute value. That reports only the plate-wide offset and cancels the
per-well variation, which is precisely the part that moves individual
compounds across a hit threshold. Everything here keeps the per-well structure.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .design import edge_distance


def per_well_bias(field: np.ndarray, control_mask: np.ndarray) -> np.ndarray:
    """Bias matrix (n_treatment_wells x n_features) for a given control set."""
    abar = field[control_mask].mean(axis=0)
    return field[~control_mask] - abar


def spurious_activity(field: np.ndarray, control_mask: np.ndarray,
                      normalise: bool = True) -> np.ndarray:
    """Per-well apparent phenotypic activity caused by position alone.

    Image-based screens call a well active by how far its profile sits from the
    control centroid. Feeding this function a field measured on biologically
    identical wells gives the distance that geometry alone manufactures, which
    is the part of apparent activity that is not biology.
    """
    B = per_well_bias(field, control_mask)
    d = np.linalg.norm(B, axis=1)
    return d / np.sqrt(B.shape[1]) if normalise else d


def control_layout(ref: pd.DataFrame, kind: str, n_ctrl: int = 32,
                   n_rows: int = 16, n_cols: int = 24,
                   seed: int = 0) -> np.ndarray:
    """Boolean mask over wells marking which are controls."""
    rng = np.random.default_rng(seed)
    ring = edge_distance(ref, n_rows, n_cols)
    m = np.zeros(len(ref), bool)
    if kind == "jump_cols_2_23":
        return ref.col.isin([1, n_cols - 2]).to_numpy()
    if kind == "outer_ring":
        return ring == 0
    if kind == "single_column":
        return (ref.col.to_numpy() == 1)
    if kind == "random":
        m[rng.choice(len(ref), n_ctrl, replace=False)] = True
        return m
    if kind == "ring_stratified":
        for rv in np.unique(ring):
            cand = np.where(ring == rv)[0]
            k = max(1, int(round(n_ctrl * len(cand) / len(ref))))
            m[rng.choice(cand, min(k, len(cand)), replace=False)] = True
        return m
    if kind == "checkerboard":
        step = max(1, len(ref) // n_ctrl)
        m[np.arange(0, len(ref), step)[:n_ctrl]] = True
        return m
    raise ValueError(f"unknown layout {kind!r}")


def positional_coverage(ref: pd.DataFrame, control_mask: np.ndarray,
                        factor: str = "ring", n_rows: int = 16,
                        n_cols: int = 24) -> float:
    """Share of the positional range the controls actually occupy.

    A correction fitted on controls can only interpolate inside this range.
    Low coverage means any positional model is extrapolating, which is how a
    correction ends up larger than the artifact it was meant to remove.
    """
    if factor == "ring":
        vals = edge_distance(ref, n_rows, n_cols)
    else:
        vals = ref[factor].to_numpy()
    uniq = np.unique(vals)
    return float(len(np.unique(vals[control_mask])) / len(uniq))


def fit_positional_correction(field: np.ndarray, ref: pd.DataFrame,
                              control_mask: np.ndarray, scheme: str,
                              n_rows: int = 16, n_cols: int = 24) -> np.ndarray:
    """Apply a correction estimated from control wells only, as in practice."""
    ring = edge_distance(ref, n_rows, n_cols)
    out = field.copy()
    if scheme == "none":
        return out
    if scheme == "ring_linear":
        r = ring[control_mask]
        if np.ptp(r) == 0:
            return out
        rc = r - r.mean()
        beta = (field[control_mask] * rc[:, None]).sum(0) / (rc @ rc)
        return field - np.outer(ring - r.mean(), beta)
    if scheme in ("ring_median", "column_median", "row_median"):
        key = {"ring_median": ring,
               "column_median": ref.col.to_numpy(),
               "row_median": ref.row.to_numpy()}[scheme]
        for lv in np.unique(key):
            sel = key == lv
            both = sel & control_mask
            if both.sum() > 0:
                out[sel] -= np.median(field[both], axis=0)
        return out
    raise ValueError(f"unknown scheme {scheme!r}")
