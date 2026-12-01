"""Lightweight forensics helpers: z-score change-point flags and pool fingerprints."""
from __future__ import annotations

from collections.abc import Sequence

import numpy as np


def rolling_z_flags(series: Sequence[float], window: int = 30, threshold: float = 2.0):
    """Return indices where |z| > threshold on a rolling mean (candidate flags).

    These are *candidates*, not confirmed change-points (see CORRECTIONS.md).
    """
    s = np.asarray(series, dtype=float)
    out = []
    for i in range(window, len(s)):
        w = s[i - window:i]
        mu = w.mean()
        sd = w.std(ddof=1) if w.std(ddof=1) > 0 else 1.0
        z = (s[i] - mu) / sd
        if abs(z) > threshold:
            out.append((i, float(z)))
    return out


def pool_fingerprint(nonces: Sequence[int]) -> dict:
    """Mean bit7 and low8-zero rate for a pool's nonces."""
    ns = [int(x) for x in nonces]
    if not ns:
        return {"n": 0, "bit7": 0.0, "low8_zero": 0.0}
    return {
        "n": len(ns),
        "bit7": sum(1 for n in ns if n & 0x80) / len(ns),
        "low8_zero": sum(1 for n in ns if (n & 0xFF) == 0) / len(ns),
    }
