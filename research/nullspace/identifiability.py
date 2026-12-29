"""The core question: what can this experiment establish?

Given a treatment matrix X and a nuisance matrix Z built from the same wells,
a treatment contrast v is estimable only to the extent that Xv points somewhere
Z cannot reach. Project Xv onto the column space of Z and the fraction of its
squared length that survives is the fraction of the contrast that the data can
still speak to. The part that does not survive is not a modelling problem and
not a noise problem; it is simply absent from the experiment, and no estimator,
however sophisticated, recovers it.

All functions here are deliberately estimator-agnostic. They describe the
design, not a fit to the data, so they can be run before a single well is
seeded.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

# Singular values below this fraction of the largest are treated as zero.
RANK_TOL = 1e-10


def _orthonormal_basis(Z: np.ndarray, tol: float = RANK_TOL) -> np.ndarray:
    """Orthonormal basis for col(Z), discarding numerically null directions."""
    if Z.size == 0 or Z.shape[1] == 0:
        return np.zeros((Z.shape[0] if Z.ndim == 2 else 0, 0))
    U, s, _ = np.linalg.svd(Z, full_matrices=False)
    if s.size == 0:
        return np.zeros((Z.shape[0], 0))
    keep = s > (tol * s[0])
    return U[:, keep]


def residual_maker(Z: np.ndarray) -> np.ndarray:
    """M_Z = I - P_Z, the operator that strips everything Z can explain."""
    Q = _orthonormal_basis(Z)
    n = Z.shape[0]
    if Q.shape[1] == 0:
        return np.eye(n)
    return np.eye(n) - Q @ Q.T


def aliasing_fraction(
    X: np.ndarray, Z: np.ndarray, v: np.ndarray, tol: float = RANK_TOL
) -> float:
    """Fraction of contrast v that is aliased with the nuisance structure.

    Returns a value in [0, 1].

    0   the contrast is orthogonal to every nuisance direction; it is estimated
        exactly as cleanly as a naive analysis would suggest.
    1   the contrast lies entirely inside the nuisance column space. It is
        unidentifiable. A difference of means will still return a number, and
        that number is uninterpretable.
    """
    xv = X @ v
    denom = float(xv @ xv)
    if denom <= tol:
        # The contrast is not represented in the design at all, which is a
        # different failure from being confounded; report it as fully aliased
        # so it is never mistaken for a clean comparison.
        return 1.0
    Q = _orthonormal_basis(Z, tol)
    if Q.shape[1] == 0:
        return 0.0
    proj = Q.T @ xv
    return float(np.clip((proj @ proj) / denom, 0.0, 1.0))


def variance_inflation(alias: float, cap: float = np.inf) -> float:
    """1 / (1 - a): how much the variance of the estimate grows.

    A contrast with a = 0.75 has four times the variance a naive analysis
    reports, so its confidence interval is twice as wide and its effective
    replication is a quarter of its nominal replication.
    """
    if alias >= 1.0:
        return cap
    return float(min(1.0 / (1.0 - alias), cap))


def unidentifiable_dimension(
    X: np.ndarray, Z: np.ndarray, tol: float = RANK_TOL
) -> int:
    """Number of independent treatment contrasts the design cannot see.

    This is the dimension of the null space of M_Z X restricted to the
    contrast space, and it is the quantity the project is named after. It
    counts directions, not comparisons, so it is the right figure for "how
    much of this experiment is structurally lost".
    """
    if X.shape[1] == 0:
        return 0
    M = residual_maker(Z)
    rank_after = np.linalg.matrix_rank(M @ X, tol=tol)
    rank_before = np.linalg.matrix_rank(X, tol=tol)
    return int(rank_before - rank_after)


def is_estimable(
    X: np.ndarray, Z: np.ndarray, v: np.ndarray, tol: float = 1e-8
) -> bool:
    """Can the design estimate contrast v at all once the nuisance terms are in?

    v is estimable only if it lies in the row space of X after the nuisance
    columns are projected out. aliasing_fraction answers a different question:
    it measures the length of Xv that survives, and Xv can keep some length
    even when no unbiased estimate of v exists. If drug A only ever sits in
    one column, A minus control loses about half its length but cannot be
    told apart from that column by any estimator.
    """
    if not np.any(v):
        return True
    ones = np.ones((X.shape[0], 1))
    A = residual_maker(np.hstack([ones, Z])) @ X
    _, s, Vt = np.linalg.svd(A, full_matrices=False)
    scale = np.linalg.norm(X, 2)
    R = Vt[s > tol * scale] if scale > 0 else Vt[:0]
    left = v - R.T @ (R @ v)
    return bool(np.linalg.norm(left) <= 1e-6 * np.linalg.norm(v))


def pairwise_contrast(names: list[str], a: str, b: str) -> np.ndarray:
    """Contrast vector for 'level a minus level b'."""
    v = np.zeros(len(names))
    v[names.index(a)] = 1.0
    v[names.index(b)] = -1.0
    return v


@dataclass
class ContrastResult:
    name: str
    alias: float
    vif: float
    n_treatment: int
    n_reference: int
    estimable: bool = True

    @property
    def verdict(self) -> str:
        if not self.estimable or self.alias >= 0.999:
            return "unidentifiable"
        if self.alias >= 0.5:
            return "severely aliased"
        if self.alias >= 0.1:
            return "partially aliased"
        return "clean"


def contrast_report(
    design,
    reference: str,
    treatments: list[str] | None = None,
    vif_cap: float = 1e6,
) -> pd.DataFrame:
    """Alias every treatment against a reference level and rank the damage.

    This is the report a scientist actually wants: one row per comparison they
    intend to make, with a verdict attached to each.
    """
    X, Z, xn, _ = design.matrices()
    if reference not in xn:
        raise ValueError(f"reference level {reference!r} not present")
    counts = design.wells[design.treatment].value_counts()
    levels = treatments if treatments is not None else [t for t in xn if t != reference]
    rows = []
    for t in levels:
        if t not in xn:
            continue
        v = pairwise_contrast(xn, t, reference)
        a = aliasing_fraction(X, Z, v)
        ok = is_estimable(X, Z, v)
        rows.append(
            ContrastResult(
                name=t,
                alias=a,
                vif=variance_inflation(a, cap=vif_cap) if ok else float(vif_cap),
                n_treatment=int(counts.get(t, 0)),
                n_reference=int(counts.get(reference, 0)),
                estimable=ok,
            )
        )
    df = pd.DataFrame(
        [
            {
                "treatment": r.name,
                "alias_fraction": r.alias,
                "variance_inflation": r.vif,
                "effective_n": r.n_treatment * (1.0 - r.alias) if r.estimable else 0.0,
                "n_wells": r.n_treatment,
                "verdict": r.verdict,
            }
            for r in rows
        ]
    )
    if len(df):
        df = df.sort_values("alias_fraction", ascending=False).reset_index(drop=True)
    return df


def design_audit(design, reference: str | None = None) -> dict:
    """One-call summary of what a design can and cannot support."""
    X, Z, xn, zn = design.matrices()
    out = dict(design.summary())
    out["unidentifiable_dimensions"] = unidentifiable_dimension(X, Z)
    out["treatment_rank"] = int(np.linalg.matrix_rank(X)) if X.shape[1] else 0
    if reference is not None and reference in xn:
        rep = contrast_report(design, reference)
        if len(rep):
            out["median_alias"] = float(rep["alias_fraction"].median())
            out["max_alias"] = float(rep["alias_fraction"].max())
            out["frac_unidentifiable"] = float((rep["verdict"] == "unidentifiable").mean())
            out["frac_severe"] = float(
                rep["verdict"].isin(["unidentifiable", "severely aliased"]).mean()
            )
            out["n_contrasts"] = int(len(rep))
    return out
