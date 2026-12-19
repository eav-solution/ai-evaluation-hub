import pytest


def _ws(client, headers):
    return client.get("/api/workspaces", headers=headers).json()[0]["id"]


@pytest.fixture
def fake_discovery(monkeypatch):
    from app.routers import provider_connections

    calls = []

    def fake(base_url, api_key, **kw):
        calls.append({"base_url": base_url, "api_key": api_key})
        return ["chat-a", "chat-b", "embed-x"]

    monkeypatch.setattr(provider_connections, "discover_models", fake)
    return calls


def _no_key_material(payload, secret):
    text = repr(payload)
    assert secret not in text
    assert "encrypted_key" not in text


def test_create_native_openai(client, auth_headers):
    ws = _ws(client, auth_headers)
    resp = client.post(
        f"/api/workspaces/{ws}/provider-connections",
        json={"connection_type": "openai", "api_key": "sk-secret-1234"},
        headers=auth_headers,
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["connection_type"] == "openai"
    assert body["name"] == "OpenAI"
    assert body["has_key"] is True
    assert body["key_hint"] == "…1234"
    assert body["base_url"] is None
    _no_key_material(body, "sk-secret-1234")


def test_duplicate_native_409(client, auth_headers):
    ws = _ws(client, auth_headers)
    body = {"connection_type": "openai", "api_key": "sk-first-0001"}
    assert client.post(f"/api/workspaces/{ws}/provider-connections", json=body, headers=auth_headers).status_code == 201
    assert client.post(f"/api/workspaces/{ws}/provider-connections", json=body, headers=auth_headers).status_code == 409


def test_create_native_requires_key(client, auth_headers):
    ws = _ws(client, auth_headers)
    resp = client.post(
        f"/api/workspaces/{ws}/provider-connections",
        json={"connection_type": "anthropic"},
        headers=auth_headers,
    )
    assert resp.status_code == 422


def test_create_custom_connections(client, auth_headers, fake_discovery):
    ws = _ws(client, auth_headers)
    a = client.post(
        f"/api/workspaces/{ws}/provider-connections",
        json={
            "connection_type": "openai_compatible",
            "name": "Local Ollama",
            "base_url": "http://localhost:11434/v1/",
            "api_key": "sk-optional-9999",
        },
        headers=auth_headers,
    )
    assert a.status_code == 201
    assert a.json()["base_url"] == "http://localhost:11434/v1"  # trailing slash stripped
    assert a.json()["has_key"] is True
    _no_key_material(a.json(), "sk-optional-9999")

    b = client.post(
        f"/api/workspaces/{ws}/provider-connections",
        json={"connection_type": "openai_compatible", "name": "LM Studio", "base_url": "http://localhost:1234/v1"},
        headers=auth_headers,
    )
    assert b.status_code == 201
    assert b.json()["has_key"] is False
    assert b.json()["key_hint"] is None

    listed = client.get(f"/api/workspaces/{ws}/provider-connections", headers=auth_headers).json()
    assert {c["name"] for c in listed} == {"Local Ollama", "LM Studio"}


def test_duplicate_custom_name_case_insensitive_409(client, auth_headers, fake_discovery):
    ws = _ws(client, auth_headers)
    payload = {"connection_type": "openai_compatible", "name": "Gateway", "base_url": "http://h/v1"}
    assert client.post(f"/api/workspaces/{ws}/provider-connections", json=payload, headers=auth_headers).status_code == 201
    dup = {"connection_type": "openai_compatible", "name": "gateway", "base_url": "http://h2/v1"}
    assert client.post(f"/api/workspaces/{ws}/provider-connections", json=dup, headers=auth_headers).status_code == 409


def test_create_custom_discovery_failure_422_and_not_persisted(client, auth_headers, monkeypatch):
    from app.connections import DiscoveryUnreachable
    from app.routers import provider_connections

    def boom(base_url, api_key, **kw):
        raise DiscoveryUnreachable("Could not reach the model service")

    monkeypatch.setattr(provider_connections, "discover_models", boom)
    ws = _ws(client, auth_headers)
    resp = client.post(
        f"/api/workspaces/{ws}/provider-connections",
        json={"connection_type": "openai_compatible", "name": "Broken", "base_url": "http://h/v1"},
        headers=auth_headers,
    )
    assert resp.status_code == 422
    assert client.get(f"/api/workspaces/{ws}/provider-connections", headers=auth_headers).json() == []


def test_custom_connection_cap(client, auth_headers, fake_discovery, monkeypatch):
    from app.config import settings

    monkeypatch.setattr(settings, "max_custom_connections", 1)
    ws = _ws(client, auth_headers)
    first = client.post(
        f"/api/workspaces/{ws}/provider-connections",
        json={"connection_type": "openai_compatible", "name": "One", "base_url": "http://h/v1"},
        headers=auth_headers,
    )
    assert first.status_code == 201
    second = client.post(
        f"/api/workspaces/{ws}/provider-connections",
        json={"connection_type": "openai_compatible", "name": "Two", "base_url": "http://h2/v1"},
        headers=auth_headers,
    )
    assert second.status_code == 422


def test_patch_key_mutation_contract(client, auth_headers, fake_discovery):
    ws = _ws(client, auth_headers)
    conn = client.post(
        f"/api/workspaces/{ws}/provider-connections",
        json={"connection_type": "openai_compatible", "name": "C", "base_url": "http://h/v1", "api_key": "sk-old-0000"},
        headers=auth_headers,
    ).json()
    cid = conn["id"]

    # replace key
    replaced = client.patch(
        f"/api/workspaces/{ws}/provider-connections/{cid}",
        json={"api_key": "sk-new-key-5555"},
        headers=auth_headers,
    )
    assert replaced.status_code == 200
    assert replaced.json()["key_hint"] == "…5555"

    # both replacement and clear -> 422
    conflict = client.patch(
        f"/api/workspaces/{ws}/provider-connections/{cid}",
        json={"api_key": "sk-x-1111", "clear_api_key": True},
        headers=auth_headers,
    )
    assert conflict.status_code == 422

    # clear key on custom
    cleared = client.patch(
        f"/api/workspaces/{ws}/provider-connections/{cid}",
        json={"clear_api_key": True},
        headers=auth_headers,
    )
    assert cleared.status_code == 200
    assert cleared.json()["has_key"] is False


def test_patch_clear_key_on_native_rejected(client, auth_headers):
    ws = _ws(client, auth_headers)
    conn = client.post(
        f"/api/workspaces/{ws}/provider-connections",
        json={"connection_type": "openai", "api_key": "sk-native-0000"},
        headers=auth_headers,
    ).json()
    resp = client.patch(
        f"/api/workspaces/{ws}/provider-connections/{conn['id']}",
        json={"clear_api_key": True},
        headers=auth_headers,
    )
    assert resp.status_code == 422


def test_patch_custom_base_url_rediscovers(client, auth_headers, fake_discovery):
    ws = _ws(client, auth_headers)
    conn = client.post(
        f"/api/workspaces/{ws}/provider-connections",
        json={"connection_type": "openai_compatible", "name": "C", "base_url": "http://old/v1"},
        headers=auth_headers,
    ).json()
    fake_discovery.clear()
    resp = client.patch(
        f"/api/workspaces/{ws}/provider-connections/{conn['id']}",
        json={"base_url": "http://new/v1/"},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    assert resp.json()["base_url"] == "http://new/v1"
    assert fake_discovery[-1]["base_url"] == "http://new/v1"


def test_patch_base_url_never_carries_the_stored_key(client, auth_headers, fake_discovery):
    ws = _ws(client, auth_headers)
    conn = client.post(
        f"/api/workspaces/{ws}/provider-connections",
        json={
            "connection_type": "openai_compatible",
            "name": "C",
            "base_url": "http://old/v1",
            "api_key": "sk-old-secret",
        },
        headers=auth_headers,
    ).json()
    fake_discovery.clear()
    url = f"/api/workspaces/{ws}/provider-connections/{conn['id']}"

    refused = client.patch(url, json={"base_url": "http://new/v1"}, headers=auth_headers)
    assert refused.status_code == 422
    assert fake_discovery == []

    replaced = client.patch(
        url, json={"base_url": "http://new/v1", "api_key": "sk-new"}, headers=auth_headers
    )
    assert replaced.status_code == 200
    assert fake_discovery[-1] == {"base_url": "http://new/v1", "api_key": "sk-new"}
    cleared = client.patch(
        url, json={"base_url": "http://other/v1", "clear_api_key": True}, headers=auth_headers
    )
    assert cleared.status_code == 200
    assert fake_discovery[-1] == {"base_url": "http://other/v1", "api_key": None}


def test_key_rotation_cannot_overwrite_a_concurrent_destination_change(
    client, auth_headers, fake_discovery, db, monkeypatch
):
    from app.models import ProviderConnection
    from app.routers import provider_connections

    base = f"/api/workspaces/{_ws(client, auth_headers)}/provider-connections"
    old, new = "https://old.example/v1", "https://new.example/v1"
    connection = client.post(
        base,
        json={"connection_type": "openai_compatible", "name": "C",
              "base_url": old, "api_key": "old-key"},
        headers=auth_headers,
    ).json()
    url = f"{base}/{connection['id']}"

    # Another request commits between the first request's read and write.
    def discover(base_url, key):
        if base_url == old:
            assert key == "rotated-for-old"
            changed = client.patch(
                url, json={"base_url": new, "clear_api_key": True}, headers=auth_headers
            )
            assert changed.status_code == 200
        return ["chat"]

    monkeypatch.setattr(provider_connections, "discover_models", discover)
    rotated = client.patch(url, json={"api_key": "rotated-for-old"}, headers=auth_headers)
    assert rotated.status_code == 409
    saved = db.get(ProviderConnection, connection["id"])
    assert (saved.base_url, saved.encrypted_key) == (new, None)


def _custom_connection(client, auth_headers, base_url):
    base = f"/api/workspaces/{_ws(client, auth_headers)}/provider-connections"
    connection = client.post(
        base,
        json={"connection_type": "openai_compatible", "name": "C",
              "base_url": base_url, "api_key": "old-key"},
        headers=auth_headers,
    ).json()
    return f"{base}/{connection['id']}", connection["id"]


def test_destination_change_loses_to_a_concurrent_key_change(
    client, auth_headers, fake_discovery, db, monkeypatch
):
    from app.models import ProviderConnection
    from app.routers import provider_connections
    from app.security import decrypt_secret

    old, new = "https://old.example/v1", "https://new.example/v1"
    url, connection_id = _custom_connection(client, auth_headers, old)

    def discover(base_url, key):
        if base_url == new:
            rotated = client.patch(url, json={"api_key": "rotated"}, headers=auth_headers)
            assert rotated.status_code == 200
        return ["chat"]

    monkeypatch.setattr(provider_connections, "discover_models", discover)
    moved = client.patch(
        url, json={"base_url": new, "api_key": "new-key"}, headers=auth_headers
    )
    assert moved.status_code == 409
    saved = db.get(ProviderConnection, connection_id)
    assert saved.base_url == old
    assert decrypt_secret(saved.encrypted_key) == "rotated"


def test_update_returns_409_when_the_connection_is_deleted_meanwhile(
    client, auth_headers, fake_discovery, db, monkeypatch
):
    from app.models import ProviderConnection
    from app.routers import provider_connections

    url, connection_id = _custom_connection(client, auth_headers, "https://old.example/v1")

    def discover(base_url, key):
        assert client.delete(url, headers=auth_headers).status_code == 204
        return ["chat"]

    monkeypatch.setattr(provider_connections, "discover_models", discover)
    response = client.patch(url, json={"api_key": "rotated"}, headers=auth_headers)
    assert response.status_code == 409
    assert db.get(ProviderConnection, connection_id) is None


def test_models_endpoint(client, auth_headers, fake_discovery):
    ws = _ws(client, auth_headers)
    conn = client.post(
        f"/api/workspaces/{ws}/provider-connections",
        json={"connection_type": "openai_compatible", "name": "C", "base_url": "http://h/v1"},
        headers=auth_headers,
    ).json()
    resp = client.get(
        f"/api/workspaces/{ws}/provider-connections/{conn['id']}/models",
        headers=auth_headers,
    )
    assert resp.status_code == 200
    assert resp.json()["models"] == ["chat-a", "chat-b", "embed-x"]


def test_models_endpoint_native_422(client, auth_headers):
    ws = _ws(client, auth_headers)
    conn = client.post(
        f"/api/workspaces/{ws}/provider-connections",
        json={"connection_type": "openai", "api_key": "sk-native-0000"},
        headers=auth_headers,
    ).json()
    resp = client.get(
        f"/api/workspaces/{ws}/provider-connections/{conn['id']}/models",
        headers=auth_headers,
    )
    assert resp.status_code == 422


def test_delete_connection(client, auth_headers):
    ws = _ws(client, auth_headers)
    conn = client.post(
        f"/api/workspaces/{ws}/provider-connections",
        json={"connection_type": "openai", "api_key": "sk-del-0000"},
        headers=auth_headers,
    ).json()
    assert client.delete(f"/api/workspaces/{ws}/provider-connections/{conn['id']}", headers=auth_headers).status_code == 204
    assert client.get(f"/api/workspaces/{ws}/provider-connections", headers=auth_headers).json() == []


def test_nonmember_cannot_access(client, auth_headers):
    ws = _ws(client, auth_headers)
    token = client.post(
        "/api/auth/register",
        json={"email": "conn-intruder@example.com", "password": "password123"},
    ).json()["access_token"]
    resp = client.get(
        f"/api/workspaces/{ws}/provider-connections",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 404


def test_short_key_has_no_hint(client, auth_headers):
    ws = _ws(client, auth_headers)
    resp = client.post(
        f"/api/workspaces/{ws}/provider-connections",
        json={"connection_type": "openai", "api_key": "abcd"},
        headers=auth_headers,
    )
    assert resp.status_code == 201
    assert resp.json()["has_key"] is True
    assert resp.json()["key_hint"] is None


def test_native_connection_name_taken_by_custom_409(client, auth_headers, fake_discovery):
    ws = _ws(client, auth_headers)
    custom = {"connection_type": "openai_compatible", "name": "OpenAI", "base_url": "http://h/v1"}
    assert client.post(f"/api/workspaces/{ws}/provider-connections", json=custom, headers=auth_headers).status_code == 201
    native = {"connection_type": "openai", "api_key": "sk-native-key-0001"}
    resp = client.post(f"/api/workspaces/{ws}/provider-connections", json=native, headers=auth_headers)
    assert resp.status_code == 409
    assert resp.json()["detail"] == "A connection with this name already exists"
