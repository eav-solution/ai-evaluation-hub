def test_password_hash_roundtrip():
    from app.security import hash_password, verify_password

    h = hash_password("hunter22")
    assert h != "hunter22"
    assert verify_password("hunter22", h)
    assert not verify_password("wrong", h)


def test_jwt_roundtrip():
    from app.security import create_access_token, decode_access_token

    token = create_access_token("user-123")
    assert decode_access_token(token) == "user-123"


def test_jwt_invalid_token_returns_none():
    from app.security import decode_access_token

    assert decode_access_token("garbage") is None


def test_fernet_roundtrip():
    from app.security import decrypt_secret, encrypt_secret

    enc = encrypt_secret("sk-abc123")
    assert enc != "sk-abc123"
    assert decrypt_secret(enc) == "sk-abc123"


def test_fernet_missing_or_bad_key_raises_clear_503(monkeypatch):
    import pytest
    from fastapi import HTTPException

    from app import security

    for key, problem in (("", "is not set"), ("not-a-key", "is not a valid")):
        monkeypatch.setattr(security.settings, "fernet_key", key)
        with pytest.raises(HTTPException, match=f"FERNET_KEY {problem}") as raised:
            security.encrypt_secret("x")
        assert raised.value.status_code == 503


def test_saving_a_connection_without_fernet_key_explains_why(
    client, auth_headers, monkeypatch
):
    from app import security

    workspace_id = client.get("/api/workspaces", headers=auth_headers).json()[0]["id"]
    monkeypatch.setattr(security.settings, "fernet_key", "")
    response = client.post(
        f"/api/workspaces/{workspace_id}/provider-connections",
        json={"connection_type": "openai", "api_key": "sk-test-1234567890"},
        headers=auth_headers,
    )
    assert response.status_code == 503
    assert "FERNET_KEY is not set" in response.json()["detail"]
