import time
from backend.services.jwt_service import create_access_token, decode_access_token


def test_create_and_decode_token_roundtrip():
    token = create_access_token({"sub": "alice@example.com", "user_id": 1})
    payload = decode_access_token(token)

    assert payload is not None
    assert payload["sub"] == "alice@example.com"
    assert payload["user_id"] == 1


def test_decode_rejects_tampered_token():
    token = create_access_token({"sub": "alice@example.com"})
    tampered = token[:-5] + "aaaaa"

    assert decode_access_token(tampered) is None


def test_decode_rejects_garbage_string():
    assert decode_access_token("this-is-not-a-jwt-at-all") is None
