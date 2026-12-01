"""Nonce feature extraction and bias metrics."""
from __future__ import annotations

from collections.abc import Iterable


def nonce_features(n: int) -> dict:
    """Extract the behavioral features studied in the bitcoin-bias research."""
    n = int(n) & 0xFFFFFFFF
    pc = n.bit_count()
    tz = 32 if n == 0 else (n & -n).bit_length() - 1
    return {
        "nonce": n,
        "low8": n & 0xFF,
        "high8": (n >> 24) & 0xFF,
        "low16": n & 0xFFFF,
        "high16": (n >> 16) & 0xFFFF,
        "bit7": int(bool(n & 0x80)),
        "small20": int(n < (1 << 20)),
        "small16": int(n < (1 << 16)),
        "popcount": pc,
        "trailing_zeros": tz,
        "is_zero": int(n == 0),
        "is_max": int(n == 0xFFFFFFFF),
        "lower_half": int(n < 0x80000000),
    }


def bit7_rate(nonces: Iterable[int]) -> float:
    ns = list(nonces)
    if not ns:
        return 0.0
    return sum(1 for n in ns if (int(n) & 0x80)) / len(ns)


def low8_zero_rate(nonces: Iterable[int]) -> float:
    ns = list(nonces)
    if not ns:
        return 0.0
    return sum(1 for n in ns if (int(n) & 0xFF) == 0) / len(ns)


def small20_rate(nonces: Iterable[int]) -> float:
    ns = list(nonces)
    if not ns:
        return 0.0
    return sum(1 for n in ns if int(n) < (1 << 20)) / len(ns)
