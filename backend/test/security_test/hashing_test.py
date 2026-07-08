from security.auth import hash_password, verify_password


def test_encrypt_password_is_not_plaintext():
    result: str = hash_password("password")
    assert result != "password"


def test_random_salt():
    hash1: str = hash_password("password")
    hash2: str = hash_password("password")

    assert hash1 != hash2


def test_verify_password():
    hashed = hash_password("password")
    assert verify_password("password", hashed)
