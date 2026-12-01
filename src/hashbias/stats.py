"""Statistical helpers used throughout the framework."""
from __future__ import annotations

import math
from collections.abc import Sequence

import numpy as np
from scipy.stats import poisson


def holm(p: Sequence[float]) -> list[float]:
    """Holm-Bonferroni step-down correction. Returns adjusted p-values."""
    p = list(p)
    m = len(p)
    order = sorted(range(m), key=lambda i: p[i])
    adj = [0.0] * m
    running = 0.0
    for rank, idx in enumerate(order):
        val = min(1.0, (m - rank) * p[idx])
        running = max(running, val)
        adj[idx] = running
    return adj


def poisson_sf(x: int, mu: float) -> float:
    """P(X > x) for X ~ Poisson(mu), i.e. P(X >= x+1)."""
    if x < 0:
        return 1.0
    return float(poisson.sf(int(x), float(mu)))


def variance_ratio(observed: Sequence[int], expected: Sequence[float]) -> float:
    """Ratio of sample variance to Poisson variance (overdispersion diagnostic)."""
    o = np.asarray(observed, dtype=float)
    e = np.asarray(expected, dtype=float)
    if len(o) < 2:
        return float("nan")
    return float(np.var(o, ddof=1) / np.mean(e))


def ci_poisson(observed: int, expected: float, variance_ratio: float = 1.0,
               z: float = 1.959963984540054) -> tuple[float, float]:
    """Relative 95% CI for a Poisson count, as (low, high) fractions.

    Observed/expected lift L = observed/expected.  SE(L) = sqrt(variance_ratio/expected).
    """
    if expected <= 0:
        raise ValueError("expected must be positive")
    se = math.sqrt(variance_ratio / expected)
    low = (observed / expected) - 1 - z * se
    high = (observed / expected) - 1 + z * se
    return low, high


def benjamini_hochberg(p: Sequence[float]) -> list[float]:
    """Benjamini-Hochberg FDR correction."""
    p = list(p)
    m = len(p)
    order = sorted(range(m), key=lambda i: p[i], reverse=True)
    adj = [0.0] * m
    running = 1.0
    for idx in order:
        rank = sorted(range(m), key=lambda i: p[i]).index(idx) + 1
        val = min(running, p[idx] * m / rank)
        running = val
        adj[idx] = val
    return adj
