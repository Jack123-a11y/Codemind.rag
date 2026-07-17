from backend.services.auth_service import hash_password, verify_password


def test_hash_password_produces_different_output_each_time():
    # Confirms bcrypt's random salt is actually working - if this ever
    # failed, it would mean two users with the same password would have
    # identical hashes, a real security regression.
    hash1 = hash_password("mypassword123")
    hash2 = hash_password("mypassword123")
    assert hash1 != hash2


def test_verify_password_accepts_correct_password():
    hashed = hash_password("correct-horse-battery-staple")
    assert verify_password("correct-horse-battery-staple", hashed) is True


def test_verify_password_rejects_wrong_password():
    hashed = hash_password("correct-horse-battery-staple")
    assert verify_password("wrong-password", hashed) is False


def test_verify_password_rejects_empty_string():
    hashed = hash_password("realpassword")
    assert verify_password("", hashed) is False
