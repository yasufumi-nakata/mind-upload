"""Recompute selected research notes, or all of them, and compare to the served JSON.

The runner never updates tracked results. It needs no third-party imports itself.
Cache files are verified by the relevant study before any parsing takes place.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CATALOGUE = ROOT / "content" / "experiments" / "guide.py"
STUDIES = runpy.run_path(str(CATALOGUE))["STUDIES"]
PRINTED = {"retention", "power"}
RESULTS = ROOT / "data" / "experiments"


def compare(expected, actual, at="$"):
    """Require exact structure, labels and counts. Tolerate floating point roundoff."""
    def different():
        raise ValueError(f"{at}: expected {str(expected)[:100]}, got {str(actual)[:100]}")

    if type(expected) is not type(actual):
        different()
    if isinstance(expected, dict):
        if expected.keys() != actual.keys():
            raise ValueError(f"{at}: keys differ {sorted(expected.keys() ^ actual.keys())}")
        for key, item in expected.items():
            compare(item, actual[key], f"{at}.{key}")
    elif isinstance(expected, list):
        if len(expected) != len(actual):
            different()
        for i, item in enumerate(expected):
            compare(item, actual[i], f"{at}[{i}]")
    elif isinstance(expected, float):
        if not math.isfinite(actual) or not math.isclose(expected, actual, rel_tol=1e-10, abs_tol=1e-9):
            different()
    elif expected != actual:
        different()


def run(name, cache, fetch):
    cmd = [sys.executable, str(HERE / (name + ".py"))]
    if name not in PRINTED:
        cmd.append(str(cache))
        if fetch:
            cmd.append("--fetch")
    process = subprocess.run(cmd, stdout=subprocess.PIPE, check=True)
    saved = (RESULTS / (name + ".json")).read_bytes()
    compare(json.loads(saved), json.loads(process.stdout))
    return "identical bytes" if saved == process.stdout else "matching values within tolerance"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("names", nargs="*", help="study names from --list")
    parser.add_argument("--list", action="store_true", help="list studies without running them")
    parser.add_argument("--all", action="store_true", help="run every study in turn")
    parser.add_argument("--cache", type=Path, help="input directory outside the repository")
    parser.add_argument("--fetch", action="store_true", help="retrieve missing public input files")
    args = parser.parse_args()
    if args.list:
        print("\n".join(STUDIES))
        return
    if not __debug__:
        parser.error("Enable Python assertions for the input and output checks.")
    if bool(args.names) == args.all:
        parser.error("Choose study names or --all.")
    names = STUDIES if args.all else list(dict.fromkeys(args.names))
    unknown = [name for name in names if name not in STUDIES]
    if unknown:
        parser.error("Unknown study. See --list. " + " ".join(unknown))
    if not args.cache and set(names) - PRINTED:
        parser.error("Use --cache with an input directory outside the checkout.")
    if args.cache:
        args.cache = args.cache.expanduser().resolve()
        if args.cache.is_relative_to(ROOT):
            parser.error("Keep data outside this checkout.")
    failures = []
    for name in names:
        try:
            print(name, run(name, args.cache, args.fetch), flush=True)
        except (OSError, ValueError, subprocess.CalledProcessError) as error:
            failures.append(name)
            print(name, error, file=sys.stderr, flush=True)
    if failures:
        sys.exit("Check failed for " + ", ".join(failures))


if __name__ == "__main__":
    main()
