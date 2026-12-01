from hashbias.sweep import correct_counts, sweep


def test_sweep_shape():
    import pathlib
    raw = (pathlib.Path(__file__).resolve().parents[1] / "examples" / "data" / "genesis_header.bin").read_bytes()
    res = sweep(raw, space_bits=10, thresholds=(4, 8, 10))
    assert res["n"] == 1 << 10
    assert set(res["counts"]) == {4, 8, 10}
    # total hits at threshold b ~ 2^(space_bits - b); at 10 bits, 10-bit threshold -> 1 hit expected
    assert res["counts"][10] >= 1  # real nonce guaranteed


def test_correct_counts():
    assert correct_counts(5) == 4
    assert correct_counts(5, has_real_nonce=False) == 5
    assert correct_counts(1) == 0


def test_sweep_monotonic():
    import pathlib
    raw = (pathlib.Path(__file__).resolve().parents[1] / "examples" / "data" / "genesis_header.bin").read_bytes()
    res = sweep(raw, space_bits=12, thresholds=(4, 8, 12))
    # lower threshold (fewer bits) -> more hits
    assert res["counts"][4] >= res["counts"][8] >= res["counts"][12]
