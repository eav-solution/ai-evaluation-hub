from app.model_benchmarks import CATALOG
from app.model_benchmarks.private_catalog import PRIVATE_CATALOG
from app.model_benchmarks.types import PrivateBenchmarkCatalog
from app.model_benchmarks.validation import validate_private_catalog


def test_model_benchmarks_requires_login(client):
    response = client.get("/api/model-benchmarks")

    assert response.status_code == 401


def test_model_benchmarks_returns_normalized_global_catalog(client, auth_headers):
    response = client.get("/api/model-benchmarks", headers=auth_headers)

    assert response.status_code == 200
    payload = response.json()
    assert payload["catalog_version"]
    assert payload["last_verified_at"]
    assert len(payload["providers"]) == 12
    assert len(payload["models"]) == len(CATALOG.models)
    assert payload["benchmarks"]
    assert payload["scores"]
    assert all(model["display_name"] for model in payload["models"])
    assert all(score["source"]["url"].startswith("https://") for score in payload["scores"])
    for key in ("models", "benchmarks"):
        assert all("archived_at" in item for item in payload[key])
        assert any(item["archived_at"] for item in payload[key])


def test_private_benchmarks_requires_login(client):
    assert client.get("/api/model-benchmarks/private").status_code == 401


def test_private_benchmarks_returns_shipped_catalog(client, auth_headers):
    payload = client.get("/api/model-benchmarks/private", headers=auth_headers).json()
    assert payload["configurations"] and payload["results"]
    assert len(payload["results"]) == len(PRIVATE_CATALOG.results)
    assert payload["last_updated_at"] == PRIVATE_CATALOG.last_updated_at.isoformat()
    validate_private_catalog(PrivateBenchmarkCatalog.model_validate(payload), CATALOG)
