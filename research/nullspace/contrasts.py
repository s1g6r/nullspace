"""Contrasts in well space, defined the way an experimentalist means them.

An earlier version of this code built contrasts from centred indicator columns
and differenced them directly. That silently compares a *sum* over treatment
wells with a *sum* over reference wells, so a comparison against 32 control
wells carried 32x the weight it should and every alias fraction came out near
one. Brute-force OLS disagreed with the closed form by nine orders of
magnitude, which is how the error surfaced.

The fix is to define contrasts directly as weighted averages over wells:

    c = (1/n_t) * 1_treatment  -  (1/n_r) * 1_reference

This is the vector such that c @ y is literally "mean of treatment wells minus
mean of reference wells", which is the estimator people actually compute.
Everything downstream is a geometric statement about that vector.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .identifiability import _orthonormal_basis, RANK_TOL


def mean_contrast(
    wells: pd.DataFrame, treatment_level, reference_level, treatment: str = "treatment"
) -> np.ndarray:
    """Difference-of-means contrast vector over wells."""
    t = (wells[treatment] == treatment_level).to_numpy(dtype=float)
    r = (wells[treatment] == reference_level).to_numpy(dtype=float)
    nt, nr = t.sum(), r.sum()
    if nt == 0 or nr == 0:
        raise ValueError("treatment or reference level absent from these wells")
    return t / nt - r / nr


def positional_leakage(c: np.ndarray, Z: np.ndarray) -> float:
    """Fraction of the estimator's weight that lies in the nuisance subspace.

    c @ y estimates the contrast. Decompose c into the part inside col(Z) and
    the part outside. The inside part is the share of the estimator that is
    reading nuisance structure rather than biology.
    """
    denom = float(c @ c)
    if denom <= RANK_TOL:
        return 1.0
    Q = _orthonormal_basis(Z)
    if Q.shape[1] == 0:
        return 0.0
    p = Q.T @ c
    return float(np.clip((p @ p) / denom, 0.0, 1.0))


def nuisance_loading(c: np.ndarray, Z: np.ndarray) -> np.ndarray:
    """Z.T @ c: how strongly the estimator loads on each nuisance column.

    If the design were balanced with respect to a nuisance factor, every entry
    here would be zero: the estimator would give equal weight to all levels of
    that factor and they would cancel. Non-zero entries are the exact channel
    through which that factor leaks into the answer.
    """
    return Z.T @ c


def structural_bias(c: np.ndarray, Z: np.ndarray, gamma: np.ndarray) -> float:
    """Bias of c @ y given true nuisance effects gamma: c @ Z @ gamma.

    This is not an error bar. It is a deterministic offset that persists at
    infinite replication, because it comes from *which* wells were compared,
    not from how many.
    """
    return float(c @ (Z @ gamma))


def control_offset_weights(
    wells: pd.DataFrame, reference_level, factor: str, treatment: str = "treatment"
) -> pd.Series:
    """Weight the reference mean puts on each level of a nuisance factor.

    A uniformly spread control gives every level its population share. A
    segregated control concentrates all its weight on a few levels, and that
    concentration is what shifts every control-referenced score on the plate
    by the same amount.
    """
    ref = wells[wells[treatment] == reference_level]
    if len(ref) == 0:
        return pd.Series(dtype=float)
    w = ref[factor].value_counts(normalize=True)
    pop = wells[factor].value_counts(normalize=True)
    return (w - pop).reindex(sorted(wells[factor].unique())).fillna(
        -pop.reindex(sorted(wells[factor].unique())).fillna(0.0)
    )


def segregation_index(
    wells: pd.DataFrame, reference_level, factor: str, treatment: str = "treatment"
) -> float:
    """Total variation distance between control and plate occupancy of a factor.

    0 means controls sample the factor exactly as the plate does, so the
    control mean is positionally representative. 1 means controls occupy levels
    that no treatment occupies, so no amount of control replication makes the
    comparison positionally fair.
    """
    ref = wells[wells[treatment] == reference_level]
    if len(ref) == 0:
        return float("nan")
    levels = sorted(wells[factor].unique())
    w = ref[factor].value_counts(normalize=True).reindex(levels).fillna(0.0)
    pop = wells[factor].value_counts(normalize=True).reindex(levels).fillna(0.0)
    return float(0.5 * np.abs(w - pop).sum())
