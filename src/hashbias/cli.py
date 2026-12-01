"""Command-line interface for hashbias."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .bias import nonce_features
from .sweep import correct_counts, sweep


def _load_header(path: str) -> bytes:
    data = Path(path).read_bytes()
    if len(data) != 80:
        raise SystemExit(f"header must be 80 bytes, got {len(data)}")
    return data


def cmd_sweep(args):
    raw = _load_header(args.header)
    res = sweep(raw, space_bits=args.space_bits)
    out = {"space_bits": res["space_bits"], "n": res["n"], "counts": res["counts"]}
    if args.correct:
        out["counts_corrected"] = {b: correct_counts(res["counts"][b]) for b in res["thresholds"]}
    print(json.dumps(out, indent=2))


def cmd_features(args):
    feats = [nonce_features(int(x)) for x in args.nonces.split(",")]
    print(json.dumps(feats, indent=2))


def cmd_demo(args):
    here = Path(__file__).resolve().parents[2]
    demo = here / "examples" / "data" / "genesis_header.bin"
    if not demo.exists():
        print("demo header not found", file=sys.stderr)
        return 1
    raw = demo.read_bytes()
    res = sweep(raw, space_bits=args.space_bits)
    print(f"genesis header sweep (space_bits={args.space_bits}):")
    print(json.dumps(res["counts"], indent=2))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="hashbias")
    ap.add_argument("--version", action="version", version=__version__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sweep", help="exact nonce sweep (CPU)")
    s.add_argument("header")
    s.add_argument("--space-bits", type=int, default=16)
    s.add_argument("--correct", action="store_true")
    s.set_defaults(func=cmd_sweep)
    f = sub.add_parser("features", help="nonce feature extraction")
    f.add_argument("nonces", help="comma-separated nonces")
    f.set_defaults(func=cmd_features)
    d = sub.add_parser("demo", help="run on bundled genesis header")
    d.add_argument("--space-bits", type=int, default=12)
    d.set_defaults(func=cmd_demo)
    args = ap.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
