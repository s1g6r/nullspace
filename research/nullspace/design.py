"""Design-matrix construction for plate-based experiments.

A plate experiment is a table of wells. Each well carries a treatment label and
a set of nuisance coordinates: which plate it sat on, where on that plate, which
batch and which site produced it. Identifiability questions are questions about
the geometry of those two sets of columns, so everything here exists to turn a
well table into two matrices whose relationship can be measured.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable, Sequence

import numpy as np
import pandas as pd

# Nuisance factors we know how to build without being told anything extra.
DEFAULT_NUISANCE = ("plate", "row", "col")


def _well_to_row_col(well: str) -> tuple[int, int]:
    """'B07' -> (1, 6). Row letter is 0-indexed, column number is 0-indexed."""
    well = str(well).strip().upper()
    letters = "".join(ch for ch in well if ch.isalpha())
    digits = "".join(ch for ch in well if ch.isdigit())
    if not letters or not digits:
        raise ValueError(f"cannot parse well identifier {well!r}")
    row = 0
    for ch in letters:  # handles AA, AB on 1536-well plates
        row = row * 26 + (ord(ch) - ord("A") + 1)
    return row - 1, int(digits) - 1


def add_row_col(df: pd.DataFrame, well_col: str = "well") -> pd.DataFrame:
    """Attach integer row/col coordinates parsed from well identifiers."""
    out = df.copy()
    rc = [_well_to_row_col(w) for w in out[well_col]]
    out["row"] = [r for r, _ in rc]
    out["col"] = [c for _, c in rc]
    return out


def edge_distance(df: pd.DataFrame, n_rows: int | None = None,
                  n_cols: int | None = None) -> np.ndarray:
    """Chebyshev distance from the plate edge, in wells.

    Edge effects are not a step function at the boundary; evaporation and
    thermal gradients fall off smoothly inward. Ring index captures that with
    one column instead of one per row and column.
    """
    r = df["row"].to_numpy()
    c = df["col"].to_numpy()
    n_rows = int(r.max()) + 1 if n_rows is None else n_rows
    n_cols = int(c.max()) + 1 if n_cols is None else n_cols
    return np.minimum.reduce([r, c, (n_rows - 1) - r, (n_cols - 1) - c]).astype(float)


def _centered_indicators(labels: Sequence, drop_constant: bool = True) -> np.ndarray:
    """One-hot encode then column-center.

    Centering removes the intercept direction. We care about whether a treatment
    *contrast* is recoverable, and a contrast is orthogonal to the intercept by
    construction, so the grand mean must not be allowed to count as explained
    structure.
    """
    codes, uniques = pd.factorize(pd.Series(labels), sort=True)
    if len(uniques) <= 1:
        return np.zeros((len(codes), 0))
    M = np.zeros((len(codes), len(uniques)))
    M[np.arange(len(codes)), codes] = 1.0
    M -= M.mean(axis=0, keepdims=True)
    if drop_constant:
        # After centering the columns sum to zero, so one is redundant.
        M = M[:, :-1]
    return M


def encode_nuisance(
    df: pd.DataFrame,
    factors: Iterable[str] = DEFAULT_NUISANCE,
    include_edge: bool = False,
) -> tuple[np.ndarray, list[str]]:
    """Build the nuisance matrix Z.

    Categorical factors become centered indicators. ``include_edge`` adds the
    ring index as a single continuous column, which is the cheap way to let a
    smooth edge gradient be represented even when row and column are excluded.
    """
    blocks: list[np.ndarray] = []
    names: list[str] = []
    for f in factors:
        if f not in df.columns:
            continue
        if df[f].nunique(dropna=False) <= 1:
            continue
        B = _centered_indicators(df[f].to_numpy())
        if B.shape[1] == 0:
            continue
        blocks.append(B)
        names.extend([f"{f}[{i}]" for i in range(B.shape[1])])
    if include_edge and {"row", "col"} <= set(df.columns):
        e = edge_distance(df)
        if np.ptp(e) > 0:
            e = (e - e.mean()).reshape(-1, 1)
            blocks.append(e)
            names.append("edge")
    if not blocks:
        return np.zeros((len(df), 0)), []
    return np.hstack(blocks), names


def encode_treatment(
    df: pd.DataFrame, treatment: str = "treatment"
) -> tuple[np.ndarray, list[str]]:
    """Build the treatment matrix X.

    Columns are centered indicators over treatment levels, with no level
    dropped: dropping one would silently privilege it as a reference and
    distort per-level contrasts. Rank deficiency is handled downstream.
    """
    labels = pd.Series(df[treatment].to_numpy())
    codes, uniques = pd.factorize(labels, sort=True)
    X = np.zeros((len(df), len(uniques)))
    X[np.arange(len(df)), codes] = 1.0
    X -= X.mean(axis=0, keepdims=True)
    return X, [str(u) for u in uniques]


@dataclass
class PlateDesign:
    """A well table plus the column names that give it meaning."""

    wells: pd.DataFrame
    treatment: str = "treatment"
    nuisance: tuple[str, ...] = DEFAULT_NUISANCE
    include_edge: bool = False
    _cache: dict = field(default_factory=dict, repr=False)

    @classmethod
    def from_wells(
        cls,
        df: pd.DataFrame,
        treatment: str = "treatment",
        well_col: str = "well",
        nuisance: Sequence[str] = DEFAULT_NUISANCE,
        include_edge: bool = False,
    ) -> "PlateDesign":
        d = df if {"row", "col"} <= set(df.columns) else add_row_col(df, well_col)
        return cls(d, treatment=treatment, nuisance=tuple(nuisance),
                   include_edge=include_edge)

    @property
    def n_wells(self) -> int:
        return len(self.wells)

    def matrices(self) -> tuple[np.ndarray, np.ndarray, list[str], list[str]]:
        key = ("mat", self.treatment, self.nuisance, self.include_edge)
        if key not in self._cache:
            X, xn = encode_treatment(self.wells, self.treatment)
            Z, zn = encode_nuisance(self.wells, self.nuisance, self.include_edge)
            self._cache[key] = (X, Z, xn, zn)
        return self._cache[key]

    def summary(self) -> dict:
        X, Z, xn, zn = self.matrices()
        return {
            "n_wells": self.n_wells,
            "n_treatments": len(xn),
            "n_nuisance_columns": Z.shape[1],
            "nuisance_factors": [f for f in self.nuisance if f in self.wells.columns],
        }
