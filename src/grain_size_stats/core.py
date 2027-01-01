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


# --- Percentiles from a size-class distribution ---------------------------
#
# A distribution is a sequence of size classes, each given as
# ``(phi_lo, phi_hi, weight)``: the grains in that class have phi values
# between ``phi_lo`` (coarse edge) and ``phi_hi`` (fine edge), and
# ``weight`` is the class weight in any consistent unit (grams, weight %,
# volume % from laser diffraction, ...). Only relative weights matter.
#
# Cumulative convention (the Folk & Ward one): cumulative percent is
# counted from the coarse side, so phi5 is in the coarse tail and phi95
# in the fine tail. Within a class the weight is assumed spread uniformly
# in phi, i.e. the cumulative curve is linearly interpolated in phi
# between class edges. Classes may be given in any order and need not be
# contiguous, but they must not overlap.

#: Percentiles the Folk & Ward measures need, in order.
FOLK_WARD_PERCENTILES = (5.0, 16.0, 25.0, 50.0, 75.0, 84.0, 95.0)


@dataclass(frozen=True)
class PhiPercentiles:
    """Phi values at the Folk & Ward percentiles, coarse to fine."""

    phi5: float
    phi16: float
    phi25: float
    phi50: float
    phi75: float
    phi84: float
    phi95: float

    def as_tuple(self) -> tuple[float, ...]:
        return (self.phi5, self.phi16, self.phi25, self.phi50,
                self.phi75, self.phi84, self.phi95)


def _cumulative_points(classes) -> list[tuple[float, float]]:
    """Validate size classes; return (phi, cumulative %) curve points."""
    cleaned = []
    for item in classes:
        try:
            phi_lo, phi_hi, weight = (float(v) for v in item)
        except (TypeError, ValueError) as exc:
            raise ValueError(
                "each size class must be (phi_lo, phi_hi, weight)") from exc
        if not (math.isfinite(phi_lo) and math.isfinite(phi_hi)
                and math.isfinite(weight)):
            raise ValueError("size-class values must be finite")
        if phi_hi <= phi_lo:
            raise ValueError("each size class needs phi_hi > phi_lo "
                             "(phi_lo is the coarse edge)")
        if weight < 0:
            raise ValueError("size-class weights must not be negative")
        cleaned.append((phi_lo, phi_hi, weight))
    if not cleaned:
        raise ValueError("at least one size class is required")
    total = sum(w for _, _, w in cleaned)
    if total <= 0:
        raise ValueError("total size-class weight must be positive")

    cleaned.sort()
    for (_, prev_hi, _), (lo, _, _) in zip(cleaned, cleaned[1:]):
        if lo < prev_hi:
            raise ValueError("size classes must not overlap")

    points: list[tuple[float, float]] = []
    cumulative = 0.0
    for phi_lo, phi_hi, weight in cleaned:
        points.append((phi_lo, 100.0 * cumulative / total))
        cumulative += weight
        points.append((phi_hi, 100.0 * cumulative / total))
    return points


def phi_percentile(classes, percentile: float) -> float:
    """Phi value at ``percentile`` (0-100, counted from the coarse side).

    Linear interpolation in phi within the size class where the
    cumulative curve crosses the percentile. A percentile that falls in
    a gap between classes (flat cumulative curve) returns the fine edge
    of the class below the gap, the first phi reaching that cumulative
    percent.
    """
    if not 0.0 <= percentile <= 100.0:
        raise ValueError("percentile must be between 0 and 100")
    points = _cumulative_points(classes)
    for (phi_a, cum_a), (phi_b, cum_b) in zip(points, points[1:]):
        if cum_b >= percentile:
            if cum_b == cum_a:
                return phi_a
            fraction = (percentile - cum_a) / (cum_b - cum_a)
            return phi_a + fraction * (phi_b - phi_a)
    return points[-1][0]


def percentiles_from_distribution(classes) -> PhiPercentiles:
    """The seven Folk & Ward phi percentiles from size-class weights."""
    points = _cumulative_points(classes)

    def at(percentile: float) -> float:
        for (phi_a, cum_a), (phi_b, cum_b) in zip(points, points[1:]):
            if cum_b >= percentile:
                if cum_b == cum_a:
                    return phi_a
                fraction = (percentile - cum_a) / (cum_b - cum_a)
                return phi_a + fraction * (phi_b - phi_a)
        return points[-1][0]

    return PhiPercentiles(*(at(p) for p in FOLK_WARD_PERCENTILES))


def folk_ward_from_distribution(classes) -> GrainSizeResult:
    """Folk & Ward measures directly from size-class weights.

    ``classes`` is a sequence of ``(phi_lo, phi_hi, weight)`` tuples as
    described above; percentiles are interpolated linearly in phi.
    """
    return folk_ward(*percentiles_from_distribution(classes).as_tuple())
