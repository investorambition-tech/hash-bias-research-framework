# Contributing to hashbias

Thank you for considering a contribution.

## Development setup

```bash
git clone https://github.com/investorambition-tech/hash-bias-research-framework
cd hash-bias-research-framework
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux/macOS
pip install -e ".[dev]"
```

## Running tests

```bash
pytest -q
ruff check src tests
```

All tests must pass on CPU. CUDA code paths are optional and should be
guarded with `pytest.importorskip("numba")`.

## Style

- Python 3.10+.
- Type hints where practical.
- Small, focused functions with docstrings.
- No new dependencies without discussion.

## Adding a hash algorithm

Register it in `src/hashbias/algorithms.py`:

```python
from hashbias.algorithms import HashAlgorithm, register
register("myhash", HashAlgorithm("myhash", my_digest_func, double=False))
```

## Pull requests

- One logical change per PR.
- Include tests for new functionality.
- Update README/CHANGELOG if user-facing.
- Do not weaken existing tests to make new code pass.

## Code of conduct

Be respectful. This is a research tool; correctness matters more than features.
