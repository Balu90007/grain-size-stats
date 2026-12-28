"""Command-line interface: grain-size {stats,convert,batch}."""

from __future__ import annotations

import argparse
import csv
import sys

from .core import folk_ward, mm_to_phi, phi_to_mm

PCTS = ("phi5", "phi16", "phi25", "phi50", "phi75", "phi84", "phi95")


def _stats(args: argparse.Namespace) -> int:
    r = folk_ward(*(getattr(args, p) for p in PCTS))
    print(f"Mean     {r.mean_phi:.3f} phi ({phi_to_mm(r.mean_phi):.4f} mm) - {r.mean_class}")
    print(f"Sorting  {r.sorting_phi:.3f} phi - {r.sorting_class}")
    print(f"Skewness {r.skewness:+.3f} - {r.skewness_class}")
    print(f"Kurtosis {r.kurtosis:.3f} - {r.kurtosis_class}")
    return 0


def _convert(args: argparse.Namespace) -> int:
    if args.phi is not None:
        print(f"{args.phi} phi = {phi_to_mm(args.phi):.6f} mm")
    else:
        print(f"{args.mm} mm = {mm_to_phi(args.mm):.4f} phi")
    return 0


def _batch(args: argparse.Namespace) -> int:
    with open(args.input, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    out = []
    for row in rows:
        r = folk_ward(*(float(row[p]) for p in PCTS))
        out.append({
            "sample": row.get("sample", ""),
            "mean_phi": f"{r.mean_phi:.4f}", "mean_mm": f"{phi_to_mm(r.mean_phi):.5f}",
            "sorting_phi": f"{r.sorting_phi:.4f}", "skewness": f"{r.skewness:.4f}",
            "kurtosis": f"{r.kurtosis:.4f}", "mean_class": r.mean_class,
            "sorting_class": r.sorting_class, "skewness_class": r.skewness_class,
            "kurtosis_class": r.kurtosis_class,
        })
    fields = list(out[0]) if out else ["sample"]
    with open(args.output, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows(out)
    print(f"Wrote {len(out)} samples to {args.output}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="grain-size", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("stats", help="Folk & Ward measures for one sample")
    for pct in PCTS:
        p.add_argument(f"--{pct}", type=float, required=True)
    p.set_defaults(func=_stats)

    p = sub.add_parser("convert", help="phi <-> mm conversion")
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--phi", type=float)
    group.add_argument("--mm", type=float)
    p.set_defaults(func=_convert)

    p = sub.add_parser("batch", help="CSV batch statistics")
    p.add_argument("input")
    p.add_argument("output")
    p.set_defaults(func=_batch)

    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except (ValueError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
