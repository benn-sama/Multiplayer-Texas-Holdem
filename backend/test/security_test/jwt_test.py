from pytest import raises, fixture
from fastapi import HTTPException
from security.auth import create_access_token, ALGORITHM, require_valid_token
from jose import jwt
from types import SimpleNamespace


@fixture
def fake_secret(monkeypatch):
    monkeypatch.setattr("security.auth.get_secret", lambda key: "test-secret")


def test_token_creation(fake_secret):
    token = create_access_token(42)
    payload = jwt.decode(token, "test-secret", ALGORITHM)
    assert payload["sub"] == "42"
    assert "exp" in payload


def test_valid_token(fake_secret):
    token1 = create_access_token(1)
    creds = SimpleNamespace(credentials=token1)
    require_valid_token(creds)

    missing_creds = SimpleNamespace(credentials="invalid token here")
    with raises(HTTPException) as exc_info:
        require_valid_token(missing_creds)

    assert exc_info.value.status_code == 401
