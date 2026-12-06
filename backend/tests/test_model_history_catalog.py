from datetime import date

import pytest

from app.model_benchmarks import history
from app.model_benchmarks.catalog import CATALOG

STAGE_DATE = date(2026, 12, 6)

# Pinned per stage so a dropped or renamed history record fails loudly.
HISTORY_MODEL_IDS = {
    "xai": {
        "grok-1",
        "grok-2",
        "grok-2-1212",
        "grok-2-vision-1212",
        "grok-3",
        "grok-3-mini",
        "grok-4-0709",
        "grok-4-1-fast",
        "grok-4-fast",
        "grok-beta",
        "grok-code-fast-1",
    },
}


@pytest.mark.parametrize("provider_id", sorted(HISTORY_MODEL_IDS))
def test_history_stage_models_are_present_and_archived(provider_id):
    models = {model.id: model for model in CATALOG.models}
    history_ids = {model.id for model in history.MODELS if model.provider_id == provider_id}

    assert history_ids == HISTORY_MODEL_IDS[provider_id]
    for model_id in history_ids:
        assert models[model_id].archived_at == STAGE_DATE
        assert "at release" in models[model_id].tier_reason.lower()


def test_history_scores_never_touch_current_models():
    current = {model.id for model in CATALOG.models if model.archived_at is None}
    assert not {score.model_id for score in history.SCORES} & current


def test_history_ships_only_scored_legacy_benchmarks():
    scored = {score.benchmark_id for score in CATALOG.scores}
    assert all(benchmark.id in scored for benchmark in history.BENCHMARKS)
