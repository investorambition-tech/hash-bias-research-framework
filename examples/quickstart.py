"""Quickstart: verify SHA-256d midstate against hashlib, then run a tiny sweep."""
from pathlib import Path

from hashbias.hashes import prep_header, hash_one, sha256d
from hashbias.sweep import sweep, correct_counts
from hashbias.bias import nonce_features, bit7_rate

HERE = Path(__file__).resolve().parent
header = (HERE / "data" / "genesis_header.bin").read_bytes()
mid, tail, nonce = prep_header(header)

# 1. Independent verification against hashlib
words = hash_one(mid, tail, 0)
digest = sha256d(header[:76] + (0).to_bytes(4, "little"))
expected = [int.from_bytes(digest[i * 4:(i + 1) * 4], "big") for i in range(8)]
assert words == tuple(expected), "hash_one mismatch"
print("hash_one matches hashlib: OK")

# 2. Tiny exact sweep (2^12 space) on the mining-relevant word
res = sweep(header, space_bits=12, thresholds=(4, 8, 12))
print("sweep counts:", res["counts"])
print("corrected 12-bit:", correct_counts(res["counts"][12]))

# 3. Nonce features
feats = [nonce_features(n) for n in (0, nonce, 0xFFFFFFFF)]
print("bit7 rate (genesis real nonce):", bit7_rate([nonce]))
print("done")
