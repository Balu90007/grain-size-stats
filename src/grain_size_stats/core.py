"""Folk & Ward (1957) graphic grain-size measures.

Percentiles are phi values read from the cumulative grain-size curve
(phi5 = coarse tail, phi95 = fine tail, so phi increases with percentile).
phi = -log2(d_mm).
"""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class GrainSizeResult:
    mean_phi: float
    sorting_phi: float
    skewness: float
    kurtosis: float
    mean_class: str
    sorting_class: str
    skewness_class: str
    kurtosis_class: str


def phi_to_mm(phi: float) -> float:
    return 2.0 ** (-phi)


def mm_to_phi(mm: float) -> float:
    if mm <= 0:
        raise ValueError("grain diameter must be positive")
    return -math.log2(mm)


def _mean_class(mean_phi: float) -> str:
    if mean_phi < -1:
        return "gravel"
    if mean_phi < 0:
        return "very coarse sand"
    if mean_phi < 1:
        return "coarse sand"
    if mean_phi < 2:
        return "medium sand"
    if mean_phi < 3:
        return "fine sand"
    if mean_phi < 4:
        return "very fine sand"
    if mean_phi < 8:
        return "silt"
    return "clay"


def _sorting_class(s: float) -> str:
    if s < 0.35:
        return "very well sorted"
    if s < 0.50:
        return "well sorted"
    if s < 0.71:
        return "moderately well sorted"
    if s < 1.00:
        return "moderately sorted"
    if s < 2.00:
        return "poorly sorted"
    if s < 4.00:
        return "very poorly sorted"
    return "extremely poorly sorted"


def _skewness_class(sk: float) -> str:
    if sk > 0.30:
        return "very fine-skewed"
    if sk > 0.10:
        return "fine-skewed"
    if sk >= -0.10:
        return "near symmetrical"
    if sk >= -0.30:
        return "coarse-skewed"
    return "very coarse-skewed"


def _kurtosis_class(kg: float) -> str:
    if kg < 0.67:
        return "very platykurtic"
    if kg < 0.90:
        return "platykurtic"
    if kg < 1.11:
        return "mesokurtic"
    if kg < 1.50:
        return "leptokurtic"
    if kg < 3.00:
        return "very leptokurtic"
    return "extremely leptokurtic"


def classify(mean_phi: float, sorting_phi: float, skewness: float,
             kurtosis: float) -> tuple[str, str, str, str]:
    return (_mean_class(mean_phi), _sorting_class(sorting_phi),
            _skewness_class(skewness), _kurtosis_class(kurtosis))


def folk_ward(phi5: float, phi16: float, phi25: float, phi50: float,
              phi75: float, phi84: float, phi95: float) -> GrainSizeResult:
    """Compute Folk & Ward mean, sorting, skewness and kurtosis."""
    pct = [phi5, phi16, phi25, phi50, phi75, phi84, phi95]
    if any(b < a for a, b in zip(pct, pct[1:])):
        raise ValueError("phi percentiles must be non-decreasing "
                         "(phi5 <= phi16 <= ... <= phi95)")
    if phi84 == phi16 or phi95 == phi5 or phi75 == phi25:
        raise ValueError("percentile spread is zero; measures undefined")

    mean = (phi16 + phi50 + phi84) / 3.0
    sorting = (phi84 - phi16) / 4.0 + (phi95 - phi5) / 6.6
    skewness = ((phi16 + phi84 - 2 * phi50) / (2 * (phi84 - phi16))
                + (phi5 + phi95 - 2 * phi50) / (2 * (phi95 - phi5)))
    kurtosis = (phi95 - phi5) / (2.44 * (phi75 - phi25))
    return GrainSizeResult(mean, sorting, skewness, kurtosis,
                           *classify(mean, sorting, skewness, kurtosis))
