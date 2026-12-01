from hashbias.stats import ci_poisson, holm, variance_ratio


def test_holm_basic():
    p = [0.01, 0.02, 0.03]
    adj = holm(p)
    assert all(a >= b for a, b in zip(adj, p))  # adjusted >= raw
    assert max(adj) <= 1.0


def test_holm_single():
    assert holm([0.5]) == [0.5]


def test_ci_poisson_matches_reviewer():
    # 24-bit: 255580/256000, variance_ratio 1.017
    low, high = ci_poisson(255580, 256000, variance_ratio=1.0)
    assert round(low * 100, 2) == -0.55
    assert round(high * 100, 2) == 0.22


def test_variance_ratio():
    vr = variance_ratio([10, 12, 8, 11], [10, 10, 10, 10])
    assert vr > 0
