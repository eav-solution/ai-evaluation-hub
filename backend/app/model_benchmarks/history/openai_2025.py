"""OpenAI model history, 2025-01-01 to 2026-12-06 (stage module; see history/__init__.py)."""

from datetime import date

from app.model_benchmarks.builders import (
    not_applicable_pricing,
    not_reported_pricing,
    reported_pricing,
    source,
)
from app.model_benchmarks.types import (
    Availability,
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


def _openai(title: str, url: str, published_at: date | None = None) -> SourceReference:
    return source(title, "OpenAI", "openai", url, published_at, verified_at=STAGE_DATE)


def _docs(model: str) -> SourceReference:
    return _openai(
        f"{model} model documentation", f"https://developers.openai.com/api/docs/models/{model}"
    )


def _with_note(pricing: ModelPricing, note: str) -> ModelPricing:
    return pricing.model_copy(update={"note": note})


CHANGELOG = _openai("OpenAI API changelog", "https://developers.openai.com/api/docs/changelog")
O3_MINI_POST = _openai("OpenAI o3-mini", "https://openai.com/index/openai-o3-mini/", date(2025, 1, 31))
GPT45_POST = _openai("Introducing GPT-4.5", "https://openai.com/index/introducing-gpt-4-5/", date(2025, 2, 27))
AGENT_TOOLS_POST = _openai(
    "New tools for building agents", "https://openai.com/index/new-tools-for-building-agents/", date(2025, 3, 11)
)
GPT41_POST = _openai("GPT-4.1 announcement", "https://openai.com/index/gpt-4-1/", date(2025, 4, 14))
O3_O4_POST = _openai(
    "Introducing OpenAI o3 and o4-mini", "https://openai.com/index/introducing-o3-and-o4-mini/", date(2025, 4, 16)
)
GPT_OSS_CARD = _openai(
    "gpt-oss-120b & gpt-oss-20b Model Card", "https://arxiv.org/html/2508.10925v1", date(2025, 8, 8)
)
GPT_OSS_120B_HF = _openai("openai/gpt-oss-120b", "https://huggingface.co/openai/gpt-oss-120b")
GPT_OSS_20B_HF = _openai("openai/gpt-oss-20b", "https://huggingface.co/openai/gpt-oss-20b")
GPT5_DEV_POST = _openai(
    "Introducing GPT-5 for developers", "https://openai.com/index/introducing-gpt-5-for-developers/", date(2025, 8, 7)
)
CODEX_UPGRADES_POST = _openai(
    "Codex upgrades announcement (GPT-5-Codex)", "https://openai.com/index/introducing-upgrades-to-codex/", date(2025, 9, 15)
)
GPT51_DEV_POST = _openai(
    "GPT-5.1 for developers announcement",
    "https://openai.com/index/gpt-5-1-for-developers/",
    date(2025, 11, 13),
)
CODEX_MAX_POST = _openai(
    "GPT-5.1-Codex-Max announcement", "https://openai.com/index/gpt-5-1-codex-max/", date(2025, 11, 19)
)
GPT52_POST = _openai("Introducing GPT-5.2", "https://openai.com/index/introducing-gpt-5-2/", date(2025, 12, 11))
GPT52_CODEX_POST = _openai(
    "Introducing GPT-5.2-Codex", "https://openai.com/index/introducing-gpt-5-2-codex/", date(2025, 12, 18)
)
GPT53_CODEX_POST = _openai(
    "Introducing GPT-5.3-Codex", "https://openai.com/index/introducing-gpt-5-3-codex/", date(2026, 2, 5)
)
GPT54_POST = _openai("Introducing GPT-5.4", "https://openai.com/index/introducing-gpt-5-4/", date(2026, 3, 5))
GPT54_MINI_POST = _openai(
    "Introducing GPT-5.4 mini and nano",
    "https://openai.com/index/introducing-gpt-5-4-mini-and-nano/",
    date(2026, 3, 17),
)
GPT55_POST = _openai("Introducing GPT-5.5", "https://openai.com/index/introducing-gpt-5-5/", date(2026, 4, 23))
GPT6_ASTRA_POST = _openai("GPT-6 Astra: A new generation of intelligence", "https://openai.com/index/gpt-6-astra/", date(2026, 9, 3))
GPT6_SOL_POST = _openai("Introducing GPT-6 Sol and Luna", "https://openai.com/index/introducing-gpt-6-sol-and-luna/")
GPT61_SOL_POST = _openai("Introducing GPT-6.1 Sol", "https://openai.com/index/introducing-gpt-6-1-sol/", date(2026, 9, 29))

NO_ARCHIVE = "web.archive.org could not be fetched for the launch pricing page"
TEXT = (Modality.TEXT,)
TEXT_IMAGE = (Modality.TEXT, Modality.IMAGE)


def _model(
    model_id: str,
    display_name: str,
    api_model_id: str,
    tier: ModelTier,
    tier_reason: str,
    release_date: date,
    context_window_tokens: int | None,
    input_modalities: tuple[Modality, ...],
    pricing: ModelPricing,
    specification_source: SourceReference,
    *,
    weights_status: WeightsStatus = WeightsStatus.CLOSED,
    availability: Availability = Availability.OFFICIAL_API,
) -> ModelRecord:
    return ModelRecord(
        id=model_id,
        display_name=display_name,
        api_model_id=api_model_id,
        provider_id="openai",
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


def _launch_price_not_found(src: SourceReference, docs_price: str) -> ModelPricing:
    return not_reported_pricing(
        src,
        f"The announcement states no API price and {NO_ARCHIVE}. The current model documentation lists "
        f"{docs_price} per 1M tokens, without saying it is the launch price.",
    )


MODELS: tuple[ModelRecord, ...] = (
    _model(
        "o3-mini-2025-01-31", "OpenAI o3-mini", "o3-mini-2025-01-31", ModelTier.MID_RANGE,
        "Small reasoning model at release (January 2025), between o1 and GPT-4o mini in OpenAI's lineup; "
        "the o3-mini alias pointed to this snapshot.",
        date(2025, 1, 31), 200_000, TEXT,
        _launch_price_not_found(O3_MINI_POST, "$1.10 input, $0.55 cached input and $4.40 output"),
        _docs("o3-mini"),
    ),
    _model(
        "gpt-4-5-preview-2025-02-27", "GPT-4.5 Preview", "gpt-4.5-preview-2025-02-27", ModelTier.FRONTIER,
        "Research preview of OpenAI's largest GPT model at release (February 2025); the gpt-4.5-preview alias "
        "pointed to this snapshot.",
        date(2025, 2, 27), 128_000, TEXT_IMAGE,
        _launch_price_not_found(GPT45_POST, "$75 input, $37.50 cached input and $150 output"),
        _docs("gpt-4.5-preview"),
    ),
    _model(
        "computer-use-preview-2025-03-11", "OpenAI computer-use-preview", "computer-use-preview-2025-03-11",
        ModelTier.MID_RANGE,
        "Specialized Computer-Using Agent model for the computer use tool at release (March 2025), a research "
        "preview for usage tiers 3-5; the computer-use-preview alias pointed to this snapshot.",
        date(2025, 3, 11), 8_192, TEXT_IMAGE,
        _with_note(
            reported_pricing(AGENT_TOOLS_POST, 3.0, None, 12.0),
            "Launch price from the announcement; computer use tool calls carry separate fees.",
        ),
        _docs("computer-use-preview"),
    ),
    _model(
        "gpt-4o-search-preview-2025-03-11", "GPT-4o Search Preview", "gpt-4o-search-preview-2025-03-11",
        ModelTier.MID_RANGE,
        "GPT-4o-class model fine-tuned for web search in Chat Completions at release (March 2025); the "
        "gpt-4o-search-preview alias pointed to this snapshot.",
        date(2025, 3, 11), 128_000, TEXT,
        not_reported_pricing(
            AGENT_TOOLS_POST,
            "The announcement prices GPT-4o search at $30 per thousand queries but states no token price, and "
            f"{NO_ARCHIVE}. The current model documentation lists $2.50 input and $10 output per 1M tokens.",
        ),
        _docs("gpt-4o-search-preview"),
    ),
    _model(
        "gpt-4o-mini-search-preview-2025-03-11", "GPT-4o mini Search Preview",
        "gpt-4o-mini-search-preview-2025-03-11", ModelTier.LITE,
        "Small, low-cost search model in Chat Completions at release (March 2025); the "
        "gpt-4o-mini-search-preview alias pointed to this snapshot.",
        date(2025, 3, 11), 128_000, TEXT,
        not_reported_pricing(
            AGENT_TOOLS_POST,
            "The announcement prices GPT-4o mini search at $25 per thousand queries but states no token price, "
            f"and {NO_ARCHIVE}. The current model documentation lists $0.15 input and $0.60 output per 1M tokens.",
        ),
        _docs("gpt-4o-mini-search-preview"),
    ),
    _model(
        "o1-pro-2025-03-19", "OpenAI o1-pro", "o1-pro-2025-03-19", ModelTier.FRONTIER,
        "Highest-compute o1 variant at release (API, March 2025), Responses API only; the o1-pro alias "
        "pointed to this snapshot.",
        date(2025, 3, 19), 200_000, TEXT_IMAGE,
        not_reported_pricing(
            CHANGELOG,
            f"The changelog entry states no price and {NO_ARCHIVE}. The current model documentation lists "
            "$150 input and $600 output per 1M tokens, without saying it is the launch price.",
        ),
        _docs("o1-pro"),
    ),
    _model(
        "gpt-4-1-2025-04-14", "GPT-4.1", "gpt-4.1-2025-04-14", ModelTier.MID_RANGE,
        "Flagship non-reasoning model at release (April 2025), below the o-series reasoning models; the "
        "gpt-4.1 alias pointed to this snapshot.",
        date(2025, 4, 14), 1_047_576, TEXT_IMAGE,
        _with_note(
            reported_pricing(GPT41_POST, 2.0, 0.5, 8.0),
            "Launch price from the announcement's pricing table; Batch API 50% off.",
        ),
        _docs("gpt-4.1"),
    ),
    _model(
        "gpt-4-1-mini-2025-04-14", "GPT-4.1 mini", "gpt-4.1-mini-2025-04-14", ModelTier.LITE,
        "Smaller, faster GPT-4.1 model at release (April 2025); the gpt-4.1-mini alias pointed to this snapshot.",
        date(2025, 4, 14), 1_047_576, TEXT_IMAGE,
        _with_note(
            reported_pricing(GPT41_POST, 0.4, 0.1, 1.6),
            "Launch price from the announcement's pricing table; Batch API 50% off.",
        ),
        _docs("gpt-4.1-mini"),
    ),
    _model(
        "gpt-4-1-nano-2025-04-14", "GPT-4.1 nano", "gpt-4.1-nano-2025-04-14", ModelTier.LITE,
        "Fastest and cheapest GPT-4.1 model at release (April 2025); the gpt-4.1-nano alias pointed to this "
        "snapshot.",
        date(2025, 4, 14), 1_047_576, TEXT_IMAGE,
        _with_note(
            reported_pricing(GPT41_POST, 0.1, 0.025, 0.4),
            "Launch price from the announcement's pricing table; Batch API 50% off.",
        ),
        _docs("gpt-4.1-nano"),
    ),
    _model(
        "o3-2025-04-16", "OpenAI o3", "o3-2025-04-16", ModelTier.FRONTIER,
        "OpenAI's most capable reasoning model at release (April 2025); the o3 alias pointed to this snapshot.",
        date(2025, 4, 16), 200_000, TEXT_IMAGE,
        not_reported_pricing(
            O3_O4_POST,
            f"The announcement states no API price and {NO_ARCHIVE}. The 2025-06-10 changelog entry says o3 prices "
            "were reduced, without figures; the current documentation lists $2 input, $0.50 cached input and $8 "
            "output per 1M tokens.",
        ),
        _docs("o3"),
    ),
    _model(
        "o4-mini-2025-04-16", "OpenAI o4-mini", "o4-mini-2025-04-16", ModelTier.MID_RANGE,
        "Fast, cost-efficient small reasoning model at release (April 2025), below o3; the o4-mini alias "
        "pointed to this snapshot.",
        date(2025, 4, 16), 200_000, TEXT_IMAGE,
        _launch_price_not_found(O3_O4_POST, "$1.10 input, $0.275 cached input and $4.40 output"),
        _docs("o4-mini"),
    ),
    _model(
        "o3-pro-2025-06-10", "OpenAI o3-pro", "o3-pro-2025-06-10", ModelTier.FRONTIER,
        "Highest-compute o3 variant at release (June 2025), Responses API only; the o3-pro alias pointed to "
        "this snapshot.",
        date(2025, 6, 10), 200_000, TEXT_IMAGE,
        not_reported_pricing(
            CHANGELOG,
            f"The 2025-06-10 changelog entry states no price and {NO_ARCHIVE}. The current model documentation "
            "lists $20 input and $80 output per 1M tokens, without saying it is the launch price.",
        ),
        _docs("o3-pro"),
    ),
    _model(
        "o3-deep-research-2025-06-26", "OpenAI o3-deep-research", "o3-deep-research-2025-06-26",
        ModelTier.FRONTIER,
        "o3-based deep research model for multi-step web research at release (API, June 2025); the "
        "o3-deep-research alias pointed to this snapshot.",
        date(2025, 6, 24), 200_000, TEXT_IMAGE,
        not_reported_pricing(
            CHANGELOG,
            f"The changelog entry states no price and {NO_ARCHIVE}. The current model documentation lists "
            "$10 input, $2.50 cached input and $40 output per 1M tokens.",
        ),
        _docs("o3-deep-research"),
    ),
    _model(
        "o4-mini-deep-research-2025-06-26", "OpenAI o4-mini-deep-research", "o4-mini-deep-research-2025-06-26",
        ModelTier.MID_RANGE,
        "Smaller, cheaper o4-mini-based deep research model at release (API, June 2025); the "
        "o4-mini-deep-research alias pointed to this snapshot.",
        date(2025, 6, 24), 200_000, TEXT_IMAGE,
        not_reported_pricing(
            CHANGELOG,
            f"The changelog entry states no price and {NO_ARCHIVE}. The current model documentation lists "
            "$2 input, $0.50 cached input and $8 output per 1M tokens.",
        ),
        _docs("o4-mini-deep-research"),
    ),
    _model(
        "gpt-oss-120b", "gpt-oss-120b", "gpt-oss-120b", ModelTier.MID_RANGE,
        "OpenAI's most capable open-weight model at release (August 2025), 117B total / 5.1B active "
        "parameters under Apache 2.0, positioned near o4-mini.",
        date(2025, 8, 5), 131_072, TEXT,
        not_applicable_pricing(GPT_OSS_120B_HF, "Open weights under Apache 2.0; no OpenAI token price."),
        _docs("gpt-oss-120b"),
        weights_status=WeightsStatus.OPEN_WEIGHT,
        availability=Availability.OFFICIAL_WEIGHTS,
    ),
    _model(
        "gpt-oss-20b", "gpt-oss-20b", "gpt-oss-20b", ModelTier.LITE,
        "Medium-sized open-weight model for low-latency and local use at release (August 2025), 21B total / "
        "3.6B active parameters under Apache 2.0.",
        date(2025, 8, 5), 131_072, TEXT,
        not_applicable_pricing(GPT_OSS_20B_HF, "Open weights under Apache 2.0; no OpenAI token price."),
        _docs("gpt-oss-20b"),
        weights_status=WeightsStatus.OPEN_WEIGHT,
        availability=Availability.OFFICIAL_WEIGHTS,
    ),
    _model(
        "gpt-5-2025-08-07", "GPT-5", "gpt-5-2025-08-07", ModelTier.FRONTIER,
        "OpenAI's flagship model at release (August 2025); the gpt-5 alias pointed to this snapshot.",
        date(2025, 8, 7), 400_000, TEXT_IMAGE,
        _with_note(
            reported_pricing(GPT5_DEV_POST, 1.25, None, 10.0),
            "Launch price from the announcement, which states no cached-input price; the current documentation "
            "lists $0.125 cached input.",
        ),
        _docs("gpt-5"),
    ),
    _model(
        "gpt-5-mini-2025-08-07", "GPT-5 mini", "gpt-5-mini-2025-08-07", ModelTier.MID_RANGE,
        "Faster, lower-cost GPT-5 variant at release (August 2025); the gpt-5-mini alias pointed to this snapshot.",
        date(2025, 8, 7), 400_000, TEXT_IMAGE,
        _with_note(
            reported_pricing(GPT5_DEV_POST, 0.25, None, 2.0),
            "Launch price from the announcement, which states no cached-input price; the current documentation "
            "lists $0.025 cached input.",
        ),
        _docs("gpt-5-mini"),
    ),
    _model(
        "gpt-5-nano-2025-08-07", "GPT-5 nano", "gpt-5-nano-2025-08-07", ModelTier.LITE,
        "Fastest, cheapest GPT-5 variant at release (August 2025); the gpt-5-nano alias pointed to this snapshot.",
        date(2025, 8, 7), 400_000, TEXT_IMAGE,
        _with_note(
            reported_pricing(GPT5_DEV_POST, 0.05, None, 0.4),
            "Launch price from the announcement, which states no cached-input price; the current documentation "
            "lists $0.005 cached input.",
        ),
        _docs("gpt-5-nano"),
    ),
    _model(
        "gpt-5-codex", "GPT-5-Codex", "gpt-5-codex", ModelTier.FRONTIER,
        "GPT-5 optimized for agentic coding at release (API on 2025-09-23, after the Codex launch on "
        "2025-09-15), Responses API only.",
        date(2025, 9, 23), 400_000, TEXT_IMAGE,
        _with_note(
            reported_pricing(CODEX_UPGRADES_POST, 1.25, None, 10.0),
            "The announcement states GPT-5-Codex is available at the same price as GPT-5; the GPT-5 launch "
            "price ($1.25 input, $10 output per 1M tokens) is from 'Introducing GPT-5 for developers'.",
        ),
        _docs("gpt-5-codex"),
    ),
    _model(
        "gpt-5-pro-2025-10-06", "GPT-5 pro", "gpt-5-pro-2025-10-06", ModelTier.FRONTIER,
        "Highest-compute GPT-5 variant at release (API, DevDay, October 2025), Responses API only; the "
        "gpt-5-pro alias pointed to this snapshot.",
        date(2025, 10, 6), 400_000, TEXT_IMAGE,
        not_reported_pricing(
            CHANGELOG,
            f"The 2025-10-06 changelog entry states no price and {NO_ARCHIVE}. The GPT-5.2 announcement (December "
            "2025) and the current documentation list $15 input and $120 output per 1M tokens.",
        ),
        _docs("gpt-5-pro"),
    ),
    _model(
        "gpt-5-1-2025-11-13", "GPT-5.1", "gpt-5.1-2025-11-13", ModelTier.FRONTIER,
        "OpenAI's flagship model for coding and agentic work at release (November 2025); the gpt-5.1 alias "
        "pointed to this snapshot.",
        date(2025, 11, 13), 400_000, TEXT_IMAGE,
        _with_note(
            reported_pricing(GPT51_DEV_POST, 1.25, None, 10.0),
            "The announcement states pricing is the same as GPT-5 with cached input 90% cheaper; the GPT-5 "
            "launch price ($1.25 input, $10 output per 1M tokens) is from 'Introducing GPT-5 for developers'.",
        ),
        _docs("gpt-5.1"),
    ),
    _model(
        "gpt-5-1-codex", "GPT-5.1-Codex", "gpt-5.1-codex", ModelTier.FRONTIER,
        "GPT-5.1 optimized for long-running agentic coding at release (November 2025), Responses API only.",
        date(2025, 11, 13), 400_000, TEXT_IMAGE,
        _launch_price_not_found(GPT51_DEV_POST, "$1.25 input, $0.125 cached input and $10 output"),
        _docs("gpt-5.1-codex"),
    ),
    _model(
        "gpt-5-1-codex-mini", "GPT-5.1-Codex-Mini", "gpt-5.1-codex-mini", ModelTier.MID_RANGE,
        "Smaller, lower-cost GPT-5.1-Codex variant at release (November 2025).",
        date(2025, 11, 13), 400_000, TEXT_IMAGE,
        _launch_price_not_found(GPT51_DEV_POST, "$0.25 input, $0.025 cached input and $2 output"),
        _docs("gpt-5.1-codex-mini"),
    ),
    _model(
        "gpt-5-1-codex-max", "GPT-5.1-Codex-Max", "gpt-5.1-codex-max", ModelTier.FRONTIER,
        "OpenAI's most capable agentic coding model at release (Codex on 2025-11-19, Responses API on "
        "2025-12-04).",
        date(2025, 12, 4), 400_000, TEXT_IMAGE,
        _launch_price_not_found(CODEX_MAX_POST, "$1.25 input, $0.125 cached input and $10 output"),
        _docs("gpt-5.1-codex-max"),
    ),
    _model(
        "gpt-5-2-2025-12-11", "GPT-5.2", "gpt-5.2-2025-12-11", ModelTier.FRONTIER,
        "OpenAI's flagship model for professional work at release (December 2025); the gpt-5.2 alias pointed "
        "to this snapshot.",
        date(2025, 12, 11), 400_000, TEXT_IMAGE,
        _with_note(
            reported_pricing(GPT52_POST, 1.75, 0.175, 14.0),
            "Launch price from the announcement's pricing table.",
        ),
        _docs("gpt-5.2"),
    ),
    _model(
        "gpt-5-2-pro-2025-12-11", "GPT-5.2 Pro", "gpt-5.2-pro-2025-12-11", ModelTier.FRONTIER,
        "Highest-compute GPT-5.2 variant at release (December 2025), Responses API only; the gpt-5.2-pro alias "
        "pointed to this snapshot.",
        date(2025, 12, 11), 400_000, TEXT_IMAGE,
        _with_note(
            reported_pricing(GPT52_POST, 21.0, None, 168.0),
            "Launch price from the announcement's pricing table; no cached-input price listed.",
        ),
        _docs("gpt-5.2-pro"),
    ),
    _model(
        "gpt-5-2-codex", "GPT-5.2-Codex", "gpt-5.2-codex", ModelTier.FRONTIER,
        "OpenAI's agentic coding model at release (Codex on 2025-12-18, API on 2026-01-14).",
        date(2026, 1, 14), 400_000, TEXT_IMAGE,
        _launch_price_not_found(GPT52_CODEX_POST, "$1.75 input, $0.175 cached input and $14 output"),
        _docs("gpt-5.2-codex"),
    ),
    _model(
        "gpt-5-3-codex", "GPT-5.3-Codex", "gpt-5.3-codex", ModelTier.FRONTIER,
        "OpenAI's most capable agentic coding model at release (Codex on 2026-02-05, API on 2026-02-24).",
        date(2026, 2, 24), 400_000, TEXT_IMAGE,
        _launch_price_not_found(GPT53_CODEX_POST, "$1.75 input, $0.175 cached input and $14 output"),
        _docs("gpt-5.3-codex"),
    ),
    _model(
        "gpt-5-4-2026-03-05", "GPT-5.4", "gpt-5.4-2026-03-05", ModelTier.FRONTIER,
        "OpenAI's flagship model for coding and professional work at release (March 2026); the gpt-5.4 alias "
        "pointed to this snapshot.",
        date(2026, 3, 5), 1_050_000, TEXT_IMAGE,
        _with_note(
            reported_pricing(GPT54_POST, 2.5, 0.25, 15.0),
            "Launch price from the announcement's pricing table; Batch and Flex half price, Priority double. "
            "The current documentation adds a long-context rate (2x input, 1.5x output above 272K input tokens).",
        ),
        _docs("gpt-5.4"),
    ),
    _model(
        "gpt-5-4-pro-2026-03-05", "GPT-5.4 Pro", "gpt-5.4-pro-2026-03-05", ModelTier.FRONTIER,
        "Highest-compute GPT-5.4 variant at release (March 2026), Responses API only; the gpt-5.4-pro alias "
        "pointed to this snapshot.",
        date(2026, 3, 5), 1_050_000, TEXT_IMAGE,
        _with_note(
            reported_pricing(GPT54_POST, 30.0, None, 180.0),
            "Launch price from the announcement's pricing table; no cached-input price listed.",
        ),
        _docs("gpt-5.4-pro"),
    ),
    _model(
        "gpt-5-4-mini-2026-03-17", "GPT-5.4 mini", "gpt-5.4-mini-2026-03-17", ModelTier.MID_RANGE,
        "OpenAI's strongest mini model for coding, computer use and subagents at release (March 2026); the "
        "gpt-5.4-mini alias pointed to this snapshot.",
        date(2026, 3, 17), 400_000, TEXT_IMAGE,
        _with_note(
            reported_pricing(GPT54_MINI_POST, 0.75, None, 4.5),
            "Launch price from the announcement, which states no cached-input price; the current documentation "
            "lists $0.075 cached input.",
        ),
        _docs("gpt-5.4-mini"),
    ),
    _model(
        "gpt-5-4-nano-2026-03-17", "GPT-5.4 nano", "gpt-5.4-nano-2026-03-17", ModelTier.LITE,
        "OpenAI's cheapest GPT-5.4-class model, API only, at release (March 2026); the gpt-5.4-nano alias "
        "pointed to this snapshot.",
        date(2026, 3, 17), 400_000, TEXT_IMAGE,
        _with_note(
            reported_pricing(GPT54_MINI_POST, 0.2, None, 1.25),
            "Launch price from the announcement, which states no cached-input price; the current documentation "
            "lists $0.02 cached input.",
        ),
        _docs("gpt-5.4-nano"),
    ),
    _model(
        "gpt-5-5-2026-04-23", "GPT-5.5", "gpt-5.5-2026-04-23", ModelTier.FRONTIER,
        "OpenAI's flagship model at release (announced 2026-04-23, in the API from 2026-04-24); the gpt-5.5 "
        "alias pointed to this snapshot.",
        date(2026, 4, 24), 1_050_000, TEXT_IMAGE,
        _with_note(
            reported_pricing(GPT55_POST, 5.0, None, 30.0),
            "Launch price from the announcement, which states no cached-input price; Batch and Flex half price, "
            "Priority 2.5x. The current documentation lists $0.50 cached input and a long-context rate.",
        ),
        _docs("gpt-5.5"),
    ),
    _model(
        "gpt-5-5-pro-2026-04-23", "GPT-5.5 Pro", "gpt-5.5-pro-2026-04-23", ModelTier.FRONTIER,
        "Highest-compute GPT-5.5 variant at release (API from 2026-04-24); the gpt-5.5-pro alias pointed to "
        "this snapshot.",
        date(2026, 4, 24), 1_050_000, TEXT_IMAGE,
        _with_note(
            reported_pricing(GPT55_POST, 30.0, None, 180.0),
            "Launch price from the announcement; the current documentation says GPT-5.5 Pro does not offer a "
            "cached input discount.",
        ),
        _docs("gpt-5.5-pro"),
    ),
    _model(
        "gpt-6-astra", "GPT-6 Astra", "gpt-6-astra", ModelTier.FRONTIER,
        "OpenAI's most capable broadly deployed model at release (September 2026).",
        date(2026, 9, 3), 1_050_000, TEXT_IMAGE,
        _with_note(
            reported_pricing(GPT6_ASTRA_POST, 10.0, None, 50.0),
            "Launch price from the announcement, which says separate rates apply to cache reads and writes; "
            "Fast mode is 2x. The current documentation lists $1 cached input and a long-context rate.",
        ),
        _docs("gpt-6-astra"),
    ),
    _model(
        "gpt-6-sol", "GPT-6 Sol", "gpt-6-sol", ModelTier.MID_RANGE,
        "Lower-cost GPT-6 model for coding and agentic workflows at release (September 2026), below GPT-6 Astra.",
        date(2026, 9, 22), 1_050_000, TEXT_IMAGE,
        _with_note(
            reported_pricing(
                CHANGELOG, 2.0, 0.2, 10.0, condition="Standard API price per 1 million tokens, prompts up to 272K input tokens"
            ),
            "Launch price from the 2026-09-22 changelog entry; the announcement states the same $2 input and "
            "$10 output, 50% below GPT-5.6 Sol's promotional $4 input and $20 output.",
        ),
        _docs("gpt-6-sol"),
    ),
    _model(
        "gpt-6-1-sol", "GPT-6.1 Sol", "gpt-6.1-sol", ModelTier.MID_RANGE,
        "Upgrade to GPT-6 Sol at release (September 2026), near GPT-6 Astra at about a fifth of its price.",
        date(2026, 9, 29), 1_050_000, TEXT_IMAGE,
        _with_note(
            reported_pricing(GPT61_SOL_POST, 2.0, 0.1, 10.0),
            "Launch price from the announcement; the 2026-09-29 changelog adds $2.50 per 1M cache-write tokens.",
        ),
        _docs("gpt-6.1-sol"),
    ),
)


def _score(model_id: str, benchmark_id: str, value: float, src: SourceReference, *setup: tuple[str, str]) -> BenchmarkScore:
    return BenchmarkScore(
        model_id=model_id,
        benchmark_id=benchmark_id,
        value=value,
        setup=tuple(SetupDetail(label=label, value=detail) for label, detail in setup),
        source=src,
    )


HIGH = ("Reasoning effort", "high")
XHIGH = ("Reasoning effort", "xhigh")
NO_TOOLS = ("Tools", "No tools")
WITH_TOOLS = ("Tools", "With tools")
SWE_477 = ("Subset", "Fixed subset of 477 of 500 tasks (23 omitted)")


def _gpt5_table(model_id: str, values: dict[str, float], effort: tuple[str, str] = HIGH) -> tuple[BenchmarkScore, ...]:
    """Scores from the evaluation table of 'Introducing GPT-5 for developers'."""
    setups = {
        "aime-2025": (NO_TOOLS,),
        "gpqa-diamond": (NO_TOOLS,),
        "hle": (NO_TOOLS,),
        "mmmu": (("Split", "Not stated"),),
        "mmmu-pro": (("Variant", "Average of standard and vision"),),
        "charxiv": (("Tools", "Python enabled"),),
        "swe-bench-verified": (SWE_477,),
        "aider-polyglot": (("Edit format", "diff"),),
    }
    return tuple(
        _score(model_id, bench, value, GPT5_DEV_POST, effort, *setups[bench]) for bench, value in values.items()
    )


def _gpt41(model_id: str, values: dict[str, float], aider_diff: float) -> tuple[BenchmarkScore, ...]:
    """Scores from the evaluation table of the GPT-4.1 announcement (non-reasoning models)."""
    setups = {
        "aime-2024": (("Prompting", "Not stated"),),
        "gpqa-diamond": (NO_TOOLS,),
        "mmlu": (("Shots", "Not stated"),),
        "swe-bench-verified": (SWE_477, ("Also reported", "52.1% scoring the 23 omitted tasks as 0")),
        "aider-polyglot": (("Edit format", "whole"), ("Also reported", f"{aider_diff}% (diff)")),
        "ifeval": (("Prompting", "Not stated"),),
        "mmmu": (("Split", "Not stated"),),
        "mathvista": (("Split", "Not stated"),),
        "charxiv": (("Variant", "CharXiv-R (reasoning)"),),
        "video-mme": (("Category", "Long videos, no subtitles"),),
    }
    return tuple(_score(model_id, b, v, GPT41_POST, *setups[b]) for b, v in values.items())


def _oss(model_id: str, rows: dict[str, tuple[float, float, float]]) -> tuple[BenchmarkScore, ...]:
    """Table 3 of the gpt-oss model card: (low, medium, high) reasoning; pass@1 at high is the headline."""
    tools = {
        "aime-2024": NO_TOOLS,
        "aime-2025": NO_TOOLS,
        "gpqa-diamond": NO_TOOLS,
        "hle": NO_TOOLS,
        "codeforces": NO_TOOLS,
    }
    out = []
    for bench, (low, medium, high) in rows.items():
        setup = [HIGH, ("Sampling", "pass@1")]
        if bench in tools:
            setup.append(tools[bench])
        setup.append(("Also reported", f"low {low}, medium {medium}"))
        out.append(_score(model_id, bench, high, GPT_OSS_CARD, *setup))
    return tuple(out)


SCORES: tuple[BenchmarkScore, ...] = (
    # o3-mini launch post (charts; only the o3-mini (high) bars carry stated values)
    _score("o3-mini-2025-01-31", "aime-2024", 83.6, O3_MINI_POST, HIGH),
    _score("o3-mini-2025-01-31", "gpqa-diamond", 77.0, O3_MINI_POST, HIGH),
    _score("o3-mini-2025-01-31", "codeforces", 2073, O3_MINI_POST, HIGH),
    _score("o3-mini-2025-01-31", "swe-bench-verified", 48.9, O3_MINI_POST, HIGH, SWE_477),
    # GPT-4.5 launch post evaluation table
    _score("gpt-4-5-preview-2025-02-27", "aime-2024", 36.7, GPT45_POST, ("Prompting", "Not stated")),
    _score("gpt-4-5-preview-2025-02-27", "mmmu", 74.4, GPT45_POST, ("Split", "Not stated")),
    _score(
        "gpt-4-5-preview-2025-02-27", "swe-bench-verified", 38.0, GPT45_POST,
        ("Harness", "Best internal performance (per the post's footnote)"),
    ),
    # Search previews: SimpleQA from the agent tools announcement
    _score("gpt-4o-search-preview-2025-03-11", "simpleqa-tools", 90.0, AGENT_TOOLS_POST, ("Tools", "Built-in web search")),
    _score("gpt-4o-mini-search-preview-2025-03-11", "simpleqa-tools", 88.0, AGENT_TOOLS_POST, ("Tools", "Built-in web search")),
    # GPT-4.1 family
    *_gpt41(
        "gpt-4-1-2025-04-14",
        {
            "aime-2024": 48.1, "gpqa-diamond": 66.3, "mmlu": 90.2, "swe-bench-verified": 54.6,
            "aider-polyglot": 51.6, "ifeval": 87.4, "mmmu": 74.8, "mathvista": 72.2, "charxiv": 56.7,
            "video-mme": 72.0,
        },
        aider_diff=52.9,
    ),
    *_gpt41(
        "gpt-4-1-mini-2025-04-14",
        {
            "aime-2024": 49.6, "gpqa-diamond": 65.0, "mmlu": 87.5, "swe-bench-verified": 23.6,
            "aider-polyglot": 34.7, "ifeval": 84.1, "mmmu": 72.7, "mathvista": 73.1, "charxiv": 56.8,
        },
        aider_diff=31.6,
    ),
    *_gpt41(
        "gpt-4-1-nano-2025-04-14",
        {
            "aime-2024": 29.4, "gpqa-diamond": 50.3, "mmlu": 80.1, "aider-polyglot": 9.8, "ifeval": 74.5,
            "mmmu": 55.4, "mathvista": 56.2, "charxiv": 40.5,
        },
        aider_diff=6.2,
    ),
    *_gpt5_table("gpt-4-1-2025-04-14", {"aime-2025": 46.4, "hle": 5.4, "mmmu-pro": 60.3}, ("Reasoning", "None (non-reasoning model)")),
    *_gpt5_table("gpt-4-1-mini-2025-04-14", {"aime-2025": 40.2, "hle": 3.7, "mmmu-pro": 58.9}, ("Reasoning", "None (non-reasoning model)")),
    *_gpt5_table("gpt-4-1-nano-2025-04-14", {"mmmu-pro": 33.0}, ("Reasoning", "None (non-reasoning model)")),
    # o3 / o4-mini: launch post states AIME 2025 with tools; the rest from the GPT-5 developer table
    _score(
        "o3-2025-04-16", "aime-2025-tools", 98.4, O3_O4_POST, HIGH, ("Tools", "Python interpreter"),
        ("Sampling", "pass@1"), ("Also reported", "100% consensus@8"),
    ),
    _score(
        "o4-mini-2025-04-16", "aime-2025-tools", 99.5, O3_O4_POST, HIGH, ("Tools", "Python interpreter"),
        ("Sampling", "pass@1"), ("Also reported", "100% consensus@8"),
    ),
    *_gpt5_table(
        "o3-2025-04-16",
        {
            "gpqa-diamond": 83.3, "hle": 20.2, "mmmu": 82.9, "mmmu-pro": 76.4, "charxiv": 78.6,
            "swe-bench-verified": 69.1, "aider-polyglot": 79.6,
        },
    ),
    *_gpt5_table(
        "o4-mini-2025-04-16",
        {
            "gpqa-diamond": 81.4, "hle": 14.7, "mmmu": 81.6, "mmmu-pro": 73.4, "charxiv": 72.0,
            "swe-bench-verified": 68.1, "aider-polyglot": 58.2,
        },
    ),
    # gpt-oss model card, Table 3
    *_oss(
        "gpt-oss-120b",
        {
            "aime-2024": (56.3, 80.4, 95.8), "aime-2025": (50.4, 80.0, 92.5), "gpqa-diamond": (67.1, 73.1, 80.1),
            "hle": (5.2, 8.6, 14.9), "mmlu": (85.9, 88.0, 90.0), "swe-bench-verified": (47.9, 52.6, 62.4),
            "aider-polyglot": (24.0, 34.2, 44.4), "codeforces": (1595, 2205, 2463),
        },
    ),
    *_oss(
        "gpt-oss-20b",
        {
            "aime-2024": (42.1, 80.0, 92.1), "aime-2025": (37.1, 72.1, 91.7), "gpqa-diamond": (56.8, 66.0, 71.5),
            "hle": (4.2, 7.0, 10.9), "mmlu": (80.4, 84.0, 85.3), "swe-bench-verified": (37.4, 53.2, 60.7),
            "aider-polyglot": (16.6, 26.6, 34.2), "codeforces": (1366, 1998, 2230),
        },
    ),
    # GPT-5 family (developer post table)
    *_gpt5_table(
        "gpt-5-2025-08-07",
        {
            "aime-2025": 94.6, "gpqa-diamond": 85.7, "hle": 24.8, "mmmu": 84.2, "mmmu-pro": 78.4,
            "charxiv": 81.1, "swe-bench-verified": 74.9, "aider-polyglot": 88.0,
        },
    ),
    *_gpt5_table(
        "gpt-5-mini-2025-08-07",
        {
            "aime-2025": 91.1, "gpqa-diamond": 82.3, "hle": 16.7, "mmmu": 81.6, "mmmu-pro": 74.1,
            "charxiv": 75.5, "swe-bench-verified": 71.0, "aider-polyglot": 71.6,
        },
    ),
    *_gpt5_table(
        "gpt-5-nano-2025-08-07",
        {
            "aime-2025": 85.2, "gpqa-diamond": 71.2, "hle": 8.7, "mmmu": 75.6, "mmmu-pro": 62.6,
            "charxiv": 62.7, "swe-bench-verified": 54.7, "aider-polyglot": 48.4,
        },
    ),
    _score("gpt-5-mini-2025-08-07", "swe-bench-pro", 45.7, GPT54_MINI_POST, HIGH, ("Suite", "Public")),
    _score("gpt-5-mini-2025-08-07", "osworld-verified", 42.0, GPT54_MINI_POST, HIGH),
    _score("gpt-5-mini-2025-08-07", "hle-tools", 31.6, GPT54_MINI_POST, HIGH, WITH_TOOLS),
    _score("gpt-5-mini-2025-08-07", "mmmu-pro-tools", 74.1, GPT54_MINI_POST, HIGH, ("Tools", "Python")),
    # GPT-5.1: own developer post first, then the GPT-5.2 table's GPT-5.1 Thinking column
    _score(
        "gpt-5-1-2025-11-13", "swe-bench-verified", 76.3, GPT51_DEV_POST, HIGH,
        ("Subset", "All 500 problems"), ("Harness", "JSON-based apply_patch tool"),
    ),
    _score("gpt-5-1-2025-11-13", "gpqa-diamond", 88.1, GPT51_DEV_POST, HIGH, NO_TOOLS),
    _score("gpt-5-1-2025-11-13", "aime-2025", 94.0, GPT51_DEV_POST, HIGH, NO_TOOLS),
    _score("gpt-5-1-2025-11-13", "mmmu", 85.4, GPT51_DEV_POST, HIGH),
    _score("gpt-5-1-2025-11-13", "swe-bench-pro", 50.8, GPT52_POST, HIGH, ("Suite", "Public")),
    _score("gpt-5-1-2025-11-13", "hle", 25.7, GPT52_POST, HIGH, NO_TOOLS),
    _score("gpt-5-1-2025-11-13", "hle-tools", 42.7, GPT52_POST, HIGH, ("Tools", "Search and Python")),
    _score("gpt-5-1-2025-11-13", "mmmu-pro-tools", 79.0, GPT52_POST, HIGH, ("Tools", "Python")),
    _score("gpt-5-1-2025-11-13", "charxiv", 67.0, GPT52_POST, HIGH, NO_TOOLS, ("Also reported", "80.3% with Python")),
    _score("gpt-5-1-2025-11-13", "browsecomp", 50.8, GPT52_POST, HIGH),
    # GPT-5.1-Codex / Max (Codex-Max post)
    _score(
        "gpt-5-1-codex", "swe-bench-verified", 73.7, CODEX_MAX_POST, HIGH, ("Subset", "All 500 problems"),
        ("Context", "Compaction enabled"),
    ),
    _score(
        "gpt-5-1-codex-max", "swe-bench-verified", 77.9, CODEX_MAX_POST, XHIGH, ("Subset", "All 500 problems"),
        ("Context", "Compaction enabled"),
    ),
    # GPT-5.2 / Pro (GPT-5.2 post; xhigh)
    _score("gpt-5-2-2025-12-11", "gpqa-diamond", 92.4, GPT52_POST, XHIGH, NO_TOOLS),
    _score("gpt-5-2-2025-12-11", "aime-2025", 100.0, GPT52_POST, XHIGH, NO_TOOLS),
    _score("gpt-5-2-2025-12-11", "swe-bench-verified", 80.0, GPT52_POST, XHIGH),
    _score("gpt-5-2-2025-12-11", "swe-bench-pro", 55.6, GPT52_POST, XHIGH, ("Suite", "Public")),
    _score("gpt-5-2-2025-12-11", "hle", 34.5, GPT52_POST, XHIGH, NO_TOOLS),
    _score("gpt-5-2-2025-12-11", "hle-tools", 45.5, GPT52_POST, XHIGH, ("Tools", "Search and Python")),
    _score("gpt-5-2-2025-12-11", "mmmu-pro", 79.5, GPT52_POST, XHIGH, NO_TOOLS),
    _score("gpt-5-2-2025-12-11", "mmmu-pro-tools", 80.4, GPT52_POST, XHIGH, ("Tools", "Python")),
    _score("gpt-5-2-2025-12-11", "charxiv", 82.1, GPT52_POST, XHIGH, NO_TOOLS, ("Also reported", "88.7% with Python")),
    _score("gpt-5-2-2025-12-11", "browsecomp", 65.8, GPT52_POST, XHIGH),
    _score("gpt-5-2-2025-12-11", "osworld-verified", 37.9, GPT53_CODEX_POST, XHIGH),
    _score("gpt-5-2-pro-2025-12-11", "gpqa-diamond", 93.2, GPT52_POST, XHIGH, NO_TOOLS),
    _score("gpt-5-2-pro-2025-12-11", "aime-2025", 100.0, GPT52_POST, XHIGH, NO_TOOLS),
    _score("gpt-5-2-pro-2025-12-11", "hle", 36.6, GPT52_POST, XHIGH, NO_TOOLS),
    _score("gpt-5-2-pro-2025-12-11", "hle-tools", 50.0, GPT52_POST, XHIGH, ("Tools", "Search and Python")),
    _score("gpt-5-2-pro-2025-12-11", "browsecomp", 77.9, GPT52_POST, XHIGH),
    # GPT-5.2-Codex / GPT-5.3-Codex (GPT-5.3-Codex post table, xhigh)
    _score("gpt-5-2-codex", "swe-bench-pro", 56.4, GPT53_CODEX_POST, XHIGH, ("Suite", "Public")),
    _score("gpt-5-2-codex", "osworld-verified", 38.2, GPT53_CODEX_POST, XHIGH),
    _score("gpt-5-3-codex", "swe-bench-pro", 56.8, GPT53_CODEX_POST, XHIGH, ("Suite", "Public")),
    _score("gpt-5-3-codex", "osworld-verified", 64.7, GPT53_CODEX_POST, XHIGH),
    # GPT-5.4 / Pro (GPT-5.4 post, xhigh); CyberGym from the GPT-5.5 post
    _score("gpt-5-4-2026-03-05", "gpqa-diamond", 92.8, GPT54_POST, XHIGH),
    _score("gpt-5-4-2026-03-05", "swe-bench-pro", 57.7, GPT54_POST, XHIGH, ("Suite", "Public")),
    _score("gpt-5-4-2026-03-05", "osworld-verified", 75.0, GPT54_POST, XHIGH),
    _score("gpt-5-4-2026-03-05", "mmmu-pro", 81.2, GPT54_POST, XHIGH, NO_TOOLS),
    _score("gpt-5-4-2026-03-05", "mmmu-pro-tools", 82.1, GPT54_POST, XHIGH, WITH_TOOLS),
    _score(
        "gpt-5-4-2026-03-05", "browsecomp", 82.7, GPT54_POST, XHIGH,
        ("Tools", "ChatGPT search tool with a search blocklist"),
    ),
    _score("gpt-5-4-2026-03-05", "hle", 39.8, GPT54_POST, XHIGH, NO_TOOLS),
    _score("gpt-5-4-2026-03-05", "hle-tools", 52.1, GPT54_POST, XHIGH, WITH_TOOLS),
    _score("gpt-5-4-2026-03-05", "cybergym", 79.0, GPT55_POST, XHIGH),
    _score("gpt-5-4-pro-2026-03-05", "gpqa-diamond", 94.4, GPT54_POST, XHIGH),
    _score(
        "gpt-5-4-pro-2026-03-05", "browsecomp", 89.3, GPT54_POST, XHIGH,
        ("Tools", "ChatGPT search tool with a search blocklist"),
    ),
    _score("gpt-5-4-pro-2026-03-05", "hle", 42.7, GPT54_POST, XHIGH, NO_TOOLS),
    _score("gpt-5-4-pro-2026-03-05", "hle-tools", 58.7, GPT54_POST, XHIGH, WITH_TOOLS),
    # GPT-5.4 mini / nano (xhigh)
    _score("gpt-5-4-mini-2026-03-17", "swe-bench-pro", 54.4, GPT54_MINI_POST, XHIGH, ("Suite", "Public")),
    _score("gpt-5-4-mini-2026-03-17", "gpqa-diamond", 88.0, GPT54_MINI_POST, XHIGH),
    _score("gpt-5-4-mini-2026-03-17", "hle-tools", 41.5, GPT54_MINI_POST, XHIGH, WITH_TOOLS),
    _score("gpt-5-4-mini-2026-03-17", "hle", 28.2, GPT54_MINI_POST, XHIGH, NO_TOOLS),
    _score("gpt-5-4-mini-2026-03-17", "osworld-verified", 72.1, GPT54_MINI_POST, XHIGH),
    _score("gpt-5-4-mini-2026-03-17", "mmmu-pro-tools", 78.0, GPT54_MINI_POST, XHIGH, ("Tools", "Python")),
    _score("gpt-5-4-mini-2026-03-17", "mmmu-pro", 76.6, GPT54_MINI_POST, XHIGH, NO_TOOLS),
    _score("gpt-5-4-nano-2026-03-17", "swe-bench-pro", 52.4, GPT54_MINI_POST, XHIGH, ("Suite", "Public")),
    _score("gpt-5-4-nano-2026-03-17", "gpqa-diamond", 82.8, GPT54_MINI_POST, XHIGH),
    _score("gpt-5-4-nano-2026-03-17", "hle-tools", 37.7, GPT54_MINI_POST, XHIGH, WITH_TOOLS),
    _score("gpt-5-4-nano-2026-03-17", "hle", 24.3, GPT54_MINI_POST, XHIGH, NO_TOOLS),
    _score("gpt-5-4-nano-2026-03-17", "osworld-verified", 39.0, GPT54_MINI_POST, XHIGH),
    _score("gpt-5-4-nano-2026-03-17", "mmmu-pro-tools", 69.5, GPT54_MINI_POST, XHIGH, ("Tools", "Python")),
    _score("gpt-5-4-nano-2026-03-17", "mmmu-pro", 66.1, GPT54_MINI_POST, XHIGH, NO_TOOLS),
    # GPT-5.5 / Pro (xhigh)
    _score("gpt-5-5-2026-04-23", "swe-bench-pro", 58.6, GPT55_POST, XHIGH, ("Suite", "Public")),
    _score("gpt-5-5-2026-04-23", "osworld-verified", 78.7, GPT55_POST, XHIGH),
    _score("gpt-5-5-2026-04-23", "mmmu-pro", 81.2, GPT55_POST, XHIGH, NO_TOOLS),
    _score("gpt-5-5-2026-04-23", "mmmu-pro-tools", 83.2, GPT55_POST, XHIGH, WITH_TOOLS),
    _score("gpt-5-5-2026-04-23", "browsecomp", 84.4, GPT55_POST, XHIGH),
    _score("gpt-5-5-2026-04-23", "gpqa-diamond", 93.6, GPT55_POST, XHIGH),
    _score("gpt-5-5-2026-04-23", "hle", 41.4, GPT55_POST, XHIGH, NO_TOOLS),
    _score("gpt-5-5-2026-04-23", "hle-tools", 52.2, GPT55_POST, XHIGH, WITH_TOOLS),
    _score("gpt-5-5-2026-04-23", "cybergym", 81.8, GPT55_POST, XHIGH),
    _score("gpt-5-5-pro-2026-04-23", "browsecomp", 90.1, GPT55_POST, XHIGH),
    _score("gpt-5-5-pro-2026-04-23", "hle", 43.1, GPT55_POST, XHIGH, NO_TOOLS),
    _score("gpt-5-5-pro-2026-04-23", "hle-tools", 57.2, GPT55_POST, XHIGH, WITH_TOOLS),
    # GPT-6 Astra (maximum score at any effort)
    *(
        _score("gpt-6-astra", bench, value, GPT6_ASTRA_POST, ("Reasoning effort", "Maximum score at any effort"), *extra)
        for bench, value, extra in (
            ("terminal-bench-4-0", 57.9, ()),
            ("deep-swe-1-1", 74.1, ()),
            ("terminal-bench-science-0-1", 64.6, ()),
            ("gpqa-diamond", 96.0, ()),
            ("hle-tools", 57.2, (WITH_TOOLS,)),
            ("browsecomp", 91.5, ()),
            ("sec-bench-pro", 85.4, ()),
        )
    ),
    # GPT-6 Sol
    _score("gpt-6-sol", "deep-swe-1-1", 68.8, GPT6_SOL_POST, ("Reasoning effort", "max")),
)

BENCHMARKS = ()
