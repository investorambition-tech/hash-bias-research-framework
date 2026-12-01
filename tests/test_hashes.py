import hashlib

from hashbias.hashes import bswap, hash_one, prep_header, sha256d


def _genesis():
    import pathlib
    p = pathlib.Path(__file__).resolve().parents[1] / "examples" / "data" / "genesis_header.bin"
    return p.read_bytes()


def test_hash_one_matches_hashlib_genesis():
    raw = _genesis()
    mid, tail, nonce = prep_header(raw)
    words = hash_one(mid, tail, nonce)
    digest = sha256d(raw)
    expected = [int.from_bytes(digest[i * 4:(i + 1) * 4], "big") for i in range(8)]
    assert words == tuple(expected)


def test_hash_one_matches_hashlib_random_nonce():
    raw = _genesis()
    mid, tail, _ = prep_header(raw)
    for n in (0, 1, 42, 0xFFFFFFFF, 123456789):
        w = hash_one(mid, tail, n)
        hdr = bytearray(raw)
        hdr[76:80] = n.to_bytes(4, "little")
        d = sha256d(bytes(hdr))
        exp = [int.from_bytes(d[i * 4:(i + 1) * 4], "big") for i in range(8)]
        assert w == tuple(exp), (n, w, exp)


def test_genesis_real_nonce_has_mining_prefix_zero():
    raw = _genesis()
    mid, tail, nonce = prep_header(raw)
    words = hash_one(mid, tail, nonce)
    assert words[7] == 0  # top 32 bits of LE integer


def test_bswap_roundtrip():
    for x in (0, 1, 0x12345678, 0xFFFFFFFF):
        assert bswap(bswap(x)) == x


def test_sha256d_matches_hashlib():
    data = b"abc"
    assert sha256d(data) == hashlib.sha256(hashlib.sha256(data).digest()).digest()
