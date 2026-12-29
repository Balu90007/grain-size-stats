# grain-size-stats

Folk & Ward (1957) graphic grain-size measures — mean, sorting, skewness
and kurtosis — from phi percentiles, with verbal classifications, phi/mm
conversion and CSV batch mode. A small, tested Python package and CLI for
sedimentology and Quaternary geology.

> **Status:** new project, v0.1.0. Example data are synthetic and labelled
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

Save a cumulative curve PNG (optional `matplotlib` extra: `pip install -e ".[plot]"`):

```bash
grain-size stats --phi5 0.8 --phi16 1.3 --phi25 1.6 --phi50 2.0 \
  --phi75 2.4 --phi84 2.7 --phi95 3.4 --plot curve.png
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

Python API:

```python
from grain_size_stats import folk_ward

r = folk_ward(0.8, 1.3, 1.6, 2.0, 2.4, 2.7, 3.4)
print(r.mean_phi, r.sorting_class, r.skewness_class)
```

## Limitations

- Percentiles must be read from your cumulative curve first; this tool does
  not process raw sieve/laser-diffraction distributions (yet — issues and
  PRs welcome).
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
