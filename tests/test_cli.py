import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_cli_version():
    r = subprocess.run([sys.executable, "-m", "hashbias.cli", "--version"],
                       check=False, capture_output=True, text=True, cwd=ROOT,
                       env={**os.environ, "PYTHONPATH": str(ROOT / "src")})
    if r.returncode != 0:
        r = subprocess.run(["hashbias", "--version"], capture_output=True, text=True, cwd=ROOT, check=False)
    assert r.returncode == 0
    assert "0.1.0" in r.stdout


def test_cli_demo():
    r = subprocess.run([sys.executable, "-m", "hashbias.cli", "demo", "--space-bits", "8"],
                       check=False, capture_output=True, text=True, cwd=ROOT,
                       env={**os.environ, "PYTHONPATH": str(ROOT / "src")})
    assert r.returncode == 0, r.stderr
    assert "{" in r.stdout
