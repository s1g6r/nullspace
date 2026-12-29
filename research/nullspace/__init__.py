"""Nullspace: identifiability analysis for plate-based biological experiments."""
from .design import PlateDesign, encode_nuisance, encode_treatment
from .identifiability import (
    aliasing_fraction,
    contrast_report,
    is_estimable,
    unidentifiable_dimension,
    variance_inflation,
)

__all__ = [
    "PlateDesign",
    "encode_nuisance",
    "encode_treatment",
    "aliasing_fraction",
    "contrast_report",
    "is_estimable",
    "unidentifiable_dimension",
    "variance_inflation",
]
__version__ = "0.1.0"
