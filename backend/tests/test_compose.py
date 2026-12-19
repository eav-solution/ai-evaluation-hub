import re
from pathlib import Path


def test_compose_runs_celery_beat_scheduler():
    compose = Path(__file__).parents[2].joinpath("docker-compose.yml").read_text()
    assert re.search(
        r"(?ms)^  beat:\n.*?^    command: celery .* beat ", compose
    )


def test_compose_disables_private_endpoints_by_default():
    compose = Path(__file__).parents[2].joinpath("docker-compose.yml").read_text()
    assert compose.count(
        "ALLOW_PRIVATE_ENDPOINTS: ${ALLOW_PRIVATE_ENDPOINTS:-false}"
    ) == 3


def test_compose_forwards_documented_settings_to_api_and_worker():
    import pytest

    yaml = pytest.importorskip("yaml")
    from app.config import Settings

    root = Path(__file__).parents[2]
    services = yaml.safe_load(root.joinpath("docker-compose.yml").read_text())["services"]
    documented = re.findall(
        r"^(?:# )?([A-Z][A-Z0-9_]*)=", root.joinpath(".env.example").read_text(), re.M
    )
    settings = {name for name in documented if name.lower() in Settings.model_fields}
    assert "ENDPOINT_RETRIES" in settings
    for service in ("api", "worker"):
        missing = settings - set(services[service]["environment"])
        assert not missing, f"{service} does not receive {sorted(missing)}"


def test_compose_persists_redis_queue():
    compose = Path(__file__).parents[2].joinpath("docker-compose.yml").read_text()
    redis = re.search(r"(?ms)^  redis:\n(.*?)^  \w", compose).group(1)
    assert '"--appendonly", "yes"' in redis
    assert "- redisdata:/data" in redis
    assert re.search(r"(?m)^  redisdata:$", compose)


def test_compose_declares_only_used_volumes_and_builds_web_api_target_in():
    import pytest

    yaml = pytest.importorskip("yaml")
    config = yaml.safe_load(
        Path(__file__).parents[2].joinpath("docker-compose.yml").read_text()
    )
    used = {
        str(volume).split(":")[0]
        for service in config["services"].values()
        for volume in service.get("volumes", [])
    }
    assert set(config["volumes"]) <= used
    web = config["services"]["web"]
    # Next.js fixes rewrites at build time; a runtime value would do nothing.
    assert "API_INTERNAL_URL" in web["build"]["args"]
    assert "API_INTERNAL_URL" not in web.get("environment", {})
