# Changelog

## 0.1.0 (initial)

- Initial release.
- SHA-256 / SHA-256d primitives (CPU), verified against hashlib.
- Exact nonce sweep (CPU, configurable space).
- Corrected-count helper.
- Statistical helpers (Holm, BH, Poisson SF, variance ratio, CI).
- Byte-class and bit density.
- Nonce feature extraction and bias rates.
- Forensics helpers (z-score flags, pool fingerprints).
- Pluggable algorithm registry.
- CLI: `sweep`, `features`, `demo`.
- Tests: hashes, sweep, stats, density, bias, CLI.
- CI: GitHub Actions (Python 3.10/3.11/3.12).
