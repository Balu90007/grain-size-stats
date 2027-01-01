# grain-size-stats

Folk & Ward (1957) graphic grain-size measures — mean, sorting, skewness
and kurtosis — from phi percentiles or directly from raw size-class
weights (sieve / laser diffraction), with verbal classifications, phi/mm
conversion and CSV batch mode. A small, tested Python package and CLI for
sedimentology and Quaternary geology.

> **Status:** new project, v0.2.0. Example data are synthetic and labelled
> as such.

## Formulas (Folk & Ward, 1957)

Percentiles are phi values from the cumulative curve
(phi5 = coarse tail ... phi95 = fine tail; phi = -log2(d_mm)).

```
Mean     Mz  = (phi16 + phi50 + phi84) / 3
Sorting  sI  = (phi84 - phi16) / 4 + (phi95 - phi5) / 6.6
Skewness SkI = (phi16 + phi84 - 2*phi50) / (2*(phi84 - phi16))
             + (phi5 + phi95 - 2*phi50) / (2*(phi95 - phi5))
Kurtosis KG  = (phi95 - phi5) / (2.44 * (phi75 - phi25))
```

Verbal scales follow Folk & Ward: sorting from "very well sorted"
(< 0.35 phi) to "extremely poorly sorted" (> 4 phi); skewness from
"very coarse-skewed" (< -0.30) to "very fine-skewed" (> +0.30); kurtosis
from "very platykurtic" (< 0.67) to "extremely leptokurtic" (> 3.00).

## Install

```bash
git clone https://github.com/Balu90007/grain-size-stats.git
cd grain-size-stats
pip install -e .
```

## Usage

One sample:

```bash
grain-size stats --phi5 0.8 --phi16 1.3 --phi25 1.6 --phi50 2.0 \
  --phi75 2.4 --phi84 2.7 --phi95 3.4
```

Conversion:

```bash
grain-size convert --phi 2     # 2 phi = 0.250000 mm
grain-size convert --mm 0.0625 # 0.0625 mm = 4.0000 phi
```

CSV batch (see `examples/samples.csv`, synthetic data):

```bash
grain-size batch examples/samples.csv results.csv
```

Raw size-class distribution (see `examples/distribution.csv`, synthetic
data). Columns are `phi_lo,phi_hi,weight`: one row per size class,
`phi_lo` the coarse edge and `phi_hi` the fine edge, weight in any
consistent unit (g, weight %, volume %). Cumulative percent is counted
from the coarse side (phi5 = coarse tail, phi95 = fine tail) and
percentiles are interpolated linearly in phi within a class — i.e. the
class weight is assumed spread uniformly in phi:

```bash
grain-size distribution examples/distribution.csv
```

Python API:

```python
from grain_size_stats import folk_ward, folk_ward_from_distribution

r = folk_ward(0.8, 1.3, 1.6, 2.0, 2.4, 2.7, 3.4)
print(r.mean_phi, r.sorting_class, r.skewness_class)

# (phi_lo, phi_hi, weight) size classes, any order, relative weights
r = folk_ward_from_distribution([(0, 1, 25), (1, 2, 25),
                                 (2, 3, 25), (3, 4, 25)])
print(r.mean_phi)  # 2.0
```

## Limitations

- Percentiles from a distribution are only as resolved as the size
  classes: linear-in-phi interpolation inside a wide class is an
  approximation, and open-ended pan/coarsest classes need a finite
  phi edge assigned before use.
- Graphic measures describe the central distribution; bimodal samples need
  additional analysis beyond Folk & Ward statistics.

## References

- Folk, R.L. & Ward, W.C. (1957). Brazos River bar: a study in the
  significance of grain size parameters. *Journal of Sedimentary
  Petrology*, 27.
- Blott, S.J. & Pye, K. (2001). GRADISTAT: a grain size distribution and
  statistics package for the analysis of unconsolidated sediments. *Earth
  Surface Processes and Landforms*, 26.

## Tests

```bash
python -m pytest        # or: python -m unittest discover -s tests
```

## License

MIT — see [LICENSE](LICENSE). Contributions welcome, see
[CONTRIBUTING.md](CONTRIBUTING.md).

Maintained by [A. Durga Prasad](https://github.com/Balu90007) — Quaternary
geology and sedimentology, Institute of Seismological Research, Gandhinagar.
