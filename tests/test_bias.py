from hashbias.bias import bit7_rate, low8_zero_rate, nonce_features, small20_rate


def test_nonce_features_keys():
    f = nonce_features(0)
    assert f["bit7"] == 0
    assert f["is_zero"] == 1
    assert f["popcount"] == 0


def test_bit7_rate_genesis():
    # genesis real nonce low byte is 0x1D -> bit7 = 0
    assert bit7_rate([2083236893]) == 0.0


def test_low8_zero_rate():
    assert low8_zero_rate([0, 1, 2]) == 1 / 3


def test_small20_rate():
    assert small20_rate([0, (1 << 20) - 1, 1 << 20]) == 2 / 3
