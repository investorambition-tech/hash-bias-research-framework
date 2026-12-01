"""Registry of hash algorithms supported by the framework."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from .hashes import sha256, sha256d


@dataclass
class HashAlgorithm:
    name: str
    digest: Callable[[bytes], bytes]
    double: bool = False


REGISTRY: dict[str, HashAlgorithm] = {
    "sha256": HashAlgorithm("sha256", sha256, False),
    "sha256d": HashAlgorithm("sha256d", sha256d, True),
}


def get(name: str) -> HashAlgorithm:
    if name not in REGISTRY:
        raise KeyError(f"unknown algorithm: {name}; available: {sorted(REGISTRY)}")
    return REGISTRY[name]


def register(name: str, algo: HashAlgorithm) -> None:
    REGISTRY[name] = algo
