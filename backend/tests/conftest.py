import os
import re

import pytest
from cryptography.fernet import Fernet
from fastapi.testclient import TestClient
from sqlalchemy.engine import make_url

os.environ["DATABASE_URL"] = os.environ.get(
    "TEST_DATABASE_URL",
    "postgresql+psycopg://postgres:postgres@localhost:5432/evalhub_test",
)


def require_test_database(url: str) -> None:
    """Every test drops all tables, so never point the suite at a real database."""
    # "test" as a whole underscore-separated word: evalhub_test, evalhub_test_g1.
    if not re.search(r"(^|_)test(_|$)", make_url(url).database or ""):
        raise RuntimeError(
            f"Refusing to run tests against database {make_url(url).database!r}: "
            'TEST_DATABASE_URL must name a database with "test" as a word, e.g. evalhub_test'
        )


require_test_database(os.environ["DATABASE_URL"])
os.environ.setdefault("JWT_SECRET", "test-secret-" + "x" * 52)
os.environ.setdefault("FERNET_KEY", Fernet.generate_key().decode())
os.environ.setdefault("CELERY_TASK_ALWAYS_EAGER", "true")


@pytest.fixture(scope="session", autouse=True)
def _dispose_engine():
    yield
    from app.db import engine

    engine.dispose()


@pytest.fixture(autouse=True)
def _db():
    from app.db import Base, engine
    import app.models  # noqa: F401

    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield


@pytest.fixture
def db():
    from app.db import SessionLocal

    session = SessionLocal()
    yield session
    session.close()


@pytest.fixture
def client():
    from app.main import app

    return TestClient(app)


@pytest.fixture
def auth_headers(client):
    resp = client.post(
        "/api/auth/register",
        json={"email": "test@example.com", "password": "password123"},
    )
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def object_store(monkeypatch):
    from app import storage

    objects = {}
    monkeypatch.setattr(storage, "put_object", objects.__setitem__)
    monkeypatch.setattr(storage, "get_object", objects.__getitem__)
    monkeypatch.setattr(storage, "delete_object", objects.__delitem__)
    return objects


@pytest.fixture
def public_dns(monkeypatch):
    """Resolve every host to one public address, for tests using fake hosts."""
    import socket

    from app import endpoints

    monkeypatch.setattr(
        endpoints.socket,
        "getaddrinfo",
        lambda *args, **kwargs: [
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", 443))
        ],
    )


@pytest.fixture
def wait_for_lock_wait():
    """Wait until some session in the test database is blocked on a lock.

    Lets a test pin an interleaving: hold a row lock in one session, start
    the code under test, and release only once it is provably waiting."""
    import time

    from sqlalchemy import text

    from app.db import engine

    def wait(timeout: float = 10.0) -> None:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            # A fresh connection each time: pg_stat_activity is a
            # per-transaction snapshot.
            with engine.connect() as conn:
                waiting = conn.execute(
                    text(
                        "SELECT count(*) FROM pg_stat_activity "
                        "WHERE datname = current_database() "
                        "AND wait_event_type = 'Lock'"
                    )
                ).scalar()
            if waiting:
                return
            time.sleep(0.01)
        raise AssertionError("No session waited on a lock")

    return wait
