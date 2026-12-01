# Hash Bias Research Framework (hashbias)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](pyproject.toml)

Open-source Python framework for testing hash functions (SHA-256, SHA-256d, and
extensible) for exploitable bias. Extracted from the
[bitcoin-bias-research](https://github.com/investorambition-tech/bitcoin-bias-research)
study, which performed 16.53 trillion hashes and found no detectable bias —
but the *tools* are reusable for any hash function.

## Status

Alpha (0.1.0). CPU reference implementation is tested against `hashlib`. CUDA
paths are optional and not exercised in CI (no GPU runner).

## Install

```bash
pip install hashbias            # core (numpy, scipy)
pip install "hashbias[cuda]"    # + numba (GPU sweeps)
pip install "hashbias[data]"    # + pandas, pyarrow
pip install "hashbias[dev]"     # + pytest, ruff, build
```

From source:

```bash
git clone https://github.com/investorambition-tech/hash-bias-research-framework
cd hash-bias-research-framework
pip install -e ".[dev]"
```

## Quick start

```python
from pathlib import Path
from hashbias.hashes import prep_header, hash_one, sha256d
from hashbias.sweep import sweep, correct_counts

raw = Path("examples/data/genesis_header.bin").read_bytes()
mid, tail, nonce = prep_header(raw)

# 1. Independent verification against hashlib
words = hash_one(mid, tail, 0)
digest = sha256d(raw[:76] + (0).to_bytes(4, "little"))
assert words == tuple(int.from_bytes(digest[i*4:(i+1)*4], "big") for i in range(8))

# 2. Tiny exact sweep (2^12 space, CPU)
res = sweep(raw, space_bits=12, thresholds=(4, 8, 12))
print(res["counts"])            # e.g. {4: ..., 8: ..., 12: ...}
print("corrected 12-bit:", correct_counts(res["counts"][12]))

# 3. Nonce features
from hashbias.bias import nonce_features, bit7_rate
print(nonce_features(nonce))
```

CLI:

```bash
hashbias demo --space-bits 8
hashbias sweep examples/data/genesis_header.bin --space-bits 10 --correct
hashbias features 0,2083236893,4294967295
```

## What is included (tested)

- **Hashes:** `sha256`, `sha256d`, SHA-256 compression, midstate, header prep, `hash_one` (CPU) — verified against `hashlib` on the genesis block and random nonces.
- **Sweeps:** exact nonce enumeration (CPU, `space_bits` configurable), `correct_counts` (subtract the guaranteed real-nonce hit).
- **Stats:** Holm, Benjamini-Hochberg, Poisson SF, variance ratio, Poisson 95% CI.
- **Density:** byte-class and bit density (CPU).
- **Bias:** nonce feature extraction (`bit7`, `low8`, `small20`, popcount, trailing zeros, ...), rates.
- **Forensics:** rolling z-score change-point flags, pool fingerprints.
- **Algorithms registry:** pluggable hash algorithms (`sha256`, `sha256d`).

## What is NOT included yet (planned)

- CUDA exact sweeps (use the study repo's `src/03_exact_sweep.py`).
- SMT (z3/cvc5) boundary analysis.
- Neural distinguishers.
- Causal cleaning / ML pipelines.
- Advanced forensics (wavelet, clustering).
- Full 9.476T density scan (see study repo + `V5_COMPLETE.zip`).

These remain in the
[bitcoin-bias-research](https://github.com/investorambition-tech/bitcoin-bias-research)
study repository. The framework provides the *reusable primitives*.

## Hash endianness note

The mining-relevant prefix is the *last* 32-bit word (`s[7]`) of the
internal digest, not the first (`s[0]`). An earlier draft of the study used
`s[0]` (wrong word); the published results were produced with `s[7]`. See
the study's `CORRECTIONS.md`.

## Tests

```bash
pip install -e ".[dev]"
pytest -q
```

All tests run on CPU. CUDA code paths are not exercised in CI.

## Documentation

- [CONTRIBUTING.md](CONTRIBUTING.md) — how to contribute.
- [examples/quickstart.py](examples/quickstart.py) — runnable demo.

## CI

A GitHub Actions workflow is provided at `docs/github-actions-ci.yml`. To enable
it, move that file to `.github/workflows/ci.yml` (requires a token with the
`workflow` scope). Tests run on Python 3.10/3.11/3.12.

If you use this framework, please cite the underlying study:

> Reverse Learning Study — Bitcoin Nonce Bias Analysis (2026). MIT License.
> https://github.com/investorambition-tech/bitcoin-bias-research

## License

MIT. See [LICENSE](LICENSE).
