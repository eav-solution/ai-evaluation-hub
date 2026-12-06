from datetime import date

import pytest

from app.model_benchmarks import history
from app.model_benchmarks.catalog import CATALOG

STAGE_DATE = date(2026, 12, 6)

# Pinned per stage so a dropped or renamed history record fails loudly.
HISTORY_MODEL_IDS = {
    "minimax": {
        "abab6-5",
        "abab6-5s",
        "abab7-preview",
        "minimax-m1",
        "minimax-m1-40k",
        "minimax-m1-80k",
        "minimax-m2",
        "minimax-m2-1",
        "minimax-m2-5-highspeed",
        "minimax-m2-7-highspeed",
        "minimax-m2-her",
        "minimax-text-01",
        "minimax-vl-01",
        "synlogic-32b",
        "synlogic-7b",
        "synlogic-mix-3-32b",
    },
    "openai": {
        "babbage-002",
        "computer-use-preview-2025-03-11",
        "davinci-002",
        "gpt-3-5-turbo-0125",
        "gpt-3-5-turbo-0301",
        "gpt-3-5-turbo-0613",
        "gpt-3-5-turbo-1106",
        "gpt-3-5-turbo-16k-0613",
        "gpt-4-0125-preview",
        "gpt-4-0314",
        "gpt-4-0613",
        "gpt-4-1-2025-04-14",
        "gpt-4-1-mini-2025-04-14",
        "gpt-4-1-nano-2025-04-14",
        "gpt-4-1106-preview",
        "gpt-4-1106-vision-preview",
        "gpt-4-32k-0314",
        "gpt-4-32k-0613",
        "gpt-4-5-preview-2025-02-27",
        "gpt-4-turbo-2024-04-09",
        "gpt-4o-2024-05-13",
        "gpt-4o-2024-08-06",
        "gpt-4o-2024-11-20",
        "gpt-4o-audio-preview-2024-10-01",
        "gpt-4o-audio-preview-2024-12-17",
        "gpt-4o-mini-2024-07-18",
        "gpt-4o-mini-audio-preview-2024-12-17",
        "gpt-4o-mini-realtime-preview-2024-12-17",
        "gpt-4o-mini-search-preview-2025-03-11",
        "gpt-4o-realtime-preview-2024-10-01",
        "gpt-4o-realtime-preview-2024-12-17",
        "gpt-4o-search-preview-2025-03-11",
        "gpt-5-1-2025-11-13",
        "gpt-5-1-codex",
        "gpt-5-1-codex-max",
        "gpt-5-1-codex-mini",
        "gpt-5-2-2025-12-11",
        "gpt-5-2-codex",
        "gpt-5-2-pro-2025-12-11",
        "gpt-5-2025-08-07",
        "gpt-5-3-codex",
        "gpt-5-4-2026-03-05",
        "gpt-5-4-mini-2026-03-17",
        "gpt-5-4-nano-2026-03-17",
        "gpt-5-4-pro-2026-03-05",
        "gpt-5-5-2026-04-23",
        "gpt-5-5-pro-2026-04-23",
        "gpt-5-codex",
        "gpt-5-mini-2025-08-07",
        "gpt-5-nano-2025-08-07",
        "gpt-5-pro-2025-10-06",
        "gpt-6-1-sol",
        "gpt-6-astra",
        "gpt-6-sol",
        "gpt-oss-120b",
        "gpt-oss-20b",
        "o1-2024-12-17",
        "o1-mini-2024-09-12",
        "o1-preview-2024-09-12",
        "o1-pro-2025-03-19",
        "o3-2025-04-16",
        "o3-deep-research-2025-06-26",
        "o3-mini-2025-01-31",
        "o3-pro-2025-06-10",
        "o4-mini-2025-04-16",
        "o4-mini-deep-research-2025-06-26",
    },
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
