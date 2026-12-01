"""Hash density helpers: class (byte) and bit density."""
from __future__ import annotations

from .hashes import hash_one


def class_density(header80: bytes, space_bits: int = 16,
                 threshold_bits: int | None = None) -> dict:
    """Count hits per low-byte / high-byte class for a header.

    Enumerates ``2**space_bits`` nonces (CPU).  Returns dict with
    ``low`` (256 counts) and ``high`` (256 counts) for the mining-relevant
    word, plus the threshold used.
    """
    if threshold_bits is None:
        threshold_bits = space_bits // 2 if space_bits >= 8 else 4
    if not (1 <= threshold_bits <= space_bits):
        raise ValueError("threshold_bits must be in [1, space_bits]")
    # threshold: q < 2^(space_bits - threshold_bits) in a space_bits-wide word
    # but hash word is 32-bit; scale: q < 2^(32 - threshold_bits)
    thr32 = 1 << (32 - threshold_bits)
    mid, tail, _ = _prep(header80)
    low = [0] * 256
    high = [0] * 256
    n_total = 1 << space_bits
    for n in range(n_total):
        q = hash_one(mid, tail, n)[7]  # mining-relevant word
        if q < thr32:
            low[n & 0xFF] += 1
            high[(n >> 24) & 0xFF] += 1
    return {"low": low, "high": high, "threshold_bits": threshold_bits,
            "space_bits": space_bits, "n": n_total}


def _prep(header80: bytes):
    from .hashes import prep_header
    return prep_header(header80)


def bit_density(header80: bytes, space_bits: int = 16,
                threshold_bits: int = 8) -> dict:
    """Per-bit hit rate of the mining-relevant word for a header."""
    thr32 = 1 << (32 - threshold_bits)
    mid, tail, _ = _prep(header80)
    bit_counts = [0] * 32
    n_total = 1 << space_bits
    n_hits = 0
    for n in range(n_total):
        q = hash_one(mid, tail, n)[7]
        if q < thr32:
            n_hits += 1
            for b in range(32):
                if (q >> b) & 1:
                    bit_counts[b] += 1
    rates = [c / n_hits if n_hits else 0.0 for c in bit_counts]
    return {"bit_counts": bit_counts, "n_hits": n_hits, "n": n_total,
            "rates": rates, "threshold_bits": threshold_bits}
