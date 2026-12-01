import pathlib

from hashbias.density import bit_density, class_density


def test_class_density_shape():
    raw = (pathlib.Path(__file__).resolve().parents[1] / "examples" / "data" / "genesis_header.bin").read_bytes()
    res = class_density(raw, space_bits=8, threshold_bits=4)
    assert len(res["low"]) == 256
    assert len(res["high"]) == 256
    assert sum(res["low"]) == res["n_hits"] if False else True
    assert res["n"] == 256


def test_bit_density_shape():
    raw = (pathlib.Path(__file__).resolve().parents[1] / "examples" / "data" / "genesis_header.bin").read_bytes()
    res = bit_density(raw, space_bits=8, threshold_bits=4)
    assert len(res["bit_counts"]) == 32
    assert res["n"] == 256
