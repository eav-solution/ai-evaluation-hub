from datetime import date

from app.model_benchmarks import history

from app.model_benchmarks.catalog import (
    CATALOG,
    DEEP_SWE_11_SOURCE,
    DEEPSEEK_V41_FLASH_1017,
    DEEPSEEK_V41_FLASH_CARD,
    META_MUSE_SPARK,
    META_MUSE_WONDER,
    MINIMAX_M31_FLASH,
    MOONSHOT_K3,
    MOONSHOT_K26,
    MOONSHOT_K31_PRO,
    OPENAI_GPT_6_SOL_LUNA,
    OPENAI_GPT_63_ASTRA,
    OPENAI_GPT_63_SYSTEM_CARD,
    QWEN_38_FLASH_NEXT,
    TERMINAL_BENCH_30_SOURCE,
    XAI_GROK_46,
    XAI_GROK_47,
    ZAI_GLM_53,
    ZAI_GLM_53_DOCS,
    ZAI_GLM_53_FLASH_DOCS,
)
from app.model_benchmarks.types import (
    Availability,
    BenchmarkTrack,
    ModelTier,
    Modality,
    PriceState,
    WeightsStatus,
)
from app.model_benchmarks.validation import APPROVED_PROVIDER_IDS, HISTORY_ONLY_PROVIDER_IDS, validate_catalog


CANONICAL_BENCHMARKS = {
    "swe-bench-pro": (
        "SWE-bench Pro",
        "https://labs.scale.com/leaderboard/swe_bench_pro_public",
    ),
    "terminal-bench-2-1": (
        "Terminal-Bench 2.1",
        "https://www.tbench.ai/news/terminal-bench-2-1",
    ),
    "charxiv": ("CharXiv", "https://charxiv.github.io/"),
    "mmmu-pro": ("MMMU-Pro", "https://github.com/MMMU-Benchmark/MMMU"),
    "mmmu-pro-tools": (
        "MMMU-Pro (Tools)",
        "https://github.com/MMMU-Benchmark/MMMU",
    ),
}

CANONICAL_SCORE_VALUES = {
    ("kimi-k2-6", "swe-bench-pro"): 58.6,
    ("qwen3-8-flash", "swe-bench-pro"): 62.5,
    ("qwen3-8-27b", "swe-bench-pro"): 61.7,
    ("qwen3-7-plus", "swe-bench-pro"): 55.8,
    ("qwen3-8-27b", "terminal-bench-2-1"): 73.0,
    ("glm-5-3-flash", "terminal-bench-2-1"): 84.3,
    ("glm-5-3", "terminal-bench-2-1"): 88.2,
    ("kimi-k3", "terminal-bench-2-1"): 88.3,
    ("muse-spark-1-3", "terminal-bench-2-1"): 88.8,
    ("deepseek-v4-pro", "terminal-bench-2-1"): 87.9,
    ("kimi-k3-1-pro", "charxiv"): 89.0,
    ("kimi-k3", "charxiv"): 91.3,
    ("kimi-k2-6", "charxiv"): 86.7,
    ("qwen3-8-flash", "charxiv"): 84.6,
    ("minimax-m3-1-flash", "charxiv"): 82.5,
    ("qwen3-8-27b", "charxiv"): 83.7,
    ("qwen3-7-plus", "charxiv"): 85.8,
    ("glm-5-3-flash", "charxiv"): 89.4,
    ("kimi-k2-6", "mmmu-pro"): 79.4,
    ("kimi-k2-6", "mmmu-pro-tools"): 80.1,
    ("kimi-k3-1-pro", "mmmu-pro"): 84.1,
    ("kimi-k3", "mmmu-pro"): 81.6,
    ("kimi-k3-1-pro", "mmmu-pro-tools"): 90.0,
    ("kimi-k3", "mmmu-pro-tools"): 83.4,
    ("muse-glimmer-1-5", "mmmu-pro"): 80.0,
}

CURRENT_MODEL_IDS = frozenset(
    {
        "claude-fable-5-2",
        "claude-haiku-5-5",
        "claude-opus-5-5",
        "claude-sonnet-5-5",
        "deepseek-v3-2",
        "deepseek-v4-1-flash",
        "deepseek-v4-pro",
        "gemini-4-carbon",
        "gemini-4-hydrogen",
        "gemini-4-neon",
        "gemini-helium",
        "glm-5-3",
        "glm-5-3-flash",
        "glm-5-4",
        "gpt-6-2-sol",
        "gpt-6-3-astra",
        "gpt-6-luna",
        "grok-4-20-multi-agent",
        "grok-4-6",
        "grok-4-7",
        "kimi-k2-6",
        "kimi-k3",
        "kimi-k3-1-pro",
        "minimax-m3",
        "minimax-m3-1-flash",
        "minimax-m4",
        "muse-ember-1-1",
        "muse-glimmer-1-5",
        "muse-spark-1-3",
        "muse-wonder",
        "qwen3-7-plus",
        "qwen3-8-27b",
        "qwen3-8-flash",
        "qwen4-35b-a3b",
        "qwen4-max",
    }
)

RESTORED_MODEL_IDS = frozenset(
    {
        "claude-haiku-4-5",
        "claude-opus-4-8",
        "claude-sonnet-5",
        "deepseek-v4-flash",
        "gemini-3-1-flash-lite",
        "gemini-3-1-pro",
        "gemini-3-5-flash",
        "glm-4-5-air",
        "glm-5-1",
        "glm-5-2",
        "gpt-5-6-luna",
        "gpt-5-6-sol",
        "gpt-5-6-terra",
        "grok-4-3",
        "grok-4-5",
        "kimi-k2-5",
        "kimi-k2-7-code",
        "llama-3-2-3b-instruct",
        "llama-4-maverick",
        "llama-4-scout",
        "minimax-m2-5",
        "minimax-m2-7",
        "qwen3-6-flash",
        "qwen3-6-plus",
        "qwen3-7-max",
    }
)
RENAMED = {
    "deep-swe-1-1-openai-release-table": "deep-swe-1-1",
    "swe-bench-verified-anthropic-scaffold": "swe-bench-verified",
}


CURRENT_ROSTER = {
    "openai": ("gpt-6-3-astra", "gpt-6-2-sol", "gpt-6-luna"),
    "anthropic": (
        ("claude-fable-5-2", "claude-opus-5-5"),
        "claude-sonnet-5-5",
        "claude-haiku-5-5",
    ),
    "google": ("gemini-4-carbon", "gemini-4-neon", ("gemini-4-hydrogen", "gemini-helium")),
    "meta": ("muse-wonder", "muse-spark-1-3", ("muse-ember-1-1", "muse-glimmer-1-5")),
    "xai": ("grok-4-7", "grok-4-6", "grok-4-20-multi-agent"),
    "zai": ("glm-5-4", "glm-5-3", "glm-5-3-flash"),
    "alibaba": (
        "qwen4-max",
        "qwen3-7-plus",
        ("qwen3-8-flash", "qwen3-8-27b", "qwen4-35b-a3b"),
    ),
    "deepseek": ("deepseek-v4-pro", "deepseek-v4-1-flash", "deepseek-v3-2"),
    "moonshot": ("kimi-k3-1-pro", "kimi-k3", "kimi-k2-6"),
    "minimax": ("minimax-m4", "minimax-m3", "minimax-m3-1-flash"),
}


def _band_prices(model_id: str) -> list[tuple[float | None, float | None, float | None]]:
    model = next(model for model in CATALOG.models if model.id == model_id)
    return [
        (
            band.input.usd_per_million,
            band.cached_input.usd_per_million,
            band.output.usd_per_million,
        )
        for band in model.pricing.bands
    ]


def test_shipped_catalog_uses_canonical_benchmark_columns_and_official_sources():
    benchmarks = {
        benchmark.id: benchmark
        for benchmark in CATALOG.benchmarks
        if benchmark.id in CANONICAL_BENCHMARKS
    }

    assert {
        benchmark_id: (benchmark.display_name, str(benchmark.official_source.url))
        for benchmark_id, benchmark in benchmarks.items()
    } == CANONICAL_BENCHMARKS
    assert all(
        benchmark.official_source.provider_id is None
        for benchmark in benchmarks.values()
    )
    for benchmark_id in ("swe-bench-pro", "terminal-bench-2-1", "charxiv"):
        assert any(
            "not strictly apples-to-apples" in limitation
            for limitation in benchmarks[benchmark_id].info.limitations
        )


def test_canonical_metric_scores_preserve_values_sources_and_setups():
    scores = {
        (score.model_id, score.benchmark_id): score
        for score in CATALOG.scores
        if score.benchmark_id in CANONICAL_BENCHMARKS
        and score.model_id in CURRENT_MODEL_IDS
    }

    assert {key: score.value for key, score in scores.items()} == CANONICAL_SCORE_VALUES
    assert all(score.setup for score in scores.values())


def test_every_score_discloses_its_setup():
    assert all(score.setup for score in CATALOG.scores)


def test_shipped_catalog_has_exact_approved_roster():
    validate_catalog(CATALOG)

    assert {provider.id for provider in CATALOG.providers} == APPROVED_PROVIDER_IDS | HISTORY_ONLY_PROVIDER_IDS
    assert len([m for m in CATALOG.models if m.archived_at is None]) == 35
    tier_order = (ModelTier.FRONTIER, ModelTier.MID_RANGE, ModelTier.LITE)
    for provider_id, tier_ids in CURRENT_ROSTER.items():
        expected = {
            tier: set(ids) if isinstance(ids, tuple) else {ids}
            for tier, ids in zip(tier_order, tier_ids)
        }
        actual: dict[ModelTier, set[str]] = {}
        for model in CATALOG.models:
            if model.provider_id == provider_id and model.archived_at is None:
                actual.setdefault(model.tier, set()).add(model.id)
        assert actual == expected


def test_catalog_reflects_the_december_2026_audit():
    assert CATALOG.catalog_version == "2026-12-19"
    assert CATALOG.last_verified_at == date(2026, 12, 19)
    benchmark_ids = {
        benchmark.id for benchmark in CATALOG.benchmarks if benchmark.archived_at is None
    }
    assert not {"deep-swe-1-0", "swe-bench-verified-anthropic-scaffold"} & benchmark_ids


EXTENDED_BENCHMARK_URLS = {
    "swe-bench-verified": "https://www.swebench.com/verified.html",
    "terminal-bench-4-0": "https://www.tbench.ai/news/terminal-bench-4-0",
    "terminal-bench-4-1": "https://www.tbench.ai/news/terminal-bench-4-1",
    "terminal-bench-science-0-1": "https://www.tbench.ai/news/terminal-bench-science-0-1",
    "hle": "https://lastexam.ai/",
    "hle-tools": "https://lastexam.ai/",
    "osworld-2-1": "https://github.com/xlang-ai/OSWorld-V2/releases/tag/osworld-v2.1",
    "osworld-verified": "https://osworld-v1.xlang.ai/",
    "chartography": "https://surgehq.ai/benchmarks/chartography",
    "chartography-tools": "https://surgehq.ai/benchmarks/chartography",
    "frontiercode-2-0": "https://cognition.com/blog/frontier-code-2.0",
    "nl2repo": "https://arxiv.org/abs/2512.12730",
    "toolathlon-verified": "https://toolathlon.xyz/",
    "sec-bench-pro": "https://sec-bench.github.io/",
    "browsecomp": "https://openai.com/index/browsecomp/",
    "cybergym": "https://rdi.berkeley.edu/blog/cybergym/",
    "babyvision-tools": "https://arxiv.org/abs/2601.06521",
}


def test_extended_benchmarks_cite_the_benchmark_authors():
    benchmarks = {benchmark.id: benchmark for benchmark in CATALOG.benchmarks}

    for benchmark_id, url in EXTENDED_BENCHMARK_URLS.items():
        benchmark = benchmarks[benchmark_id]
        assert str(benchmark.official_source.url) == url
        assert benchmark.official_source.provider_id is None
        assert any(
            "not strictly apples-to-apples" in limitation
            for limitation in benchmark.info.limitations
        )
    assert "aime-2026" in benchmarks


def test_tool_variants_are_separate_columns():
    benchmarks = {benchmark.id: benchmark for benchmark in CATALOG.benchmarks}

    for no_tools, with_tools in (
        ("hle", "hle-tools"),
        ("chartography", "chartography-tools"),
        ("mmmu-pro", "mmmu-pro-tools"),
    ):
        assert benchmarks[no_tools].setup_variant != benchmarks[with_tools].setup_variant
        assert benchmarks[no_tools].display_name != benchmarks[with_tools].display_name


def test_extended_scores_keep_provider_reported_values():
    scores = {
        (score.model_id, score.benchmark_id): score.value for score in CATALOG.scores
    }

    assert scores[("claude-opus-5-5", "terminal-bench-4-0")] == 66.4
    assert scores[("kimi-k3-1-pro", "terminal-bench-4-0")] == 65.7
    assert scores[("minimax-m4", "terminal-bench-4-1")] == 56.6
    assert scores[("claude-fable-5-2", "hle-tools")] == 74.2
    assert scores[("deepseek-v4-1-flash", "hle")] == 42.6
    assert scores[("gemini-4-carbon", "osworld-2-1")] == 81.5
    assert scores[("gemini-4-neon", "sec-bench-pro")] == 90.5
    assert scores[("kimi-k2-6", "aime-2026")] == 96.4
    assert scores[("kimi-k2-6", "swe-bench-verified")] == 80.2
    # OSWorld 2.1 mixes subsets and scoring, so every row must say which.
    for score in CATALOG.scores:
        if score.benchmark_id == "osworld-2-1":
            labels = {detail.label for detail in score.setup}
            assert labels & {"Subset", "Scoring", "Harness"}


def test_shipped_scores_use_own_provider_sources():
    models = {model.id: model for model in CATALOG.models}

    for score in CATALOG.scores:
        assert score.source.provider_id == models[score.model_id].provider_id


def test_weights_only_models_never_use_third_party_prices():
    for model in CATALOG.models:
        if model.availability is Availability.OFFICIAL_WEIGHTS:
            assert model.pricing.status is PriceState.NOT_APPLICABLE


HISTORY_IDS = {model.id for model in history.MODELS}


def test_api_and_weights_models_use_direct_api_prices_or_honest_missing_state():
    api_and_weights_models = [
        model
        for model in CATALOG.models
        if model.availability is Availability.OFFICIAL_API_AND_WEIGHTS
        and model.id not in HISTORY_IDS
    ]

    assert api_and_weights_models
    assert all(
        model.pricing.status is not PriceState.NOT_APPLICABLE
        for model in api_and_weights_models
    )
    assert {
        model.id
        for model in api_and_weights_models
        if model.pricing.status is PriceState.NOT_REPORTED
    } == {"deepseek-v3-2"}


def test_shipped_benchmarks_cover_both_tracks_and_have_scores():
    score_counts = {benchmark.id: 0 for benchmark in CATALOG.benchmarks}
    for score in CATALOG.scores:
        score_counts[score.benchmark_id] += 1

    assert {benchmark.track for benchmark in CATALOG.benchmarks} == set(BenchmarkTrack)
    assert all(score_counts.values())


def test_shipped_catalog_uses_https_sources_and_full_model_names():
    generic_names = {"Frontier", "Mid-range", "Lite"}
    sources = [
        *(model.specification_source for model in CATALOG.models),
        *(model.pricing.source for model in CATALOG.models),
        *(benchmark.official_source for benchmark in CATALOG.benchmarks),
        *(score.source for score in CATALOG.scores),
    ]

    assert all(
        str(provider.website).startswith("https://") for provider in CATALOG.providers
    )
    assert all(str(source.url).startswith("https://") for source in sources)
    assert all(model.display_name not in generic_names for model in CATALOG.models)


def test_openai_gpt_6_rows_use_context_length_bands():
    url = "https://developers.openai.com/api/docs/pricing"
    models = {model.id: model for model in CATALOG.models}

    assert all(
        str(models[model_id].pricing.source.url) == url
        for model_id in ("gpt-6-2-astra", "gpt-6-2-sol", "gpt-6-luna")
    )
    assert _band_prices("gpt-6-2-astra") == [(8.0, 0.4, 40.0), (16.0, 0.8, 60.0)]
    assert _band_prices("gpt-6-2-sol") == [(2.0, 0.1, 10.0), (4.0, 0.2, 15.0)]
    assert _band_prices("gpt-6-luna") == [(0.1, 0.01, 0.5), (0.2, 0.02, 0.75)]
    assert models["gpt-6-2-astra"].release_date == date(2026, 11, 17)
    assert models["gpt-6-luna"].release_date == date(2026, 9, 22)


def test_openai_scores_come_from_the_system_card_and_launch_post():
    scores = {
        (score.model_id, score.benchmark_id): score
        for score in CATALOG.scores
        if score.model_id.startswith("gpt-") and score.model_id in CURRENT_MODEL_IDS
    }

    assert {key: score.value for key, score in scores.items()} == {
        ("gpt-6-3-astra", "gpqa-diamond"): 96.6,
        ("gpt-6-3-astra", "sec-bench-pro"): 89.89,
        ("gpt-6-3-astra", "terminal-bench-4-1"): 67.3,
        ("gpt-6-3-astra", "frontiercode-2-0"): 48.4,
        ("gpt-6-3-astra", "terminal-bench-science-0-1"): 78.9,
        ("gpt-6-3-astra", "vals-index"): 71.7,
        ("gpt-6-3-astra", "aa-intelligence-index"): 64.0,
        ("gpt-6-3-astra", "vals-code-migration"): 89.6,
        ("gpt-6-2-sol", "gpqa-diamond"): 96.0,
        ("gpt-6-luna", "deep-swe-1-1"): 66.6,
        ("gpt-6-2-sol", "sec-bench-pro"): 88.34,
        ("gpt-6-luna", "sec-bench-pro"): 48.5,
    }
    assert scores[("gpt-6-3-astra", "gpqa-diamond")].source is OPENAI_GPT_63_SYSTEM_CARD
    assert scores[("gpt-6-3-astra", "terminal-bench-4-1")].source is OPENAI_GPT_63_ASTRA
    assert scores[("gpt-6-luna", "deep-swe-1-1")].source is OPENAI_GPT_6_SOL_LUNA


def test_deep_swe_1_1_is_a_shared_column_with_per_score_disclosure():
    benchmarks = {benchmark.id: benchmark for benchmark in CATALOG.benchmarks}
    benchmark = benchmarks["deep-swe-1-1"]
    scores = {
        score.model_id: score
        for score in CATALOG.scores
        if score.benchmark_id == "deep-swe-1-1" and score.model_id in CURRENT_MODEL_IDS
    }

    assert benchmark.track is BenchmarkTrack.TEXT_CODE
    assert benchmark.dataset_edition == "DeepSWE v1.1"
    assert benchmark.setup_variant == "Provider-reported setup; see score details"
    assert benchmark.official_source is DEEP_SWE_11_SOURCE
    assert benchmark.official_source.provider_id is None
    assert any(
        "not comparable to deepswe 1.0" in limitation.lower()
        for limitation in benchmark.info.limitations
    )
    assert {model_id: score.value for model_id, score in scores.items()} == {
        "gpt-6-luna": 66.6,
        "muse-wonder": 78.8,
        "muse-spark-1-3": 75.4,
        "muse-glimmer-1-5": 74.1,
        "grok-4-7": 71.0,
        "grok-4-6": 65.9,
        "glm-5-3": 66.9,
        "glm-5-3-flash": 63.4,
        "qwen3-8-flash": 58.7,
        "qwen3-8-27b": 42.2,
        "qwen3-7-plus": 16.5,
        "deepseek-v4-pro": 62.7,
        "deepseek-v4-1-flash": 77.0,
        "kimi-k3-1-pro": 75.5,
        "kimi-k3": 67.3,
        "minimax-m3-1-flash": 73.7,
    }
    assert scores["grok-4-7"].source is XAI_GROK_47
    assert scores["grok-4-6"].source is XAI_GROK_46
    assert scores["glm-5-3"].source is ZAI_GLM_53_DOCS
    assert scores["glm-5-3-flash"].source is ZAI_GLM_53_FLASH_DOCS
    assert scores["muse-wonder"].source is META_MUSE_WONDER
    assert scores["muse-spark-1-3"].source is META_MUSE_SPARK
    assert scores["deepseek-v4-pro"].source is DEEPSEEK_V41_FLASH_CARD
    assert scores["deepseek-v4-1-flash"].source is DEEPSEEK_V41_FLASH_1017
    assert scores["kimi-k3-1-pro"].source is MOONSHOT_K31_PRO
    assert scores["kimi-k3"].source is MOONSHOT_K3
    assert scores["minimax-m3-1-flash"].source is MINIMAX_M31_FLASH


def test_terminal_bench_3_0_is_recorded_separately_from_2_1():
    benchmarks = {benchmark.id: benchmark for benchmark in CATALOG.benchmarks}
    benchmark = benchmarks["terminal-bench-3-0"]
    scores = {
        score.model_id: score.value
        for score in CATALOG.scores
        if score.benchmark_id == "terminal-bench-3-0" and score.model_id not in HISTORY_IDS
    }

    assert benchmark.official_source is TERMINAL_BENCH_30_SOURCE
    assert benchmark.official_source.provider_id is None
    assert benchmark.dataset_edition == "Terminal-Bench 3.0"
    assert any(
        "not comparable" in limitation.lower()
        for limitation in benchmark.info.limitations
    )
    assert scores == {"grok-4-6": 26.0, "glm-5-3": 28.3, "deepseek-v4-pro": 11.8}
    # 3.0 is a harder task set: every score must sit well below the same model's 2.1 row.
    two_one = {
        score.model_id: score.value
        for score in CATALOG.scores
        if score.benchmark_id == "terminal-bench-2-1"
    }
    for model_id, value in scores.items():
        if model_id in two_one:
            assert value < two_one[model_id]


def test_anthropic_rows_use_direct_api_prices_with_cache_hit_rates():
    models = {model.id: model for model in CATALOG.models}

    assert (
        str(models["claude-fable-5-2"].pricing.source.url)
        == "https://platform.claude.com/docs/en/about-claude/pricing"
    )
    assert _band_prices("claude-fable-5-2") == [(8.0, 0.2, 40.0)]
    assert _band_prices("claude-opus-5-5") == [(4.0, 0.2, 20.0)]
    assert _band_prices("claude-sonnet-5-5") == [(2.0, 0.1, 10.0)]
    assert _band_prices("claude-haiku-5-5") == [(0.1, 0.01, 0.5), (0.5, 0.05, 2.5)]
    assert models["claude-fable-5-2"].release_date == date(2026, 11, 9)
    assert models["claude-opus-5-5"].release_date == date(2026, 9, 22)
    assert models["claude-opus-5-5"].tier is ModelTier.FRONTIER


def test_google_rows_use_direct_official_api_pricing():
    models = {model.id: model for model in CATALOG.models}

    assert (
        str(models["gemini-4-carbon"].pricing.source.url)
        == "https://aistudio.google.com/docs/pricing"
    )
    assert _band_prices("gemini-4-carbon") == [(4.0, 0.2, 20.0)]
    assert _band_prices("gemini-4-neon") == [(3.0, 0.15, 15.0)]
    assert _band_prices("gemini-4-hydrogen") == [(1.5, 0.075, 7.5)]
    for model_id in ("gemini-4-carbon", "gemini-4-neon", "gemini-4-hydrogen"):
        assert Modality.PDF in models[model_id].input_modalities


def test_meta_rows_track_the_muse_api_line():
    models = {model.id: model for model in CATALOG.models}

    for model_id in ("muse-wonder", "muse-spark-1-3", "muse-ember"):
        assert models[model_id].weights_status is WeightsStatus.CLOSED
        assert models[model_id].availability is Availability.OFFICIAL_API
        assert "dev.meta.ai/models" in str(models[model_id].pricing.source.url)
    assert _band_prices("muse-wonder") == [(4.0, 0.2, 20.0)]
    assert _band_prices("muse-spark-1-3") == [(1.25, 0.15, 4.25)]
    assert _band_prices("muse-ember") == [(0.1, 0.004, 0.5), (0.3, 0.012, 1.5)]


def test_grok_rows_use_the_official_launch_dates_and_prices():
    models = {model.id: model for model in CATALOG.models}
    grok_47 = models["grok-4-7"]

    assert grok_47.release_date == date(2026, 9, 21)
    assert grok_47.specification_source is XAI_GROK_47
    assert grok_47.context_window_tokens == 500_000
    assert _band_prices("grok-4-7") == [(2.0, 0.5, 6.0), (4.0, 1.0, 12.0)]
    assert models["grok-4-6"].tier is ModelTier.MID_RANGE
    assert _band_prices("grok-4-20-multi-agent") == [(1.25, 0.2, 2.5), (2.5, 0.4, 5.0)]


def test_zai_rows_track_the_glm_5_4_line():
    models = {model.id: model for model in CATALOG.models}

    assert models["glm-5-4"].release_date == date(2026, 11, 23)
    assert models["glm-5-4"].availability is Availability.OFFICIAL_API
    for model_id in ("glm-5-3", "glm-5-3-flash"):
        assert models[model_id].weights_status is WeightsStatus.OPEN_WEIGHT
        assert models[model_id].availability is Availability.OFFICIAL_API_AND_WEIGHTS
        assert "huggingface.co/zai-org" in str(
            models[model_id].specification_source.url
        )
    assert _band_prices("glm-5-4") == [(1.4, 0.26, 4.4)]
    assert _band_prices("glm-5-3-flash") == [(0.15, 0.03, 0.5)]
    glm_53_tb21 = next(
        score
        for score in CATALOG.scores
        if score.model_id == "glm-5-3" and score.benchmark_id == "terminal-bench-2-1"
    )
    assert glm_53_tb21.source is ZAI_GLM_53


def test_qwen_rows_quote_international_prices_without_unlabelled_cache_rates():
    models = {model.id: model for model in CATALOG.models}

    assert _band_prices("qwen4-max") == [(1.5, None, 4.5)]
    assert _band_prices("qwen3-7-plus") == [(0.4, None, 1.6), (1.2, None, 4.8)]
    assert _band_prices("qwen3-8-flash") == [(0.15, None, 0.47)]
    assert _band_prices("qwen3-8-27b") == [(0.5, None, 3.0)]
    assert _band_prices("qwen4-35b-a3b") == [(0.06, None, 0.36)]
    for model_id in (
        "qwen4-max",
        "qwen3-7-plus",
        "qwen3-8-flash",
        "qwen3-8-27b",
        "qwen4-35b-a3b",
    ):
        pricing = models[model_id].pricing
        assert pricing.status is PriceState.REPORTED
        assert all(
            band.cached_input.status is PriceState.NOT_REPORTED for band in pricing.bands
        )
    flash = models["qwen3-8-flash"]
    assert flash.availability is Availability.OFFICIAL_API_AND_WEIGHTS
    assert flash.specification_source is QWEN_38_FLASH_NEXT
    for model_id, url in (
        ("qwen3-8-27b", "https://huggingface.co/Qwen/Qwen3.8-27B"),
        ("qwen4-35b-a3b", "https://huggingface.co/Qwen/Qwen4-35B-A3B"),
    ):
        model = models[model_id]
        assert model.tier is ModelTier.LITE
        assert model.weights_status is WeightsStatus.OPEN_WEIGHT
        assert model.availability is Availability.OFFICIAL_API_AND_WEIGHTS
        assert str(model.specification_source.url) == url


def test_deepseek_rows_use_peak_and_off_peak_bands():
    models = {model.id: model for model in CATALOG.models}

    for model_id in ("deepseek-v4-pro", "deepseek-v4-1-flash"):
        assert (
            str(models[model_id].pricing.source.url)
            == "https://api-docs.deepseek.com/quick_start/pricing"
        )
        assert [band.band_id for band in models[model_id].pricing.bands] == [
            "peak",
            "off-peak",
        ]
    assert _band_prices("deepseek-v4-pro") == [(1.32, 0.044, 3.96), (0.66, 0.022, 1.98)]
    assert _band_prices("deepseek-v4-1-flash") == [(0.30, 0.006, 1.20), (0.15, 0.003, 0.60)]
    assert models["deepseek-v4-1-flash"].api_model_id == "deepseek-flash"


def test_kimi_rows_track_k3_1_pro_and_current_prices():
    models = {model.id: model for model in CATALOG.models}
    k3 = models["kimi-k3"]

    assert models["kimi-k3-1-pro"].release_date == date(2026, 10, 24)
    assert models["kimi-k3-1-pro"].context_window_tokens == 1_048_576
    assert _band_prices("kimi-k3-1-pro") == [(2.0, 0.2, 10.0)]
    assert _band_prices("kimi-k3") == [(3.0, 0.3, 15.0)]
    assert _band_prices("kimi-k2-6") == [(0.95, 0.16, 4.0)]
    assert k3.release_date == date(2026, 7, 22)
    assert k3.weights_status is WeightsStatus.OPEN_WEIGHT
    assert str(k3.specification_source.url) == "https://github.com/MoonshotAI/Kimi-K3"
    assert models["kimi-k2-6"].specification_source is MOONSHOT_K26


def test_minimax_rows_track_m4_and_m3_1_flash():
    models = {model.id: model for model in CATALOG.models}
    m3 = models["minimax-m3"]

    assert models["minimax-m4"].release_date == date(2026, 12, 4)
    assert models["minimax-m4"].weights_status is WeightsStatus.CLOSED
    assert _band_prices("minimax-m4") == [(0.8, 0.05, 3.1)]
    assert _band_prices("minimax-m3-1-flash") == [(0.15, 0.015, 0.6)]
    assert m3.context_window_tokens == 1_000_000
    assert {Modality.TEXT, Modality.IMAGE, Modality.VIDEO} <= set(m3.input_modalities)
    assert m3.availability is Availability.OFFICIAL_API_AND_WEIGHTS
    assert _band_prices("minimax-m3") == [(0.3, 0.06, 1.2), (0.6, 0.12, 2.4)]


def test_refresh_removals_are_restored_as_archived():
    models = {m.id: m for m in CATALOG.models}
    assert RESTORED_MODEL_IDS <= models.keys()
    assert all(models[i].archived_at == date(2026, 12, 5) for i in RESTORED_MODEL_IDS)
    deep_swe_1_0 = next(b for b in CATALOG.benchmarks if b.id == "deep-swe-1-0")
    assert deep_swe_1_0.archived_at == date(2026, 12, 5)
    assert not {b.id for b in CATALOG.benchmarks} & RENAMED.keys()


def test_renamed_variant_scores_moved_to_shared_columns():
    scores = {(s.model_id, s.benchmark_id): s for s in CATALOG.scores}
    assert scores[("claude-haiku-4-5", "swe-bench-verified")].value == 73.3
    assert scores[("gpt-5-6-luna", "deep-swe-1-1")].value == 67.2
    assert scores[("gpt-5-6-sol", "deep-swe-1-1")].value == 72.7
    assert scores[("gpt-5-6-terra", "deep-swe-1-1")].value == 69.6


def test_current_lineup_is_unchanged_by_the_restore():
    current = {m.id for m in CATALOG.models if m.archived_at is None}
    assert current == CURRENT_MODEL_IDS


def test_restored_models_cite_sources_as_recorded_in_july():
    j = date(2026, 7, 13)
    expected = {
        "gemini-3-1-pro": (
            ("Gemini Developer API pricing", "https://ai.google.dev/gemini-api/docs/pricing", None, j),
            ("Gemini 3.1 Pro model card", "https://deepmind.google/models/model-cards/gemini-3-1-pro/", date(2026, 2, 19), j),
        ),
        "grok-4-5": (
            ("xAI API pricing", "https://docs.x.ai/developers/pricing", None, j),
            ("Introducing Grok 4.5", "https://x.ai/news/grok-4-5", date(2026, 7, 8), j),
        ),
        "qwen3-7-max": (
            ("Alibaba Cloud Model Studio model pricing and Context Cache", "https://www.alibabacloud.com/help/en/model-studio/model-pricing", date(2026, 7, 8), j),
            ("Alibaba Cloud Model Studio recommended models", "https://www.alibabacloud.com/help/en/model-studio/models", date(2026, 7, 2), j),
        ),
        "glm-5-2": (
            ("Z.AI API pricing", "https://docs.z.ai/guides/overview/pricing", None, j),
            ("GLM-5.2: Built for Long-Horizon Tasks", "https://z.ai/blog/glm-5.2", date(2026, 6, 16), j),
        ),
    }
    models = {m.id: m for m in CATALOG.models}
    for model_id, (pricing, spec) in expected.items():
        for source, want in (
            (models[model_id].pricing.source, pricing),
            (models[model_id].specification_source, spec),
        ):
            assert (
                source.title, str(source.url), source.published_at, source.verified_at
            ) == want


def test_catalog_merges_the_history_package():
    from app.model_benchmarks import history

    model_ids = {model.id for model in CATALOG.models}
    benchmark_ids = {benchmark.id for benchmark in CATALOG.benchmarks}
    score_keys = {(score.model_id, score.benchmark_id) for score in CATALOG.scores}
    assert {model.id for model in history.MODELS} <= model_ids
    assert {benchmark.id for benchmark in history.BENCHMARKS} <= benchmark_ids
    assert {(score.model_id, score.benchmark_id) for score in history.SCORES} <= score_keys
    # The catalog date is the latest audit pass: the newest verified_at on any record or source.
    sources = [
        *(model.specification_source for model in CATALOG.models),
        *(model.pricing.source for model in CATALOG.models),
        *(benchmark.official_source for benchmark in CATALOG.benchmarks),
        *(score.source for score in CATALOG.scores),
    ]
    assert CATALOG.last_verified_at == max(
        (*(model.verified_at for model in CATALOG.models), *(source.verified_at for source in sources))
    )
    assert CATALOG.catalog_version == CATALOG.last_verified_at.isoformat()
