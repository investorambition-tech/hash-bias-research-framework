"""SHA-256 / SHA-256d primitives used by the hash-bias research framework.

All functions are pure Python (CPU) and have no GPU dependency.  They mirror
the CUDA kernels in the original study so that small inputs can be verified
against ``hashlib``.
"""
from __future__ import annotations

import hashlib
import struct
from collections.abc import Sequence

IV: tuple[int, ...] = (
    0x6A09E667, 0xBB67AE85, 0x3C6EF372, 0xA54FF53A,
    0x510E527F, 0x9B05688C, 0x1F83D9AB, 0x5BE0CD19,
)

K: list[int] = [
    0x428A2F98, 0x71374491, 0xB5C0FBCF, 0xE9B5DBA5, 0x3956C25B, 0x59F111F1, 0x923F82A4, 0xAB1C5ED5,
    0xD807AA98, 0x12835B01, 0x243185BE, 0x550C7DC3, 0x72BE5D74, 0x80DEB1FE, 0x9BDC06A7, 0xC19BF174,
    0xE49B69C1, 0xEFBE4786, 0x0FC19DC6, 0x240CA1CC, 0x2DE92C6F, 0x4A7484AA, 0x5CB0A9DC, 0x76F988DA,
    0x983E5152, 0xA831C66D, 0xB00327C8, 0xBF597FC7, 0xC6E00BF3, 0xD5A79147, 0x06CA6351, 0x14292967,
    0x27B70A85, 0x2E1B2138, 0x4D2C6DFC, 0x53380D13, 0x650A7354, 0x766A0ABB, 0x81C2C92E, 0x92722C85,
    0xA2BFE8A1, 0xA81A664B, 0xC24B8B70, 0xC76C51A3, 0xD192E819, 0xD6990624, 0xF40E3585, 0x106AA070,
    0x19A4C116, 0x1E376C08, 0x2748774C, 0x34B0BCB5, 0x391C0CB3, 0x4ED8AA4A, 0x5B9CCA4F, 0x682E6FF3,
    0x748F82EE, 0x78A5636F, 0x84C87814, 0x8CC70208, 0x90BEFFFA, 0xA4506CEB, 0xBEF9A3F7, 0xC67178F2,
]


def _rotr(x: int, n: int) -> int:
    return ((x >> n) | (x << (32 - n))) & 0xFFFFFFFF


def bswap(x: int) -> int:
    """Reverse the bytes of a 32-bit word."""
    return (((x & 0xFF) << 24) | ((x & 0xFF00) << 8)
            | ((x >> 8) & 0xFF00) | ((x >> 24) & 0xFF))


def compress(state: Sequence[int], block: bytes) -> tuple[int, ...]:
    """One SHA-256 compression function. ``block`` must be 64 bytes."""
    if len(block) != 64:
        raise ValueError("block must be 64 bytes")
    w = list(struct.unpack(">16I", block))
    a, b, c, d, e, f, g, h = state
    for i in range(64):
        if i >= 16:
            x = w[i - 15]
            y = w[i - 2]
            w.append((w[i - 16] + (_rotr(x, 7) ^ _rotr(x, 18) ^ (x >> 3))
                      + w[i - 7] + (_rotr(y, 17) ^ _rotr(y, 19) ^ (y >> 10))) & 0xFFFFFFFF)
        t1 = (h + (_rotr(e, 6) ^ _rotr(e, 11) ^ _rotr(e, 25))
              + ((e & f) ^ ((~e) & g)) + K[i] + w[i]) & 0xFFFFFFFF
        t2 = ((_rotr(a, 2) ^ _rotr(a, 13) ^ _rotr(a, 22))
              + ((a & b) ^ (a & c) ^ (b & c))) & 0xFFFFFFFF
        a, b, c, d, e, f, g, h = (t1 + t2) & 0xFFFFFFFF, a, b, c, (d + t1) & 0xFFFFFFFF, e, f, g
    return tuple((x + y) & 0xFFFFFFFF for x, y in zip(state, (a, b, c, d, e, f, g, h)))


def midstate(header64: bytes) -> tuple[int, ...]:
    """Compute the SHA-256 midstate after the first 64-byte block."""
    if len(header64) != 64:
        raise ValueError("header64 must be 64 bytes")
    return compress(IV, header64)


def prep_header(raw80: bytes) -> tuple[tuple[int, ...], tuple[int, int, int], int]:
    """Split an 80-byte Bitcoin header into (midstate, tail words, nonce).

    ``tail`` are the three 32-bit words at bytes 64..76 (timestamp, bits, ...).
    """
    if len(raw80) != 80:
        raise ValueError("raw80 must be 80 bytes")
    mid = midstate(raw80[:64])
    tail = struct.unpack(">3I", raw80[64:76])
    nonce = int.from_bytes(raw80[76:80], "little")
    return mid, tail, nonce


def hash_one(mid: Sequence[int], tail: Sequence[int], nonce: int) -> tuple[int, ...]:
    """Compute SHA-256d of a header given its midstate, tail and nonce.

    Returns the 8 state words of the final digest (big-endian order, i.e.
    ``s[0]`` is the *least* significant 32 bits of the mining integer and
    ``s[7]`` is the *most* significant / mining-relevant prefix).
    """
    # first compression already done -> midstate in `mid`
    w = [0] * 16
    w[0], w[1], w[2] = tail[0], tail[1], tail[2]
    w[3] = bswap(nonce & 0xFFFFFFFF)
    w[4] = 0x80000000
    w[15] = 640
    s = compress(mid, struct.pack(">16I", *w))
    # second (padding) block
    w2 = list(s[:8]) + [0x80000000] + [0] * 6 + [256]
    # w2 has 16 entries already (8 + 1 + 6 + 1 = 16)
    s2 = compress(IV, struct.pack(">16I", *w2))
    return s2


def sha256d(data: bytes) -> bytes:
    """Standard double-SHA-256."""
    return hashlib.sha256(hashlib.sha256(data).digest()).digest()


def sha256(data: bytes) -> bytes:
    return hashlib.sha256(data).digest()
