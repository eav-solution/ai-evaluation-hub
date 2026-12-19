import pytest
from pydantic import ValidationError


def test_settings_reads_env(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://u:p@h:5432/db")
    monkeypatch.setenv("JWT_SECRET", "s" * 32)
    from app.config import Settings

    s = Settings()
    assert s.database_url == "postgresql+psycopg://u:p@h:5432/db"
    assert s.jwt_secret == "s" * 32
    assert s.jwt_expire_minutes == 1440


@pytest.mark.parametrize("secret", [None, "dev-secret-change-me", "x" * 31])
def test_settings_refuse_a_missing_or_weak_jwt_secret(monkeypatch, secret):
    from app.config import Settings

    if secret is None:
        monkeypatch.delenv("JWT_SECRET", raising=False)
    else:
        monkeypatch.setenv("JWT_SECRET", secret)
    with pytest.raises(ValidationError, match="JWT_SECRET|jwt_secret"):
        Settings(_env_file=None)


def test_compose_keeps_data_services_local_and_secrets_out_of_the_file():
    from pathlib import Path

    yaml = pytest.importorskip("yaml")
    path = Path(__file__).parents[2] / "docker-compose.yml"
    if not path.exists():
        pytest.skip("docker-compose.yml is not mounted here")
    services = yaml.safe_load(path.read_text())["services"]
    for name in ("postgres", "redis", "minio"):
        for port in services[name].get("ports", []):
            assert str(port).startswith("127.0.0.1:"), (name, port)
    text = path.read_text()
    assert "dev-secret-change-me" not in text
    assert text.count("JWT_SECRET: ${JWT_SECRET:?") == 3
    # Without it, saving a provider key fails; refuse to start instead.
    assert text.count("FERNET_KEY: ${FERNET_KEY:?") == 3


def test_test_suite_refuses_non_test_database():
    from conftest import require_test_database

    with pytest.raises(RuntimeError, match="evalhub"):
        require_test_database("postgresql+psycopg://u:p@localhost:5432/evalhub")
    for name in ("contest", "evalhub_testing", "latest_prod"):
        with pytest.raises(RuntimeError):
            require_test_database(f"postgresql+psycopg://u:p@localhost:5432/{name}")
    for name in ("evalhub_test", "evalhub_test_g1", "evalhub_test_g4", "test_evalhub"):
        require_test_database(f"postgresql+psycopg://u:p@localhost:5432/{name}")
