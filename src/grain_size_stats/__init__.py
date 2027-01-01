"""Folk & Ward grain-size statistics from phi percentiles or raw
size-class distributions (sieve / laser-diffraction weights)."""

from .core import (
    FOLK_WARD_PERCENTILES,
    GrainSizeResult,
    PhiPercentiles,
    classify,
    folk_ward,
    folk_ward_from_distribution,
    mm_to_phi,
    percentiles_from_distribution,
    phi_percentile,
    phi_to_mm,
)

__all__ = [
    "FOLK_WARD_PERCENTILES",
    "GrainSizeResult",
    "PhiPercentiles",
    "classify",
    "folk_ward",
    "folk_ward_from_distribution",
    "mm_to_phi",
    "percentiles_from_distribution",
    "phi_percentile",
    "phi_to_mm",
]
__version__ = "0.2.0"
