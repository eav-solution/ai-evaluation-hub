"""MiniMax model history since 2022-11-30 (stage module; see history/__init__.py)."""

from datetime import date

from app.model_benchmarks.builders import (
    not_applicable_pricing,
    not_reported_pricing,
    reported_band,
    reported_pricing,
    reported_pricing_bands,
    source,
)
from app.model_benchmarks.history.benchmarks import CODING, PROVIDER_SETUP, _benchmark, _info, _paper
from app.model_benchmarks.types import (
    Availability,
    BenchmarkDefinition,
    BenchmarkScore,
    Modality,
    ModelPricing,
    ModelRecord,
    ModelTier,
    SetupDetail,
    SourceReference,
    WeightsStatus,
)

STAGE_DATE = date(2026, 12, 6)


def _mm(title: str, url: str, published_at: date | None) -> SourceReference:
    return source(title, "MiniMax", "minimax", url, published_at, verified_at=STAGE_DATE)


ABAB65 = _mm("The General Large Language Model abab6.5 Series", "https://www.minimax.io/news/abab65-series", date(2024, 4, 17))
ABAB7 = _mm(
    "The General Large Language Model abab7-preview",
    "https://www.minimax.io/news/abab7-preview-release",
    date(2024, 11, 6),
)
MM01_NEWS = _mm(
    "MiniMax-01 is Now Open-Source: Scaling Lightning Attention for the AI Agent Era",
    "https://www.minimax.io/news/minimax-01-series-2",
    date(2025, 1, 15),
)
TEXT01_CARD = _mm("MiniMax-Text-01 model card", "https://huggingface.co/MiniMaxAI/MiniMax-Text-01", None)
VL01_CARD = _mm("MiniMax-VL-01 model card", "https://huggingface.co/MiniMaxAI/MiniMax-VL-01", None)
M1_NEWS = _mm(
    "MiniMax-M1, the World's First Open-Source, Large-Scale, Hybrid-Attention Reasoning Model",
    "https://www.minimax.io/news/minimaxm1",
    date(2025, 6, 16),
)
M1_80K_CARD = _mm("MiniMax-M1-80k model card", "https://huggingface.co/MiniMaxAI/MiniMax-M1-80k", None)
M1_40K_CARD = _mm("MiniMax-M1-40k model card", "https://huggingface.co/MiniMaxAI/MiniMax-M1-40k", None)
M2_NEWS = _mm("MiniMax M2 & Agent: Ingenious in Simplicity", "https://www.minimax.io/news/minimax-m2", date(2025, 10, 27))
M2_CARD = _mm("MiniMax-M2 model card", "https://huggingface.co/MiniMaxAI/MiniMax-M2", None)
M21_CARD = _mm("MiniMax-M2.1 model card", "https://huggingface.co/MiniMaxAI/MiniMax-M2.1", None)
M25_CARD = _mm("MiniMax-M2.5 model card", "https://huggingface.co/MiniMaxAI/MiniMax-M2.5", None)
M25_NEWS = _mm("MiniMax M2.5: Built for Real-World Productivity", "https://www.minimax.io/news/minimax-m25", date(2026, 2, 12))
M27_CARD = _mm("MiniMax-M2.7 model card", "https://huggingface.co/MiniMaxAI/MiniMax-M2.7", None)
M2HER_BLOG = _mm("A Deep Dive into the MiniMax-M2-her", "https://www.minimax.io/blog/minimax-m2-her", date(2026, 1, 27))
RELEASE_NOTES = _mm("MiniMax API model release notes", "https://platform.minimax.io/docs/release-notes/models", None)
MODEL_LIST = _mm("MiniMax API model list (available and retired)", "https://platform.minimax.io/docs/faq/models", None)
TEXT_API_REF = _mm("MiniMax Text Generation API reference", "https://platform.minimax.io/docs/api-reference/text-post", None)
SYNLOGIC_7B_CARD = _mm("SynLogic-7B model card", "https://huggingface.co/MiniMaxAI/SynLogic-7B", None)
SYNLOGIC_32B_CARD = _mm("SynLogic-32B model card", "https://huggingface.co/MiniMaxAI/SynLogic-32B", None)
SYNLOGIC_MIX3_CARD = _mm("SynLogic Zero-Mix-3 model card", "https://huggingface.co/MiniMaxAI/SynLogic-Mix-3-32B", None)

TEXT = (Modality.TEXT,)
TEXT_IMAGE = (Modality.TEXT, Modality.IMAGE)
CLOSED, OPEN = WeightsStatus.CLOSED, WeightsStatus.OPEN_WEIGHT
API, WEIGHTS, BOTH = Availability.OFFICIAL_API, Availability.OFFICIAL_WEIGHTS, Availability.OFFICIAL_API_AND_WEIGHTS
FRONTIER, MID, LITE = ModelTier.FRONTIER, ModelTier.MID_RANGE, ModelTier.LITE

NO_LAUNCH_SNAPSHOT = (
    "No launch price on a fetchable first-party page: the release post states none and web.archive.org "
    "snapshots of the MiniMax pricing page could not be fetched during the stage."
)


def _model(
    model_id: str,
    display_name: str,
    api_model_id: str | None,
    tier: ModelTier,
    tier_reason: str,
    release_date: date,
    context_window_tokens: int | None,
    input_modalities: tuple[Modality, ...],
    weights_status: WeightsStatus,
    availability: Availability,
    pricing: ModelPricing,
    specification_source: SourceReference,
) -> ModelRecord:
    return ModelRecord(
        id=model_id,
        display_name=display_name,
        api_model_id=api_model_id,
        provider_id="minimax",
        tier=tier,
        tier_reason=tier_reason,
        release_date=release_date,
        context_window_tokens=context_window_tokens,
        input_modalities=input_modalities,
        output_modalities=TEXT,
        weights_status=weights_status,
        availability=availability,
        pricing=pricing,
        specification_source=specification_source,
        verified_at=STAGE_DATE,
        archived_at=STAGE_DATE,
    )


M1_API_NOTE = (
    "Launch post prices the MiniMax-M1 API at $0.4 input / $2.2 output per 1M tokens for 0-200k input and "
    "$1.3 / $2.2 for 200k-1M input, without saying whether the 40k or 80k variant serves it."
)
SYNLOGIC_NOTE = "Research weights on Hugging Face (MIT licence); MiniMax offers no API for this model."

MODELS: tuple[ModelRecord, ...] = (
    _model(
        "abab6-5", "abab6.5", None, FRONTIER,
        "Flagship at release (April 2024): MiniMax's trillion-parameter general LLM, the larger of the abab6.5 pair.",
        date(2024, 4, 17), 200_000, TEXT, CLOSED, API,
        not_reported_pricing(ABAB65, f"Announcement claims cost advantages but gives no price. {NO_LAUNCH_SNAPSHOT}"),
        ABAB65,
    ),
    _model(
        "abab6-5s", "abab6.5s", None, MID,
        "Efficient sibling of abab6.5 at release (April 2024), pitched on speed (nearly 30,000 words per second).",
        date(2024, 4, 17), 200_000, TEXT, CLOSED, API,
        not_reported_pricing(ABAB65, NO_LAUNCH_SNAPSHOT),
        ABAB65,
    ),
    _model(
        "abab7-preview", "abab7-preview", None, FRONTIER,
        "Newest general LLM at release (November 2024): preview of abab7, positioned above abab6.5; "
        "the post names no API model id.",
        date(2024, 11, 6), None, TEXT, CLOSED, API,
        not_reported_pricing(ABAB7, NO_LAUNCH_SNAPSHOT),
        ABAB7,
    ),
    _model(
        "minimax-text-01", "MiniMax-Text-01", "MiniMax-Text-01", FRONTIER,
        "Flagship at release (January 2025): 456B-parameter (45.9B active) hybrid lightning-attention MoE LLM, "
        "API and open weights.",
        date(2025, 1, 15), 4_000_000, TEXT, OPEN, BOTH,
        reported_pricing(
            MM01_NEWS, 0.2, None, 1.1,
            condition="Standard MiniMax-01 series API price per 1 million tokens at launch",
        ).model_copy(update={"note": "Launch post gives one 'standard pricing' for the MiniMax-01 series."}),
        TEXT01_CARD,
    ),
    _model(
        "minimax-vl-01", "MiniMax-VL-01", "MiniMax-VL-01", FRONTIER,
        "Flagship vision-language model at release (January 2025), built on MiniMax-Text-01 with a 303M ViT.",
        date(2025, 1, 15), None, TEXT_IMAGE, OPEN, BOTH,
        reported_pricing(
            MM01_NEWS, 0.2, None, 1.1,
            condition="Standard MiniMax-01 series API price per 1 million tokens at launch",
        ).model_copy(
            update={"note": "Launch post gives one 'standard pricing' for the MiniMax-01 series, not per model."}
        ),
        VL01_CARD,
    ),
    _model(
        "minimax-m1", "MiniMax-M1", "MiniMax-M1", FRONTIER,
        "Flagship reasoning model at release (June 2025) as served on the MiniMax API; the launch post does not "
        "say which thinking-budget variant backs the API id.",
        date(2025, 6, 16), 1_000_000, TEXT, OPEN, BOTH,
        reported_pricing_bands(
            M1_NEWS,
            (
                reported_band("input-0-200k", "Input 0-200k", "Launch API price per 1M tokens for input of 0-200k tokens",
                              0.4, None, 2.2, is_base=True),
                reported_band("input-200k-1m", "Input 200k-1M", "Launch API price per 1M tokens for input of 200k-1M tokens",
                              1.3, None, 2.2),
            ),
        ),
        M1_NEWS,
    ),
    _model(
        "minimax-m1-80k", "MiniMax-M1-80k", None, FRONTIER,
        "Flagship open-weight reasoning model at release (June 2025): the 80K thinking-budget M1 variant, "
        "the one MiniMax uses in its headline charts.",
        date(2025, 6, 16), 1_000_000, TEXT, OPEN, WEIGHTS,
        not_applicable_pricing(M1_80K_CARD, M1_API_NOTE),
        M1_80K_CARD,
    ),
    _model(
        "minimax-m1-40k", "MiniMax-M1-40k", None, MID,
        "Smaller 40K thinking-budget M1 variant at release (June 2025), below M1-80k.",
        date(2025, 6, 16), 1_000_000, TEXT, OPEN, WEIGHTS,
        not_applicable_pricing(M1_40K_CARD, M1_API_NOTE),
        M1_40K_CARD,
    ),
    _model(
        "synlogic-32b", "SynLogic-32B", None, LITE,
        "Research model at release (June 2025), far below MiniMax's lineup: Qwen2.5-32B-Base trained with RL on "
        "SynLogic logic data; release date from the MiniMax-AI/SynLogic GitHub news entry (2025/06/03).",
        date(2025, 6, 3), None, TEXT, OPEN, WEIGHTS,
        not_applicable_pricing(SYNLOGIC_32B_CARD, SYNLOGIC_NOTE),
        SYNLOGIC_32B_CARD,
    ),
    _model(
        "synlogic-mix-3-32b", "SynLogic Zero-Mix-3 (32B)", None, LITE,
        "Research model at release (June 2025), far below MiniMax's lineup: Zero-RL on Qwen2.5-32B-Base with logic, "
        "math and code data; release date from the MiniMax-AI/SynLogic GitHub news entry (2025/06/03).",
        date(2025, 6, 3), None, TEXT, OPEN, WEIGHTS,
        not_applicable_pricing(SYNLOGIC_MIX3_CARD, SYNLOGIC_NOTE),
        SYNLOGIC_MIX3_CARD,
    ),
    _model(
        "synlogic-7b", "SynLogic-7B", None, LITE,
        "Research model at release (June 2025), far below MiniMax's lineup: Qwen2.5-7B-Base trained with RL on "
        "SynLogic data; release date from the MiniMax-AI/SynLogic GitHub news entry (2025/06/03).",
        date(2025, 6, 3), None, TEXT, OPEN, WEIGHTS,
        not_applicable_pricing(SYNLOGIC_7B_CARD, SYNLOGIC_NOTE),
        SYNLOGIC_7B_CARD,
    ),
    _model(
        "minimax-m2", "MiniMax-M2", "MiniMax-M2", FRONTIER,
        "Flagship at release (October 2025): 230B-total / 10B-active MoE built for coding and agents, API and open weights.",
        date(2025, 10, 27), None, TEXT, OPEN, BOTH,
        reported_pricing(M2_NEWS, 0.3, None, 1.2).model_copy(
            update={
                "note": "Launch post: $0.30 (¥2.1) input and $1.20 (¥8.4) output per 1M tokens; API free until "
                "November 7, 2025. Context window not stated on first-party pages fetched."
            }
        ),
        M2_CARD,
    ),
    _model(
        "minimax-m2-1", "MiniMax-M2.1", "MiniMax-M2.1", FRONTIER,
        "Flagship at release (December 2025), successor to M2 for multi-language coding, API and open weights.",
        date(2025, 12, 22), None, TEXT, OPEN, BOTH,
        not_reported_pricing(RELEASE_NOTES, NO_LAUNCH_SNAPSHOT),
        M21_CARD,
    ),
    _model(
        "minimax-m2-her", "MiniMax-M2-her", "M2-her", MID,
        "Specialised role-play dialogue model at release (January 2026), alongside the flagship M2.1.",
        date(2026, 1, 27), None, TEXT, CLOSED, API,
        not_reported_pricing(M2HER_BLOG, NO_LAUNCH_SNAPSHOT),
        M2HER_BLOG,
    ),
    _model(
        "minimax-m2-5-highspeed", "MiniMax-M2.5-highspeed", "MiniMax-M2.5-highspeed", FRONTIER,
        "Faster-serving version of the flagship M2.5 at release (February 2026); the launch post announces "
        "an M2.5-Lightning version with identical capability released the same day.",
        date(2026, 2, 12), None, TEXT, CLOSED, API,
        not_reported_pricing(
            M25_NEWS,
            "Launch post prices 'M2.5-Lightning' at $0.3 input / $2.4 output per 1M tokens but does not name "
            f"the MiniMax-M2.5-highspeed API id. {NO_LAUNCH_SNAPSHOT}",
        ),
        RELEASE_NOTES,
    ),
    _model(
        "minimax-m2-7-highspeed", "MiniMax-M2.7-highspeed", "MiniMax-M2.7-highspeed", FRONTIER,
        "Faster-serving version of the flagship M2.7 at release (March 2026), released in the M2.7 series.",
        date(2026, 3, 18), None, TEXT, CLOSED, API,
        not_reported_pricing(RELEASE_NOTES, NO_LAUNCH_SNAPSHOT),
        RELEASE_NOTES,
    ),
)


def _score(model_id: str, benchmark_id: str, value: float, src: SourceReference, *setup: tuple[str, str]) -> BenchmarkScore:
    return BenchmarkScore(
        model_id=model_id,
        benchmark_id=benchmark_id,
        value=value,
        setup=tuple(SetupDetail(label=label, value=text) for label, text in setup),
        source=src,
    )


COT0 = ("Setup", "0-shot CoT")
M1_SAMPLING = ("Sampling", "temperature=1.0, top_p=0.95")
M2_AA = ("Method", "MiniMax internal run aligned with the Artificial Analysis Intelligence Index methodology")
M2_CC = ("Harness", "Claude Code CLI scaffold (300 max steps), averaged over 8 runs")
M21_CC = ("Harness", "Claude Code scaffold with default system prompt overridden, average of 4 runs")
M21_AA = ("Method", "MiniMax internal run based on Artificial Analysis Intelligence Index datasets and methodology")
SYN = ("Setup", "Model card 'Performance Highlights' table; evaluation settings not stated")


def _m1(model_id: str, budget: str, src: SourceReference) -> tuple[BenchmarkScore, ...]:
    col = 0 if budget == "80K" else 1
    rows = (
        ("aime-2024", (86.0, 83.3), ()),
        ("aime-2025", (76.9, 74.6), ()),
        ("math-500", (96.8, 96.0), ()),
        ("livecodebench", (65.0, 62.3), (("Problem window", "2024-08 to 2025-05"),)),
        ("gpqa-diamond", (70.0, 69.2), ()),
        ("hle", (8.4, 7.2), (("Subset", "Text-only HLE subset, no tools"),)),
        ("mmlu-pro", (81.1, 80.6), ()),
        ("swe-bench-verified", (56.0, 55.6), (("Harness", "Agentless scaffold with two-stage localization; n=486 tasks"),)),
        ("simpleqa", (18.5, 17.9), ()),
    )
    return tuple(
        _score(model_id, bench, values[col], src, ("Extended thinking", f"{budget} budget"), M1_SAMPLING, *extra)
        for bench, values, extra in rows
    )


SCORES: tuple[BenchmarkScore, ...] = (
    # MiniMax-Text-01: core academic and long-context tables of the model card.
    _score("minimax-text-01", "mmlu", 88.5, TEXT01_CARD, COT0),
    _score("minimax-text-01", "mmlu-pro", 75.7, TEXT01_CARD, COT0),
    _score("minimax-text-01", "simpleqa", 23.7, TEXT01_CARD, ("Setup", "Core academic benchmarks table")),
    _score("minimax-text-01", "ifeval", 89.1, TEXT01_CARD, ("Metric", "Average")),
    _score("minimax-text-01", "arena-hard", 89.1, TEXT01_CARD, ("Setup", "Core academic benchmarks table")),
    _score("minimax-text-01", "gpqa-diamond", 54.4, TEXT01_CARD, COT0),
    _score("minimax-text-01", "drop", 87.8, TEXT01_CARD, COT0, ("Metric", "F1")),
    _score("minimax-text-01", "gsm8k", 94.8, TEXT01_CARD, COT0),
    _score("minimax-text-01", "math", 77.4, TEXT01_CARD, COT0),
    _score("minimax-text-01", "mbpp-plus", 71.7, TEXT01_CARD, ("Setup", "Core academic benchmarks table")),
    _score("minimax-text-01", "humaneval", 86.9, TEXT01_CARD, ("Setup", "Core academic benchmarks table")),
    _score(
        "minimax-text-01", "ruler", 96.3, TEXT01_CARD,
        ("Context length", "4k (reported as 0.963)"),
        ("Also reported", "128k: 94.7; 1M: 91.0"),
    ),
    # MiniMax-VL-01.
    _score("minimax-vl-01", "mmmu", 68.5, VL01_CARD, COT0),
    _score("minimax-vl-01", "mmmu-pro", 52.7, VL01_CARD, COT0),
    _score("minimax-vl-01", "chartqa", 91.7, VL01_CARD, COT0, ("Metric", "Relaxed accuracy")),
    _score("minimax-vl-01", "docvqa", 96.4, VL01_CARD, COT0),
    _score("minimax-vl-01", "ai2d", 83.3, VL01_CARD, COT0),
    _score("minimax-vl-01", "mathvista", 68.6, VL01_CARD, COT0),
    # MiniMax-M1 variants: core benchmarks table (both columns appear on each card).
    *_m1("minimax-m1-80k", "80K", M1_80K_CARD),
    *_m1("minimax-m1-40k", "40K", M1_40K_CARD),
    # SynLogic research models.
    _score("synlogic-32b", "bbh", 85.8, SYNLOGIC_32B_CARD, SYN),
    _score("synlogic-7b", "bbh", 66.5, SYNLOGIC_7B_CARD, SYN),
    _score("synlogic-7b", "aime-2024", 10.0, SYNLOGIC_7B_CARD, SYN),
    _score("synlogic-7b", "math-500", 71.8, SYNLOGIC_7B_CARD, SYN),
    _score("synlogic-mix-3-32b", "livecodebench", 40.7, SYNLOGIC_MIX3_CARD, SYN),
    _score("synlogic-mix-3-32b", "aime-2024", 35.8, SYNLOGIC_MIX3_CARD, SYN),
    _score("synlogic-mix-3-32b", "gpqa-diamond", 57.5, SYNLOGIC_MIX3_CARD, SYN),
    # MiniMax-M2: coding & agentic and intelligence tables of the model card.
    _score(
        "minimax-m2", "swe-bench-verified", 69.4, M2_CARD,
        ("Harness", "R2E-Gym scaffold on OpenHands, 128k context, 100 max steps, no test-time scaling"),
    ),
    _score("minimax-m2", "multi-swe-bench", 36.2, M2_CARD, M2_CC),
    _score("minimax-m2", "swe-bench-multilingual", 56.5, M2_CARD, M2_CC),
    _score("minimax-m2", "browsecomp", 44.0, M2_CARD, ("Harness", "WebExplorer agent framework")),
    _score(
        "minimax-m2", "hle-tools", 31.8, M2_CARD,
        ("Tools", "Search tools (WebExplorer framework) and Python"), ("Subset", "Text-only HLE subset"),
    ),
    _score("minimax-m2", "aime-2025", 78.0, M2_CARD, M2_AA),
    _score("minimax-m2", "mmlu-pro", 82.0, M2_CARD, M2_AA),
    _score("minimax-m2", "gpqa-diamond", 78.0, M2_CARD, M2_AA),
    _score("minimax-m2", "hle", 12.5, M2_CARD, M2_AA, ("Tools", "No tools")),
    _score("minimax-m2", "livecodebench", 83.0, M2_CARD, M2_AA),
    _score("minimax-m2", "terminal-bench-2-0", 30.0, M21_CARD, ("Harness", "Claude Code, average of 4 runs (M2.1 model card table)")),
    # MiniMax-M2.1.
    _score(
        "minimax-m2-1", "swe-bench-verified", 74.0, M21_CARD,
        ("Harness", "Claude Code scaffold, average of 4 runs"),
        ("Also reported", "71.3 (Droid); 67.0 (mini-swe-agent)"),
    ),
    _score("minimax-m2-1", "multi-swe-bench", 49.4, M21_CARD, M21_CC),
    _score("minimax-m2-1", "swe-bench-multilingual", 72.5, M21_CARD, M21_CC),
    _score(
        "minimax-m2-1", "terminal-bench-2-0", 47.9, M21_CARD,
        ("Harness", "Claude Code, timeouts removed, environment fixes, average of 4 runs"),
    ),
    _score(
        "minimax-m2-1", "browsecomp", 47.4, M21_CARD,
        ("Harness", "WebExplorer agent framework"), ("Also reported", "62.0 (with context management)"),
    ),
    _score("minimax-m2-1", "aime-2025", 83.0, M21_CARD, M21_AA),
    _score("minimax-m2-1", "mmlu-pro", 88.0, M21_CARD, M21_AA),
    _score("minimax-m2-1", "gpqa-diamond", 83.0, M21_CARD, M21_AA),
    _score("minimax-m2-1", "hle", 22.2, M21_CARD, M21_AA, ("Tools", "No tools")),
    _score("minimax-m2-1", "livecodebench", 81.0, M21_CARD, M21_AA),
    # MiniMax M2.5 (archived catalog model): headline numbers in the model card text.
    _score(
        "minimax-m2-5", "swe-bench-verified", 80.2, M25_CARD,
        ("Harness", "Claude Code scaffold with default system prompt overridden, average of 4 runs"),
        ("Also reported", "79.7 (Droid); 76.1 (OpenCode)"),
    ),
    _score("minimax-m2-5", "multi-swe-bench", 51.3, M25_CARD, M21_CC),
    _score(
        "minimax-m2-5", "browsecomp", 76.3, M25_CARD,
        ("Harness", "WebExplorer agent framework with context management (history discarded past 30% of context)"),
    ),
    # MiniMax M2.7 (archived catalog model): headline numbers in the model card text.
    _score("minimax-m2-7", "swe-bench-pro", 56.22, M27_CARD, ("Reported as", "SWE-Pro; harness not stated")),
    _score("minimax-m2-7", "swe-bench-multilingual", 76.5, M27_CARD, ("Reported as", "SWE Multilingual; harness not stated")),
    _score("minimax-m2-7", "multi-swe-bench", 52.7, M27_CARD, ("Reported as", "Multi SWE Bench; harness not stated")),
    _score("minimax-m2-7", "terminal-bench-2-0", 57.0, M27_CARD, ("Reported as", "Terminal Bench 2; harness not stated")),
    _score("minimax-m2-7", "nl2repo", 39.8, M27_CARD, ("Reported as", "NL2Repo; harness not stated")),
)

SWE_LIMIT = "Agent scaffold, step limits and run averaging differ between providers."

BENCHMARKS: tuple[BenchmarkDefinition, ...] = (
    _benchmark(
        "swe-bench-multilingual",
        "SWE-bench Multilingual",
        CODING,
        "SWE-bench Multilingual, 300 tasks in 9 languages from 42 repositories",
        PROVIDER_SETUP,
        _info(
            "Resolving real GitHub issues in repositories written in languages other than Python.",
            "300 tasks across C, C++, Go, Java, JavaScript, TypeScript, PHP, Ruby and Rust from 42 repositories.",
            "Percentage of tasks whose patch passes the pull request's fail-to-pass and pass-to-pass tests.",
            "Higher scores indicate stronger multi-language issue resolution.",
            ("Agent scaffold and run averaging are recorded per score.",),
            (SWE_LIMIT,),
        ),
        _paper("SWE-bench Multilingual", "SWE-bench", "https://www.swebench.com/multilingual.html", None),
    ),
    _benchmark(
        "multi-swe-bench",
        "Multi-SWE-bench",
        CODING,
        "Multi-SWE-bench, 1,632 instances in 7 languages",
        PROVIDER_SETUP,
        _info(
            "Multilingual issue resolution on real repositories.",
            "1,632 expert-annotated instances in Java, TypeScript, JavaScript, Go, Rust, C and C++.",
            "Percentage of instances resolved, judged by the repository's tests.",
            "Higher scores indicate stronger issue resolution beyond Python.",
            ("Agent scaffold and run averaging are recorded per score.",),
            (SWE_LIMIT,),
        ),
        _paper(
            "Multi-SWE-bench: A Multilingual Benchmark for Issue Resolving",
            "Zan et al.",
            "https://arxiv.org/abs/2504.02605",
            date(2025, 4, 3),
        ),
    ),
    _benchmark(
        "terminal-bench-2-0",
        "Terminal-Bench 2.0",
        CODING,
        "Terminal-Bench 2.0",
        PROVIDER_SETUP,
        _info(
            "Long-horizon terminal tasks that require operating a real command-line environment.",
            "Terminal-Bench 2.0 task set, run with the Harbor harness by default.",
            "Resolution rate: percentage of tasks completed.",
            "Higher scores indicate more terminal tasks completed under each reported setup.",
            ("Harness, timeouts and resource limits are recorded per score.",),
            ("Providers often modify timeouts, sandbox resources or task environments.",),
        ),
        _paper("Terminal-Bench 2.0 and Harbor", "Terminal-Bench", "https://www.tbench.ai/news/announcement-2-0", None),
    ),
)
