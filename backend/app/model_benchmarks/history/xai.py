"""xAI model history since 2022-11-30 (stage module; see history/__init__.py)."""

from datetime import date

from app.model_benchmarks.builders import (
    not_applicable_pricing,
    not_reported_pricing,
    reported_band,
    reported_pricing,
    reported_pricing_bands,
    source,
)
from app.model_benchmarks.types import (
    Availability,
    BenchmarkScore,
    Modality,
    ModelRecord,
    ModelTier,
    SetupDetail,
    SourceReference,
    WeightsStatus,
)

STAGE_DATE = date(2026, 12, 6)


def _xai(title: str, url: str, published_at: date | None) -> SourceReference:
    return source(title, "xAI", "xai", url, published_at, verified_at=STAGE_DATE)


GROK_OS = _xai("Open Release of Grok-1", "https://spacexsi.com/news/grok-os", date(2024, 3, 17))
GROK1_GITHUB = _xai("xai-org/grok-1 README", "https://github.com/xai-org/grok-1", None)
GROK2_HF = _xai("xai-org/grok-2 model card", "https://huggingface.co/xai-org/grok-2", None)
GROK2_HF_CONFIG = _xai(
    "xai-org/grok-2 config.json", "https://huggingface.co/xai-org/grok-2/blob/main/config.json", None
)
API_BETA = _xai("API Public Beta", "https://spacexsi.com/news/api", date(2024, 11, 4))
RELEASE_NOTES = _xai("xAI API release notes", "https://docs.grok.com/docs/release-notes", None)
GROK3_LAUNCH = _xai("Grok 3 Beta — The Age of Reasoning Agents", "https://spacexsi.com/news/grok-3", date(2025, 2, 19))
GROK4_LAUNCH = _xai("Grok 4", "https://spacexsi.com/news/grok-4", date(2025, 7, 9))
GROK_CODE_FAST_1 = _xai("Grok Code Fast 1", "https://spacexsi.com/news/grok-code-fast-1", date(2025, 8, 28))
GROK4_FAST = _xai("Grok 4 Fast", "https://spacexsi.com/news/grok-4-fast", date(2025, 9, 19))
GROK41_FAST = _xai("Grok 4.1 Fast and Agent Tools API", "https://spacexsi.com/news/grok-4-1-fast", date(2025, 11, 19))

NO_ARCHIVE = "web.archive.org could not be fetched in this stage, so no archived pricing page was read"


def _model(
    model_id: str,
    display_name: str,
    api_model_id: str | None,
    tier: ModelTier,
    tier_reason: str,
    release_date: date,
    context_window_tokens: int | None,
    input_modalities: tuple[Modality, ...],
    pricing,
    specification_source,
    *,
    weights: bool = False,
) -> ModelRecord:
    return ModelRecord(
        id=model_id,
        display_name=display_name,
        api_model_id=api_model_id,
        provider_id="xai",
        tier=tier,
        tier_reason=tier_reason,
        release_date=release_date,
        context_window_tokens=context_window_tokens,
        input_modalities=input_modalities,
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.OPEN_WEIGHT if weights else WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_WEIGHTS if weights else Availability.OFFICIAL_API,
        pricing=pricing,
        specification_source=specification_source,
        verified_at=STAGE_DATE,
        archived_at=STAGE_DATE,
    )


TEXT = (Modality.TEXT,)
TEXT_IMAGE = (Modality.TEXT, Modality.IMAGE)

MODELS: tuple[ModelRecord, ...] = (
    _model(
        "grok-1",
        "Grok-1",
        None,
        ModelTier.FRONTIER,
        "xAI's flagship model at release (March 2024): open base-model checkpoint (314B MoE, Apache 2.0) of Grok-1, "
        "the model behind Grok since November 2023; not fine-tuned.",
        date(2024, 3, 17),
        8192,
        TEXT,
        not_applicable_pricing(GROK_OS, "Official open weights under Apache 2.0; no xAI token price applies."),
        GROK1_GITHUB,
        weights=True,
    ),
    _model(
        "grok-beta",
        "Grok Beta",
        "grok-beta",
        ModelTier.FRONTIER,
        "Only model of xAI's API at release (November 2024 public beta); xAI called grok-beta a provisional name.",
        date(2024, 11, 4),
        128_000,
        TEXT,
        not_reported_pricing(
            API_BETA,
            "The launch post gives no per-token price, only $25 of free API credits per month through 2024; "
            + NO_ARCHIVE + ".",
        ),
        API_BETA,
    ),
    _model(
        "grok-2-1212",
        "Grok 2 (1212)",
        "grok-2-1212",
        ModelTier.FRONTIER,
        "Flagship text model of xAI's API at release (December 2024), succeeding grok-beta. Release date read from "
        "the -1212 suffix (xAI docs: <modelname>-<date> names a specific release); release notes list it under "
        "December 2024.",
        date(2024, 12, 12),
        None,
        TEXT,
        not_reported_pricing(RELEASE_NOTES, "The release notes give no price; " + NO_ARCHIVE + "."),
        RELEASE_NOTES,
    ),
    _model(
        "grok-2-vision-1212",
        "Grok 2 Vision (1212)",
        "grok-2-vision-1212",
        ModelTier.FRONTIER,
        "Flagship vision model of xAI's API at release (December 2024), succeeding grok-vision-beta. Release date "
        "read from the -1212 suffix; release notes list it under December 2024.",
        date(2024, 12, 12),
        None,
        TEXT_IMAGE,
        not_reported_pricing(RELEASE_NOTES, "The release notes give no price; " + NO_ARCHIVE + "."),
        RELEASE_NOTES,
    ),
    _model(
        "grok-3",
        "Grok 3",
        "grok-3",
        ModelTier.FRONTIER,
        "Flagship at release (Grok 3 Beta announced February 19, 2025); xAI's release notes list the Grok 3 models "
        "as generally available on the API in April 2025. xAI's SDK also lists a grok-3-fast id.",
        date(2025, 2, 19),
        None,
        TEXT,
        not_reported_pricing(
            GROK3_LAUNCH,
            "The announcement gives no API price (API followed in April 2025); " + NO_ARCHIVE + ".",
        ),
        GROK3_LAUNCH,
    ),
    _model(
        "grok-3-mini",
        "Grok 3 mini",
        "grok-3-mini",
        ModelTier.LITE,
        "Smaller, cheaper sibling of Grok 3 at release (February 19, 2025); API availability in April 2025 per xAI's "
        "release notes. xAI's SDK also lists a grok-3-mini-fast id.",
        date(2025, 2, 19),
        None,
        TEXT,
        not_reported_pricing(
            GROK3_LAUNCH,
            "The announcement gives no API price (API followed in April 2025); " + NO_ARCHIVE + ".",
        ),
        GROK3_LAUNCH,
    ),
    _model(
        "grok-4-0709",
        "Grok 4",
        "grok-4-0709",
        ModelTier.FRONTIER,
        "Flagship at release (July 2025); xAI's SDK model list also carries the grok-4 and grok-4-latest alias ids.",
        date(2025, 7, 9),
        256_000,
        TEXT_IMAGE,
        not_reported_pricing(GROK4_LAUNCH, "The launch post gives no API price; " + NO_ARCHIVE + "."),
        GROK4_LAUNCH,
    ),
    _model(
        "grok-2",
        "Grok 2",
        None,
        ModelTier.LITE,
        "Legacy open-weights release at release (August 23, 2025, model card published on Hugging Face): the "
        "post-trained Grok 2 used at xAI in 2024, below Grok 4 and Grok 3 in xAI's lineup then.",
        date(2025, 8, 23),
        131_072,
        TEXT,
        not_applicable_pricing(
            GROK2_HF, "Official weights under the Grok 2 Community License Agreement; no xAI token price applies."
        ),
        GROK2_HF_CONFIG,
        weights=True,
    ),
    _model(
        "grok-code-fast-1",
        "Grok Code Fast 1",
        "grok-code-fast-1",
        ModelTier.LITE,
        "Low-cost, fast agentic coding model at release (August 2025), priced well below Grok 4.",
        date(2025, 8, 28),
        None,
        TEXT,
        reported_pricing(GROK_CODE_FAST_1, 0.20, 0.02, 1.50),
        GROK_CODE_FAST_1,
    ),
    _model(
        "grok-4-fast",
        "Grok 4 Fast",
        "grok-4-fast-reasoning",
        ModelTier.LITE,
        "Cost-efficient model below Grok 4 at release (September 2025). grok-4-fast-reasoning and "
        "grok-4-fast-non-reasoning share the same weights, steered by system prompt.",
        date(2025, 9, 19),
        2_000_000,
        TEXT,
        reported_pricing_bands(
            GROK4_FAST,
            (
                reported_band(
                    "standard-under-128k",
                    "Standard under 128K",
                    "Launch xAI API price per 1M tokens for prompts under 128K tokens",
                    0.20,
                    0.05,
                    0.50,
                    is_base=True,
                ),
                reported_band(
                    "long-context-from-128k",
                    "Long context from 128K",
                    "Launch xAI API price per 1M tokens for prompts of 128K tokens or more",
                    0.40,
                    None,
                    1.00,
                ),
            ),
        ),
        GROK4_FAST,
    ),
    _model(
        "grok-4-1-fast",
        "Grok 4.1 Fast",
        "grok-4-1-fast-reasoning",
        ModelTier.LITE,
        "Cost-efficient agentic tool-calling model at release (November 2025); also served as "
        "grok-4-1-fast-non-reasoning for instant responses.",
        date(2025, 11, 19),
        2_000_000,
        TEXT,
        reported_pricing(GROK41_FAST, 0.20, 0.05, 0.50),
        GROK41_FAST,
    ),
)


def _score(model_id: str, benchmark_id: str, value: float, src, *setup: tuple[str, str]) -> BenchmarkScore:
    return BenchmarkScore(
        model_id=model_id,
        benchmark_id=benchmark_id,
        value=value,
        setup=tuple(SetupDetail(label=label, value=text) for label, text in setup),
        source=src,
    )


THINK = ("Mode", "Grok 3 Beta (Think) reasoning table")
MINI_THINK = ("Mode", "Grok 3 mini Beta (Think) reasoning table")
NON_REASONING = ("Mode", "Non-reasoning table (setup not stated)")
LCB_WINDOW = ("Problems", "LiveCodeBench 10/1/2024–2/1/2025")

SCORES: tuple[BenchmarkScore, ...] = (
    # Grok 3 (first-listed table is the reasoning table)
    _score("grok-3", "aime-2025", 77.3, GROK3_LAUNCH, THINK, ("Also reported", "93.3 (cons@64)")),
    _score(
        "grok-3", "aime-2024", 83.9, GROK3_LAUNCH, THINK,
        ("Also reported", "93.3 (cons@64); 52.2 (non-reasoning)"),
    ),
    _score("grok-3", "gpqa-diamond", 80.2, GROK3_LAUNCH, THINK, ("Also reported", "84.6 (cons@64)")),
    _score(
        "grok-3", "livecodebench", 70.6, GROK3_LAUNCH, THINK, LCB_WINDOW,
        ("Also reported", "79.4 (cons@64); 57.0 (non-reasoning)"),
    ),
    _score("grok-3", "mmmu", 76.0, GROK3_LAUNCH, THINK, ("Also reported", "78 (cons@64); 73.2 (non-reasoning)")),
    _score("grok-3", "mmlu-pro", 79.9, GROK3_LAUNCH, NON_REASONING),
    _score("grok-3", "simpleqa", 43.6, GROK3_LAUNCH, NON_REASONING),
    # Grok 3 mini
    _score("grok-3-mini", "aime-2025", 82.0, GROK3_LAUNCH, MINI_THINK, ("Also reported", "90.8 (cons@64)")),
    _score(
        "grok-3-mini", "aime-2024", 89.5, GROK3_LAUNCH, MINI_THINK,
        ("Also reported", "95.8 (cons@64); 39.7 (non-reasoning)"),
    ),
    _score("grok-3-mini", "gpqa-diamond", 80.3, GROK3_LAUNCH, MINI_THINK, ("Also reported", "84 (cons@64)")),
    _score(
        "grok-3-mini", "livecodebench", 74.8, GROK3_LAUNCH, MINI_THINK, LCB_WINDOW,
        ("Also reported", "80.4 (cons@64); 41.5 (non-reasoning)"),
    ),
    _score("grok-3-mini", "mmlu-pro", 78.9, GROK3_LAUNCH, NON_REASONING),
    _score("grok-3-mini", "simpleqa", 21.7, GROK3_LAUNCH, NON_REASONING),
    _score("grok-3-mini", "mmmu", 69.4, GROK3_LAUNCH, NON_REASONING),
    # Grok 4
    _score(
        "grok-4-0709", "hle-tools", 38.6, GROK4_LAUNCH,
        ("Tools", "Python + Internet"), ("Dataset", "Full set (April 3, 2025)"), ("Metric", "pass@1"),
    ),
    _score("grok-4-0709", "hle", 25.4, GROK4_FAST, ("Tools", "No tools"), ("Metric", "pass@1")),
    _score("grok-4-0709", "gpqa-diamond", 87.5, GROK4_FAST, ("Metric", "pass@1"), ("Tools", "None listed")),
    _score(
        "grok-4-0709", "livecodebench", 79.0, GROK4_LAUNCH,
        ("Problems", "LiveCodeBench Jan–May"), ("Tools", "No tools"), ("Also reported", "79.3 (with Python)"),
    ),
    _score(
        "grok-4-0709", "aime-2025", 91.7, GROK4_LAUNCH,
        ("Tools", "No tools"), ("Also reported", "98.8 (with Python)"),
    ),
    _score("grok-4-0709", "browsecomp", 43.0, GROK4_FAST, ("Table", "Search and browsing benchmarks (pass@1)")),
    _score("grok-4-0709", "simpleqa-tools", 94.0, GROK4_FAST, ("Table", "Search and browsing benchmarks (pass@1)")),
    # Grok Code Fast 1
    _score(
        "grok-code-fast-1", "swe-bench-verified", 70.8, GROK_CODE_FAST_1,
        ("Subset", "Full SWE-Bench-Verified"), ("Harness", "xAI internal harness"),
    ),
    # Grok 4 Fast
    _score("grok-4-fast", "gpqa-diamond", 85.7, GROK4_FAST, ("Metric", "pass@1")),
    _score("grok-4-fast", "aime-2025", 92.0, GROK4_FAST, ("Metric", "pass@1"), ("Tools", "No tools")),
    _score("grok-4-fast", "hle", 20.0, GROK4_FAST, ("Metric", "pass@1"), ("Tools", "No tools")),
    _score("grok-4-fast", "livecodebench", 80.0, GROK4_FAST, ("Metric", "pass@1"), ("Problems", "LiveCodeBench Jan–May")),
    _score("grok-4-fast", "browsecomp", 44.9, GROK4_FAST, ("Table", "Search and browsing benchmarks (pass@1)")),
    _score("grok-4-fast", "simpleqa-tools", 95.0, GROK4_FAST, ("Table", "Search and browsing benchmarks (pass@1)")),
)

BENCHMARKS = ()
