"""Exact (and sampled) nonce sweeps."""
from __future__ import annotations

from collections.abc import Iterable

from .hashes import hash_one
from .stats import holm


def sweep(header80: bytes, space_bits: int = 16,
          thresholds: Iterable[int] = (4, 8, 12, 16)) -> dict:
    """Enumerate 2**space_bits nonces and count hits per threshold.

    Hit criterion for threshold b: mining-relevant word < 2**(32-b) (i.e.
    the top b bits are zero).  Returns counts per threshold, the list of
    raw per-template hit counts (single template), and metadata.
    """
    mid, tail, _ = _prep(header80)
    thr = {b: 1 << (32 - b) for b in thresholds}
    counts = {b: 0 for b in thresholds}
    n = 1 << space_bits
    for nonce in range(n):
        q = hash_one(mid, tail, nonce)[7]
        for b in thresholds:
            if q < thr[b]:
                counts[b] += 1
    return {"space_bits": space_bits, "n": n, "counts": counts,
            "thresholds": list(thresholds)}


def _prep(header80):
    from .hashes import prep_header
    return prep_header(header80)


def correct_counts(raw_hits: int, has_real_nonce: bool = True) -> int:
    """Subtract the guaranteed real-nonce hit (valid only for the mining prefix)."""
    return raw_hits - (1 if has_real_nonce else 0)


def holm_correct(p_values):
    return holm(p_values)
