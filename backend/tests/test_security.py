from app.security import hash_password, verify_password, digest
def test_password_hash_is_not_plaintext():
    hashed=hash_password("A-long-passphrase-123!")
    assert hashed != "A-long-passphrase-123!"
    assert verify_password("A-long-passphrase-123!",hashed)
    assert not verify_password("wrong",hashed)
def test_digest_is_deterministic():
    assert digest("token") == digest("token")
    assert digest("token") != digest("other")
