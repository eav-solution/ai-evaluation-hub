"""Anthropic model history since 2022-11-30 (stage module; see history/__init__.py)."""

from datetime import date

from app.model_benchmarks.builders import not_reported_pricing, reported_pricing, source
from app.model_benchmarks.history.benchmarks import (
    GK,
    MM,
    MM_UNDERSTANDING,
    PROVIDER_SETUP,
    REASONING,
    _benchmark,
    _info,
    _paper,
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

TEXT_IN = (Modality.TEXT,)
TEXT_IMAGE_IN = (Modality.TEXT, Modality.IMAGE)


def _src(title: str, url: str, published_at: date | None) -> SourceReference:
    return source(title, "Anthropic", "anthropic", url, published_at, verified_at=STAGE_DATE)


def _claude(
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
) -> ModelRecord:
    return ModelRecord(
        id=model_id,
        display_name=display_name,
        api_model_id=api_model_id,
        provider_id="anthropic",
        tier=tier,
        tier_reason=tier_reason,
        release_date=release_date,
        context_window_tokens=context_window_tokens,
        input_modalities=input_modalities,
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=pricing,
        specification_source=specification_source,
        verified_at=STAGE_DATE,
        archived_at=STAGE_DATE,
    )


def _score(
    model_id: str, benchmark_id: str, value: float, src: SourceReference, *setup: tuple[str, str]
) -> BenchmarkScore:
    return BenchmarkScore(
        model_id=model_id,
        benchmark_id=benchmark_id,
        value=value,
        setup=tuple(SetupDetail(label=label, value=text) for label, text in setup),
        source=src,
    )


HARNESS_LIMIT = "Harnesses, tools, prompts, step limits and effort settings can materially affect results."

BENCHMARKS = (
    _benchmark(
        "mmmlu",
        "MMMLU",
        GK,
        "MMMLU (Multilingual MMLU), MMLU test set professionally translated into 14 languages",
        PROVIDER_SETUP,
        _info(
            "Broad academic and professional knowledge measured in languages other than English.",
            "OpenAI's MMMLU: the MMLU test set (57 subjects) translated by professional human translators into "
            "14 languages, from Arabic and Bengali to Swahili, Yoruba and Simplified Chinese.",
            "Multiple-choice accuracy reported as a percentage, usually averaged over the 14 languages.",
            "Higher scores indicate stronger multilingual knowledge and reasoning; random chance is 25%.",
            ("Languages averaged and thinking settings are recorded per score.",),
            ("Not comparable with English-only MMLU scores.",),
        ),
        _paper("MMMLU dataset", "OpenAI", "https://huggingface.co/datasets/openai/MMMLU", None),
    ),
    _benchmark(
        "tau-bench-retail",
        "TAU-bench Retail",
        REASONING,
        "τ-bench retail domain",
        PROVIDER_SETUP,
        _info(
            "Tool-using customer-service agent work in a simulated retail shop, talking with a simulated user "
            "while following the shop's policy.",
            "τ-bench retail domain: domain API tools, a policy document and an LLM-simulated user.",
            "Share of tasks whose final database state matches the goal, reported as a percentage (pass^1).",
            "Higher scores indicate more reliable policy-following tool use.",
            ("Step limits and prompt addenda are recorded per score.",),
            ("The simulated user is itself a language model, which adds run-to-run variance.", HARNESS_LIMIT),
        ),
        _paper(
            "τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains",
            "Yao et al.",
            "https://arxiv.org/abs/2406.12045",
            date(2024, 6, 17),
        ),
    ),
    _benchmark(
        "tau2-bench-retail",
        "τ²-bench Retail",
        REASONING,
        "τ²-bench retail domain",
        PROVIDER_SETUP,
        _info(
            "Tool-using customer-service agent work in a simulated retail shop, as in τ-bench, under the "
            "τ²-bench framework.",
            "τ²-bench retail domain (the τ²-bench release adds a dual-control telecom domain).",
            "Share of tasks completed correctly, reported as a percentage (pass^1).",
            "Higher scores indicate more reliable policy-following tool use.",
            ("Prompt addenda and thinking settings are recorded per score.",),
            ("Not comparable with original τ-bench retail scores.", HARNESS_LIMIT),
        ),
        _paper(
            "τ²-Bench: Evaluating Conversational Agents in a Dual-Control Environment",
            "Barres et al.",
            "https://arxiv.org/abs/2506.07982",
            date(2025, 6, 9),
        ),
    ),
    # terminal-bench-2-0 is defined in history/minimax.py.
    _benchmark(
        "arc-agi-2",
        "ARC-AGI-2",
        REASONING,
        "ARC-AGI-2",
        PROVIDER_SETUP,
        _info(
            "Abstract visual-pattern reasoning puzzles meant to measure fluid intelligence on novel tasks.",
            "ARC-AGI-2: a newly curated, expanded set of input-output grid tasks in the ARC format.",
            "Share of tasks solved, reported as a percentage.",
            "Higher scores indicate stronger novel abstract reasoning.",
            ("Evaluation split and effort settings are recorded per score.",),
            ("Scores depend heavily on test-time compute budgets.",),
        ),
        _paper(
            "ARC-AGI-2: A New Challenge for Frontier AI Reasoning Systems",
            "Chollet et al.",
            "https://arxiv.org/abs/2505.11831",
            date(2025, 5, 17),
        ),
    ),
    _benchmark(
        "osworld",
        "OSWorld",
        MM_UNDERSTANDING,
        "OSWorld (original release, before OSWorld-Verified)",
        PROVIDER_SETUP,
        _info(
            "Open-ended computer-use tasks across real desktop applications, from screenshots.",
            "OSWorld original release: 369 computer tasks, each with an execution-based evaluation script.",
            "Task success rate reported as a percentage.",
            "Higher scores indicate more desktop tasks completed under each reported setup.",
            ("Input type and step limit are recorded per score.",),
            ("Not comparable with OSWorld-Verified or OSWorld 2.x.", HARNESS_LIMIT),
        ),
        _paper(
            "OSWorld: Benchmarking Multimodal Agents for Open-Ended Tasks in Real Computer Environments",
            "Xie et al.",
            "https://arxiv.org/abs/2404.07972",
            date(2024, 4, 11),
        ),
        track=MM,
    ),
)


INSTANT_12_LAUNCH = _src("Releasing Claude Instant 1.2", "https://www.anthropic.com/news/releasing-claude-instant-1-2", date(2023, 8, 9))
CLAUDE_2_LAUNCH = _src("Claude 2", "https://www.anthropic.com/news/claude-2", date(2023, 7, 11))
CLAUDE_2_MODEL_CARD = _src(
    "Model Card and Evaluations for Claude Models",
    "https://assets.claude.com/bd2a28d2535bfb0494cc8e2a3bf135d2e7523226.pdf",
    None,
)
CLAUDE_21_LAUNCH = _src("Introducing Claude 2.1", "https://www.anthropic.com/news/claude-2-1", date(2023, 11, 21))
CLAUDE_3_FAMILY = _src("Introducing the next generation of Claude", "https://www.anthropic.com/news/claude-3-family", date(2024, 3, 4))
CLAUDE_3_HAIKU_LAUNCH = _src("Claude 3 Haiku: our fastest model yet", "https://www.anthropic.com/news/claude-3-haiku", date(2024, 3, 13))
S_35_SONNET = _src("Introducing Claude 3.5 Sonnet", "https://www.anthropic.com/news/claude-3-5-sonnet", date(2024, 6, 21))
S_35_OCT = _src(
    "Introducing computer use, a new Claude 3.5 Sonnet, and Claude 3.5 Haiku",
    "https://www.anthropic.com/news/3-5-models-and-computer-use",
    date(2024, 10, 22),
)
S_35_OCT_CARD = _src(
    "Model Card Addendum: Claude 3.5 Haiku and Upgraded Claude 3.5 Sonnet",
    "https://assets.claude.com/c7822cdc35ad788ec87e14b3a9d45010f1f86c38.pdf",
    None,  # the PDF states no date
)
S_37_SONNET = _src("Claude 3.7 Sonnet and Claude Code", "https://www.anthropic.com/news/claude-3-7-sonnet", date(2025, 2, 24))
S_CLAUDE_4 = _src("Introducing Claude 4", "https://www.anthropic.com/news/claude-4", date(2025, 5, 22))
S_OPUS_41 = _src("Claude Opus 4.1", "https://www.anthropic.com/news/claude-opus-4-1", date(2025, 8, 5))
S_DOCS_OVERVIEW = _src("Models overview", "https://platform.claude.com/docs/en/about-claude/models/overview", None)
S_RELEASE_NOTES = _src("Claude Platform release notes", "https://platform.claude.com/docs/en/release-notes/api", None)
SONNET_45_LAUNCH = _src("Introducing Claude Sonnet 4.5", "https://www.anthropic.com/news/claude-sonnet-4-5", date(2025, 9, 29))
OPUS_45_LAUNCH = _src("Introducing Claude Opus 4.5", "https://www.anthropic.com/news/claude-opus-4-5", date(2025, 11, 24))
OPUS_46_LAUNCH = _src("Introducing Claude Opus 4.6", "https://www.anthropic.com/news/claude-opus-4-6", date(2026, 2, 5))
SONNET_46_LAUNCH = _src("Introducing Claude Sonnet 4.6", "https://www.anthropic.com/news/claude-sonnet-4-6", date(2026, 2, 17))
OPUS_47_LAUNCH = _src("Introducing Claude Opus 4.7", "https://www.anthropic.com/news/claude-opus-4-7", date(2026, 4, 16))
DOCS_OPUS_45 = _src("Claude Opus 4.5 model reference", "https://platform.claude.com/docs/en/models/opus-4-5/overview", None)
DOCS_OPUS_46 = _src("Claude Opus 4.6 model reference", "https://platform.claude.com/docs/en/models/opus-4-6/overview", None)
DOCS_SONNET_46 = _src("Claude Sonnet 4.6 model reference", "https://platform.claude.com/docs/en/models/sonnet-4-6/overview", None)
DOCS_OPUS_47 = _src("Claude Opus 4.7 model reference", "https://platform.claude.com/docs/en/models/opus-4-7/overview", None)
FABLE_5_MYTHOS_5_LAUNCH = _src(
    "Claude Fable 5 and Claude Mythos 5",
    "https://www.anthropic.com/news/claude-fable-5-mythos-5",
    date(2026, 6, 9),
)
FABLE_5_DOCS = _src("Claude Fable 5 model overview", "https://platform.claude.com/docs/en/models/fable-5/overview", None)
MYTHOS_5_DOCS = _src("Claude Mythos 5 model overview", "https://platform.claude.com/docs/en/models/mythos-5/overview", None)
OPUS_5_LAUNCH = _src("Introducing Claude Opus 5", "https://www.anthropic.com/news/claude-opus-5", date(2026, 7, 24))
OPUS_5_DOCS = _src("Claude Opus 5 model overview", "https://platform.claude.com/docs/en/models/opus-5/overview", None)
FABLE_51_MYTHOS_51_LAUNCH = _src(
    "Introducing Claude Fable 5.1 and Claude Mythos 5.1",
    "https://www.anthropic.com/claude-fable-and-mythos-5-1",
    None,  # page gives only "September 2026"
)
FABLE_51_DOCS = _src("Claude Fable 5.1 model overview", "https://platform.claude.com/docs/en/models/fable-5-1/overview", None)
MYTHOS_51_DOCS = _src("Claude Mythos 5.1 model overview", "https://platform.claude.com/docs/en/models/mythos-5-1/overview", None)
FABLE_52_MYTHOS_52_LAUNCH = _src(
    "Introducing Claude Fable 5.2 and Claude Mythos 5.2",
    "https://www.anthropic.com/claude-fable-and-mythos-5-2",
    date(2026, 11, 9),
)
MYTHOS_52_DOCS = _src("Claude Mythos 5.2 model overview", "https://platform.claude.com/docs/en/models/mythos-5-2/overview", None)
HAIKU_45_LAUNCH = _src(
    "Introducing Claude Haiku 4.5", "https://www.anthropic.com/news/claude-haiku-4-5", date(2025, 10, 15)
)  # same URL as catalog ANTHROPIC_HAIKU_45; assembler may reuse catalog-style constant

MODELS: tuple[ModelRecord, ...] = (
    _claude(
        "claude-instant-1-2", "Claude Instant 1.2", "claude-instant-1.2", ModelTier.LITE,
        "Lite at release (August 2023): the Claude Instant line is Anthropic's lighter, less expensive and faster option next to Claude 2.",
        date(2023, 8, 9), None, TEXT_IN,
        not_reported_pricing(
            INSTANT_12_LAUNCH,
            note="The launch post links its prices to a pricing PDF whose text could not be extracted; "
            "web.archive.org pricing snapshots could not be fetched.",
        ),
        INSTANT_12_LAUNCH,
    ),
    _claude(
        "claude-2-0", "Claude 2", "claude-2.0", ModelTier.FRONTIER,
        "Flagship at release (July 2023), succeeding Claude 1.3.",
        date(2023, 7, 11), 100_000, TEXT_IN,
        not_reported_pricing(
            CLAUDE_2_LAUNCH,
            note="The launch post says the Claude 2 API is offered at the same price as Claude 1.3 but gives no amount; "
            "the linked pricing PDF could not be read and web.archive.org could not be fetched.",
        ),
        CLAUDE_2_LAUNCH,
    ),
    _claude(
        "claude-2-1", "Claude 2.1", "claude-2.1", ModelTier.FRONTIER,
        "Flagship at release (November 2023): update of Claude 2.0 with a 200K-token context window.",
        date(2023, 11, 21), 200_000, TEXT_IN,
        not_reported_pricing(
            CLAUDE_21_LAUNCH,
            note="The launch post announces a pricing update across models but gives no amounts; the linked pricing PDF "
            "could not be read and web.archive.org could not be fetched.",
        ),
        CLAUDE_21_LAUNCH,
    ),
    _claude(
        "claude-3-opus-20240229", "Claude 3 Opus", "claude-3-opus-20240229", ModelTier.FRONTIER,
        "Flagship at release (March 2024): the most capable and most expensive Claude 3 model.",
        date(2024, 3, 4), 200_000, TEXT_IMAGE_IN,
        reported_pricing(CLAUDE_3_FAMILY, 15.0, None, 75.0, condition="Launch API price per 1 million tokens stated in the Claude 3 announcement"),
        CLAUDE_3_FAMILY,
    ),
    _claude(
        "claude-3-sonnet-20240229", "Claude 3 Sonnet", "claude-3-sonnet-20240229", ModelTier.MID_RANGE,
        "Mid-range at release (March 2024): the middle Claude 3 model, priced between Opus and Haiku.",
        date(2024, 3, 4), 200_000, TEXT_IMAGE_IN,
        reported_pricing(CLAUDE_3_FAMILY, 3.0, None, 15.0, condition="Launch API price per 1 million tokens stated in the Claude 3 announcement"),
        CLAUDE_3_FAMILY,
    ),
    _claude(
        "claude-3-haiku-20240307", "Claude 3 Haiku", "claude-3-haiku-20240307", ModelTier.LITE,
        "Lite at release (March 2024): the fastest and cheapest Claude 3 model.",
        date(2024, 3, 13), 200_000, TEXT_IMAGE_IN,
        reported_pricing(CLAUDE_3_FAMILY, 0.25, None, 1.25, condition="Launch API price per 1 million tokens stated in the Claude 3 announcement"),
        CLAUDE_3_HAIKU_LAUNCH,
    ),
    _claude(
        "claude-3-5-sonnet-20240620", "Claude 3.5 Sonnet (June 2024)", "claude-3-5-sonnet-20240620", ModelTier.FRONTIER,
        "Frontier at release (June 2024): Anthropic called Claude 3.5 Sonnet its most intelligent model yet, "
        "outperforming Claude 3 Opus at Sonnet-class price.",
        date(2024, 6, 20), 200_000, TEXT_IMAGE_IN,
        reported_pricing(S_35_SONNET, 3.0, None, 15.0, condition="Launch API price per 1M tokens stated in the announcement"),
        S_35_SONNET,
    ),
    _claude(
        "claude-3-5-sonnet-20241022", "Claude 3.5 Sonnet (October 2024)", "claude-3-5-sonnet-20241022", ModelTier.FRONTIER,
        "Frontier at release (October 2024): the upgraded Claude 3.5 Sonnet, announced by Anthropic as its most "
        "intelligent model yet, with the computer use beta.",
        date(2024, 10, 22), None, TEXT_IMAGE_IN,
        reported_pricing(
            S_35_SONNET, 3.0, None, 15.0,
            condition="The October 22, 2024 announcement says the upgraded model keeps its predecessor's price; "
            "that price per 1M tokens is from the June 2024 Claude 3.5 Sonnet announcement",
        ),
        S_35_OCT,
    ),
    _claude(
        "claude-3-5-haiku-20241022", "Claude 3.5 Haiku", "claude-3-5-haiku-20241022", ModelTier.LITE,
        "Lite at release (November 2024): Anthropic's fastest, smallest Claude 3.5 model; launched on the API as "
        "text-only on November 4, 2024, with image input added on February 24, 2025.",
        date(2024, 11, 4), None, TEXT_IMAGE_IN,
        not_reported_pricing(
            S_35_OCT,
            note="Launch price not found on a fetched first-party page. The announcement's update of 12/03/2024 says "
            "the pricing was revised and the model is now priced at $0.80 MTok input / $4 MTok output.",
        ),
        S_RELEASE_NOTES,
    ),
    _claude(
        "claude-3-7-sonnet-20250219", "Claude 3.7 Sonnet", "claude-3-7-sonnet-20250219", ModelTier.FRONTIER,
        "Frontier at release (February 2025): Anthropic called Claude 3.7 Sonnet its most intelligent model yet "
        "and its first hybrid reasoning model with extended thinking.",
        date(2025, 2, 24), None, TEXT_IMAGE_IN,
        reported_pricing(
            S_37_SONNET, 3.0, None, 15.0,
            condition="Launch API price per 1M tokens stated in the announcement, thinking tokens included",
        ),
        S_37_SONNET,
    ),
    _claude(
        "claude-opus-4-20250514", "Claude Opus 4", "claude-opus-4-20250514", ModelTier.FRONTIER,
        "Flagship at release (May 2025): Anthropic's most capable model of the Claude 4 generation.",
        date(2025, 5, 22), 200_000, TEXT_IMAGE_IN,
        reported_pricing(S_CLAUDE_4, 15.0, None, 75.0, condition="Launch API price per 1M tokens stated in the announcement"),
        S_DOCS_OVERVIEW,
    ),
    _claude(
        "claude-sonnet-4-20250514", "Claude Sonnet 4", "claude-sonnet-4-20250514", ModelTier.MID_RANGE,
        "Mid-range at release (May 2025): the Sonnet model of the Claude 4 generation, below Claude Opus 4.",
        date(2025, 5, 22), 200_000, TEXT_IMAGE_IN,
        reported_pricing(S_CLAUDE_4, 3.0, None, 15.0, condition="Launch API price per 1M tokens stated in the announcement"),
        S_DOCS_OVERVIEW,
    ),
    _claude(
        "claude-opus-4-1-20250805", "Claude Opus 4.1", "claude-opus-4-1-20250805", ModelTier.FRONTIER,
        "Flagship at release (August 2025): an upgrade to Claude Opus 4, Anthropic's most capable model then.",
        date(2025, 8, 5), 200_000, TEXT_IMAGE_IN,
        reported_pricing(
            S_CLAUDE_4, 15.0, None, 75.0,
            condition="The Opus 4.1 announcement says pricing is the same as Opus 4; that launch price per 1M tokens "
            "is from the Claude 4 announcement",
        ),
        S_DOCS_OVERVIEW,
    ),
    _claude(
        "claude-sonnet-4-5-20250929", "Claude Sonnet 4.5", "claude-sonnet-4-5-20250929", ModelTier.FRONTIER,
        "Anthropic called Sonnet 4.5 its most powerful model to date at release (September 2025), "
        "ahead of Claude Opus 4.1; alias claude-sonnet-4-5 points at this snapshot.",
        date(2025, 9, 29), 200_000, TEXT_IMAGE_IN,
        reported_pricing(SONNET_45_LAUNCH, 3.0, None, 15.0,
                         condition="Launch API price per 1 million tokens, same as Claude Sonnet 4"),
        S_DOCS_OVERVIEW,
    ),
    _claude(
        "claude-opus-4-5-20251101", "Claude Opus 4.5", "claude-opus-4-5-20251101", ModelTier.FRONTIER,
        "Anthropic's top Opus model at release (November 2025), positioned as the best model in the world for coding, "
        "agents and computer use; alias claude-opus-4-5 points at this snapshot.",
        date(2025, 11, 24), 200_000, TEXT_IMAGE_IN,
        reported_pricing(OPUS_45_LAUNCH, 5.0, None, 25.0, condition="Launch API price per 1 million tokens"),
        DOCS_OPUS_45,
    ),
    _claude(
        "claude-opus-4-6", "Claude Opus 4.6", "claude-opus-4-6", ModelTier.FRONTIER,
        "Anthropic's smartest model at release (February 2026) and its first Opus-class model with a 1M-token context "
        "window (beta at launch); dateless id is its own pinned snapshot.",
        date(2026, 2, 5), 1_000_000, TEXT_IMAGE_IN,
        reported_pricing(OPUS_46_LAUNCH, 5.0, None, 25.0,
                         condition="Launch API price per 1 million tokens for prompts up to 200K tokens; "
                                   "premium $10/$37.50 for prompts over 200K tokens"),
        DOCS_OPUS_46,
    ),
    _claude(
        "claude-sonnet-4-6", "Claude Sonnet 4.6", "claude-sonnet-4-6", ModelTier.MID_RANGE,
        "Mid-range at release (February 2026): Anthropic's most capable Sonnet yet, with Claude Opus 4.6 remaining "
        "the strongest option for the deepest reasoning; dateless id is its own pinned snapshot.",
        date(2026, 2, 17), 1_000_000, TEXT_IMAGE_IN,
        reported_pricing(SONNET_46_LAUNCH, 3.0, None, 15.0,
                         condition="Launch API price per 1 million tokens, same as Claude Sonnet 4.5"),
        DOCS_SONNET_46,
    ),
    _claude(
        "claude-opus-4-7", "Claude Opus 4.7", "claude-opus-4-7", ModelTier.FRONTIER,
        "Anthropic's newest generally available Opus model at release (April 2026); the launch post says it is less "
        "broadly capable than the unreleased Claude Mythos Preview. Dateless id is its own pinned snapshot.",
        date(2026, 4, 16), 1_000_000, TEXT_IMAGE_IN,
        reported_pricing(OPUS_47_LAUNCH, 5.0, None, 25.0,
                         condition="Launch API price per 1 million tokens, same as Claude Opus 4.6"),
        DOCS_OPUS_47,
    ),
    _claude(
        "claude-fable-5", "Claude Fable 5", "claude-fable-5", ModelTier.FRONTIER,
        "Frontier at release (June 2026): Anthropic's first generally available Mythos-class model, a tier it places "
        "above the Opus class; the launch post says its capabilities exceed any model Anthropic had made generally available.",
        date(2026, 6, 9), 1_000_000, TEXT_IMAGE_IN,
        reported_pricing(
            FABLE_5_MYTHOS_5_LAUNCH, 10.0, None, 50.0,
            condition="Launch Claude API price per 1 million tokens stated in the announcement; cache price not stated there",
        ),
        FABLE_5_DOCS,
    ),
    _claude(
        "claude-mythos-5", "Claude Mythos 5", "claude-mythos-5", ModelTier.FRONTIER,
        "Frontier at release (June 2026): the same Mythos-class model as Claude Fable 5 with cyber safeguards lifted; "
        "limited availability at release (the launch post restricts it to Glasswing partners; the docs list it for "
        "organizations verified through Anthropic's verification programs).",
        date(2026, 6, 9), 1_000_000, TEXT_IMAGE_IN,
        reported_pricing(
            FABLE_5_MYTHOS_5_LAUNCH, 10.0, None, 50.0,
            condition="Launch Claude API price per 1 million tokens stated in the announcement (same as Fable 5); cache price not stated there",
        ),
        MYTHOS_5_DOCS,
    ),
    _claude(
        "claude-opus-5", "Claude Opus 5", "claude-opus-5", ModelTier.FRONTIER,
        "Frontier at release (July 2026): Anthropic's Opus-class flagship below the Mythos-class Fable 5, described as "
        "coming close to Fable 5's frontier intelligence at half the price.",
        date(2026, 7, 24), 1_000_000, TEXT_IMAGE_IN,
        reported_pricing(
            OPUS_5_LAUNCH, 5.0, None, 25.0,
            condition="Launch Claude API price per 1 million tokens stated in the announcement (same as Opus 4.8); cache price not stated there",
        ),
        OPUS_5_DOCS,
    ),
    _claude(
        "claude-fable-5-1", "Claude Fable 5.1", "claude-fable-5-1", ModelTier.FRONTIER,
        "Frontier at release (September 2026): Anthropic's generally available Mythos-class model, announced as one of "
        "\"the world's most advanced models for coding and knowledge work\".",
        date(2026, 9, 1), 1_000_000, TEXT_IMAGE_IN,
        reported_pricing(
            FABLE_51_MYTHOS_51_LAUNCH, 10.0, 0.25, 50.0,
            condition="Launch Claude API price per 1 million tokens stated in the announcement; cache read rate",
        ),
        FABLE_51_DOCS,
    ),
    _claude(
        "claude-mythos-5-1", "Claude Mythos 5.1", "claude-mythos-5-1", ModelTier.FRONTIER,
        "Frontier at release (September 2026): the same model as Claude Fable 5.1 with different safeguards; limited "
        "availability at release, only through the Cyber and Life Sciences Verification Programs.",
        date(2026, 9, 1), 1_000_000, TEXT_IMAGE_IN,
        reported_pricing(
            FABLE_51_MYTHOS_51_LAUNCH, 10.0, 0.25, 50.0,
            condition="Launch Claude API price per 1 million tokens stated in the announcement; cache read rate",
        ),
        MYTHOS_51_DOCS,
    ),
    _claude(
        "claude-mythos-5-2", "Claude Mythos 5.2", "claude-mythos-5-2", ModelTier.FRONTIER,
        "Frontier at release (November 2026): the same model as Claude Fable 5.2, Anthropic's top model; limited "
        "availability at release, only to organizations verified through the Cyber and Life Sciences Verification Programs.",
        date(2026, 11, 9), 1_000_000, TEXT_IMAGE_IN,
        reported_pricing(
            FABLE_52_MYTHOS_52_LAUNCH, 8.0, None, 40.0,
            condition="Launch Claude API price per 1 million tokens stated in the announcement; cache price not stated there",
        ),
        MYTHOS_52_DOCS,
    ),
)

SCORES: tuple[BenchmarkScore, ...] = (
    _score("claude-instant-1-2", "humaneval", 58.7, INSTANT_12_LAUNCH,
           ("Reported as", "Codex evaluation"), ("Setup", "Not stated in the launch post")),
    _score("claude-instant-1-2", "gsm8k", 86.7, INSTANT_12_LAUNCH, ("Setup", "Not stated in the launch post")),
    _score("claude-2-0", "humaneval", 71.2, CLAUDE_2_MODEL_CARD,
           ("Metric", "Codex HumanEval pass@1"), ("Shots", "0-shot"), ("Sampling", "Temperature 1")),
    _score("claude-2-0", "gsm8k", 88.0, CLAUDE_2_MODEL_CARD,
           ("Shots", "0-shot"), ("Chain of thought", "Yes"), ("Sampling", "Temperature 1")),
    _score("claude-2-0", "mmlu", 78.5, CLAUDE_2_MODEL_CARD,
           ("Shots", "5-shot"), ("Chain of thought", "Yes"), ("Sampling", "Temperature 1")),
    _score("claude-2-0", "triviaqa", 87.5, CLAUDE_2_MODEL_CARD, ("Shots", "5-shot"), ("Sampling", "Temperature 0")),
    _score("claude-2-0", "arc-challenge", 91.0, CLAUDE_2_MODEL_CARD, ("Shots", "5-shot")),
    # Claude 3 family announcement, text table image (Opus / Sonnet / Haiku columns) and vision table image
    _score("claude-3-opus-20240229", "mmlu", 86.8, CLAUDE_3_FAMILY, ("Shots", "5-shot")),
    _score("claude-3-opus-20240229", "gpqa-diamond", 50.4, CLAUDE_3_FAMILY, ("Shots", "0-shot"), ("Chain of thought", "Yes")),
    _score("claude-3-opus-20240229", "gsm8k", 95.0, CLAUDE_3_FAMILY, ("Shots", "0-shot"), ("Chain of thought", "Yes")),
    _score("claude-3-opus-20240229", "math", 60.1, CLAUDE_3_FAMILY, ("Shots", "0-shot"), ("Chain of thought", "Yes")),
    _score("claude-3-opus-20240229", "mgsm", 90.7, CLAUDE_3_FAMILY, ("Shots", "0-shot")),
    _score("claude-3-opus-20240229", "humaneval", 84.9, CLAUDE_3_FAMILY, ("Shots", "0-shot")),
    _score("claude-3-opus-20240229", "drop", 83.1, CLAUDE_3_FAMILY, ("Shots", "3-shot"), ("Metric", "F1 score")),
    _score("claude-3-opus-20240229", "bbh", 86.8, CLAUDE_3_FAMILY, ("Shots", "3-shot"), ("Chain of thought", "Yes")),
    _score("claude-3-opus-20240229", "arc-challenge", 96.4, CLAUDE_3_FAMILY, ("Shots", "25-shot")),
    _score("claude-3-opus-20240229", "hellaswag", 95.4, CLAUDE_3_FAMILY, ("Shots", "10-shot")),
    _score("claude-3-opus-20240229", "mmmu", 59.4, CLAUDE_3_FAMILY, ("Split", "val")),
    _score("claude-3-opus-20240229", "docvqa", 89.3, CLAUDE_3_FAMILY, ("Split", "test"), ("Metric", "ANLS score")),
    _score("claude-3-opus-20240229", "mathvista", 50.5, CLAUDE_3_FAMILY, ("Split", "testmini"), ("Chain of thought", "Yes")),
    _score("claude-3-opus-20240229", "ai2d", 88.1, CLAUDE_3_FAMILY, ("Split", "test")),
    _score("claude-3-opus-20240229", "chartqa", 80.8, CLAUDE_3_FAMILY,
           ("Split", "test"), ("Metric", "Relaxed accuracy"), ("Shots", "0-shot"), ("Chain of thought", "Yes")),
    _score("claude-3-sonnet-20240229", "mmlu", 79.0, CLAUDE_3_FAMILY, ("Shots", "5-shot")),
    _score("claude-3-sonnet-20240229", "gpqa-diamond", 40.4, CLAUDE_3_FAMILY, ("Shots", "0-shot"), ("Chain of thought", "Yes")),
    _score("claude-3-sonnet-20240229", "gsm8k", 92.3, CLAUDE_3_FAMILY, ("Shots", "0-shot"), ("Chain of thought", "Yes")),
    _score("claude-3-sonnet-20240229", "math", 43.1, CLAUDE_3_FAMILY, ("Shots", "0-shot"), ("Chain of thought", "Yes")),
    _score("claude-3-sonnet-20240229", "mgsm", 83.5, CLAUDE_3_FAMILY, ("Shots", "0-shot")),
    _score("claude-3-sonnet-20240229", "humaneval", 73.0, CLAUDE_3_FAMILY, ("Shots", "0-shot")),
    _score("claude-3-sonnet-20240229", "drop", 78.9, CLAUDE_3_FAMILY, ("Shots", "3-shot"), ("Metric", "F1 score")),
    _score("claude-3-sonnet-20240229", "bbh", 82.9, CLAUDE_3_FAMILY, ("Shots", "3-shot"), ("Chain of thought", "Yes")),
    _score("claude-3-sonnet-20240229", "arc-challenge", 93.2, CLAUDE_3_FAMILY, ("Shots", "25-shot")),
    _score("claude-3-sonnet-20240229", "hellaswag", 89.0, CLAUDE_3_FAMILY, ("Shots", "10-shot")),
    _score("claude-3-sonnet-20240229", "mmmu", 53.1, CLAUDE_3_FAMILY, ("Split", "val")),
    _score("claude-3-sonnet-20240229", "docvqa", 89.5, CLAUDE_3_FAMILY, ("Split", "test"), ("Metric", "ANLS score")),
    _score("claude-3-sonnet-20240229", "mathvista", 47.9, CLAUDE_3_FAMILY, ("Split", "testmini"), ("Chain of thought", "Yes")),
    _score("claude-3-sonnet-20240229", "ai2d", 88.7, CLAUDE_3_FAMILY, ("Split", "test")),
    _score("claude-3-sonnet-20240229", "chartqa", 81.1, CLAUDE_3_FAMILY,
           ("Split", "test"), ("Metric", "Relaxed accuracy"), ("Shots", "0-shot"), ("Chain of thought", "Yes")),
    # Claude 3 Haiku: its own launch post table (2024-03-13) is the headline; family-post values that differ -> Also reported
    _score("claude-3-haiku-20240307", "mmlu", 75.2, CLAUDE_3_HAIKU_LAUNCH, ("Shots", "5-shot")),
    _score("claude-3-haiku-20240307", "gpqa-diamond", 33.3, CLAUDE_3_HAIKU_LAUNCH, ("Shots", "0-shot"), ("Chain of thought", "Yes")),
    _score("claude-3-haiku-20240307", "gsm8k", 88.9, CLAUDE_3_HAIKU_LAUNCH, ("Shots", "0-shot"), ("Chain of thought", "Yes")),
    _score("claude-3-haiku-20240307", "math", 40.9, CLAUDE_3_HAIKU_LAUNCH,
           ("Shots", "4-shot"), ("Also reported", "38.9 (0-shot CoT, Claude 3 family announcement)")),
    _score("claude-3-haiku-20240307", "mgsm", 76.5, CLAUDE_3_HAIKU_LAUNCH,
           ("Shots", "8-shot"), ("Also reported", "75.1 (0-shot, Claude 3 family announcement)")),
    _score("claude-3-haiku-20240307", "humaneval", 75.9, CLAUDE_3_HAIKU_LAUNCH, ("Shots", "0-shot")),
    _score("claude-3-haiku-20240307", "drop", 78.4, CLAUDE_3_HAIKU_LAUNCH, ("Shots", "3-shot"), ("Metric", "F1 score")),
    _score("claude-3-haiku-20240307", "bbh", 73.7, CLAUDE_3_HAIKU_LAUNCH, ("Shots", "3-shot"), ("Chain of thought", "Yes")),
    _score("claude-3-haiku-20240307", "arc-challenge", 89.2, CLAUDE_3_HAIKU_LAUNCH, ("Shots", "25-shot")),
    _score("claude-3-haiku-20240307", "hellaswag", 85.9, CLAUDE_3_HAIKU_LAUNCH, ("Shots", "10-shot")),
    _score("claude-3-haiku-20240307", "mmmu", 50.2, CLAUDE_3_FAMILY, ("Split", "val")),
    _score("claude-3-haiku-20240307", "docvqa", 88.8, CLAUDE_3_FAMILY, ("Split", "test"), ("Metric", "ANLS score")),
    _score("claude-3-haiku-20240307", "mathvista", 46.4, CLAUDE_3_FAMILY, ("Split", "testmini"), ("Chain of thought", "Yes")),
    _score("claude-3-haiku-20240307", "ai2d", 86.7, CLAUDE_3_FAMILY, ("Split", "test")),
    _score("claude-3-haiku-20240307", "chartqa", 81.7, CLAUDE_3_FAMILY,
           ("Split", "test"), ("Metric", "Relaxed accuracy"), ("Shots", "0-shot"), ("Chain of thought", "Yes")),
    # Claude 3.5 Sonnet (June 2024): announcement tables
    _score("claude-3-5-sonnet-20240620", "gpqa-diamond", 59.4, S_35_SONNET, ("Prompting", "0-shot CoT"), ("Also reported", "67.2% (5-shot CoT, maj@32)")),
    _score("claude-3-5-sonnet-20240620", "mmlu", 88.7, S_35_SONNET, ("Shots", "5-shot"), ("Also reported", "88.3% (0-shot CoT); 90.4% (5-shot CoT)")),
    _score("claude-3-5-sonnet-20240620", "humaneval", 92.0, S_35_SONNET, ("Shots", "0-shot")),
    _score("claude-3-5-sonnet-20240620", "mgsm", 91.6, S_35_SONNET, ("Prompting", "0-shot CoT")),
    _score("claude-3-5-sonnet-20240620", "drop", 87.1, S_35_SONNET, ("Shots", "3-shot"), ("Metric", "F1 score")),
    _score("claude-3-5-sonnet-20240620", "bbh", 93.1, S_35_SONNET, ("Prompting", "3-shot CoT")),
    _score("claude-3-5-sonnet-20240620", "math", 71.1, S_35_SONNET, ("Prompting", "0-shot CoT")),
    _score("claude-3-5-sonnet-20240620", "gsm8k", 96.4, S_35_SONNET, ("Prompting", "0-shot CoT")),
    _score("claude-3-5-sonnet-20240620", "mathvista", 67.7, S_35_SONNET, ("Split", "testmini"), ("Prompting", "0-shot CoT")),
    _score("claude-3-5-sonnet-20240620", "ai2d", 94.7, S_35_SONNET, ("Split", "test"), ("Shots", "0-shot")),
    _score("claude-3-5-sonnet-20240620", "mmmu", 68.3, S_35_SONNET, ("Split", "validation"), ("Prompting", "0-shot CoT")),
    _score("claude-3-5-sonnet-20240620", "chartqa", 90.8, S_35_SONNET, ("Metric", "Relaxed accuracy, test"), ("Prompting", "0-shot CoT")),
    _score("claude-3-5-sonnet-20240620", "docvqa", 95.2, S_35_SONNET, ("Metric", "ANLS, test"), ("Shots", "0-shot")),
    # Claude 3.5 Sonnet (October 2024): announcement table, then model card addendum main tables
    _score("claude-3-5-sonnet-20241022", "gpqa-diamond", 65.0, S_35_OCT, ("Prompting", "0-shot CoT")),
    _score("claude-3-5-sonnet-20241022", "mmlu-pro", 78.0, S_35_OCT, ("Prompting", "0-shot CoT")),
    _score("claude-3-5-sonnet-20241022", "humaneval", 93.7, S_35_OCT, ("Shots", "0-shot")),
    _score("claude-3-5-sonnet-20241022", "math", 78.3, S_35_OCT, ("Prompting", "0-shot CoT")),
    _score("claude-3-5-sonnet-20241022", "aime-2024", 16.0, S_35_OCT, ("Prompting", "0-shot CoT"), ("Also reported", "27.6% (maj@64, 0-shot CoT; model card addendum)")),
    _score("claude-3-5-sonnet-20241022", "mmmu", 70.4, S_35_OCT, ("Prompting", "0-shot CoT")),
    _score("claude-3-5-sonnet-20241022", "swe-bench-verified", 49.0, S_35_OCT_CARD, ("Metric", "pass@1")),
    _score("claude-3-5-sonnet-20241022", "tau-bench-retail", 69.2, S_35_OCT_CARD, ("Metric", "pass^1"), ("Domain", "Retail")),
    _score("claude-3-5-sonnet-20241022", "osworld", 14.9, S_35_OCT_CARD, ("Input", "Screenshots only"), ("Steps", "15"), ("Also reported", "22% (50 steps, optimized prompt)")),
    _score("claude-3-5-sonnet-20241022", "mmlu", 90.5, S_35_OCT_CARD, ("Prompting", "5-shot CoT"), ("Also reported", "88.7% (5-shot); 89.3% (0-shot CoT)")),
    _score("claude-3-5-sonnet-20241022", "mgsm", 92.5, S_35_OCT_CARD, ("Prompting", "0-shot CoT")),
    _score("claude-3-5-sonnet-20241022", "drop", 88.3, S_35_OCT_CARD, ("Shots", "3-shot"), ("Metric", "F1 score")),
    _score("claude-3-5-sonnet-20241022", "bbh", 93.2, S_35_OCT_CARD, ("Prompting", "3-shot CoT")),
    _score("claude-3-5-sonnet-20241022", "ifeval", 90.2, S_35_OCT_CARD, ("Table", "Model card addendum Table 7 (instruction following)")),
    _score("claude-3-5-sonnet-20241022", "mathvista", 70.7, S_35_OCT_CARD, ("Split", "testmini"), ("Prompting", "0-shot CoT")),
    _score("claude-3-5-sonnet-20241022", "ai2d", 95.3, S_35_OCT_CARD, ("Split", "test"), ("Shots", "0-shot")),
    _score("claude-3-5-sonnet-20241022", "chartqa", 90.8, S_35_OCT_CARD, ("Metric", "Relaxed accuracy, test"), ("Prompting", "0-shot CoT")),
    _score("claude-3-5-sonnet-20241022", "docvqa", 94.2, S_35_OCT_CARD, ("Metric", "ANLS, test"), ("Shots", "0-shot")),
    # Claude 3.5 Haiku: announcement table, then model card addendum Table 8
    _score("claude-3-5-haiku-20241022", "gpqa-diamond", 41.6, S_35_OCT, ("Prompting", "0-shot CoT")),
    _score("claude-3-5-haiku-20241022", "mmlu-pro", 65.0, S_35_OCT, ("Prompting", "0-shot CoT")),
    _score("claude-3-5-haiku-20241022", "humaneval", 88.1, S_35_OCT, ("Shots", "0-shot")),
    _score("claude-3-5-haiku-20241022", "math", 69.2, S_35_OCT, ("Prompting", "0-shot CoT")),
    _score("claude-3-5-haiku-20241022", "aime-2024", 5.3, S_35_OCT, ("Prompting", "0-shot CoT"), ("Also reported", "10.1% (maj@64, 0-shot CoT; model card addendum)")),
    _score("claude-3-5-haiku-20241022", "swe-bench-verified", 40.6, S_35_OCT_CARD, ("Metric", "pass@1")),
    _score("claude-3-5-haiku-20241022", "tau-bench-retail", 51.0, S_35_OCT_CARD, ("Metric", "pass^1"), ("Domain", "Retail")),
    _score("claude-3-5-haiku-20241022", "mmlu", 80.9, S_35_OCT_CARD, ("Prompting", "5-shot CoT"), ("Also reported", "77.6% (5-shot); 80.3% (0-shot CoT)")),
    _score("claude-3-5-haiku-20241022", "mgsm", 85.6, S_35_OCT_CARD, ("Prompting", "0-shot CoT")),
    _score("claude-3-5-haiku-20241022", "drop", 83.1, S_35_OCT_CARD, ("Shots", "3-shot"), ("Metric", "F1 score")),
    _score("claude-3-5-haiku-20241022", "bbh", 86.6, S_35_OCT_CARD, ("Prompting", "3-shot CoT")),
    _score("claude-3-5-haiku-20241022", "ifeval", 85.9, S_35_OCT_CARD, ("Table", "Model card addendum Table 8 (instruction following)")),
    # Claude 3.7 Sonnet: announcement table (first column = 64K extended thinking)
    _score("claude-3-7-sonnet-20250219", "gpqa-diamond", 78.2, S_37_SONNET, ("Thinking", "64K extended thinking"), ("Also reported", "84.8% (parallel test-time compute, internal scoring); 68.0% (no extended thinking)")),
    _score("claude-3-7-sonnet-20250219", "swe-bench-verified", 62.3, S_37_SONNET, ("Thinking", "No extended thinking"), ("Harness", "pass@1, bash/editor tools plus a thinking tool, 500 problems"), ("Also reported", "70.3% (internal scoring, custom scaffold, reduced subset)")),
    _score("claude-3-7-sonnet-20250219", "tau-bench-retail", 81.2, S_37_SONNET, ("Thinking", "No extended thinking"), ("Steps", "Maximum steps raised from 30 to 100")),
    _score("claude-3-7-sonnet-20250219", "mmmlu", 86.1, S_37_SONNET, ("Thinking", "64K extended thinking"), ("Also reported", "83.2% (no extended thinking)")),
    _score("claude-3-7-sonnet-20250219", "mmmu", 75.0, S_37_SONNET, ("Split", "validation"), ("Thinking", "64K extended thinking"), ("Also reported", "71.8% (no extended thinking)")),
    _score("claude-3-7-sonnet-20250219", "ifeval", 93.2, S_37_SONNET, ("Thinking", "64K extended thinking"), ("Also reported", "90.8% (no extended thinking)")),
    _score("claude-3-7-sonnet-20250219", "math-500", 96.2, S_37_SONNET, ("Thinking", "64K extended thinking"), ("Also reported", "82.2% (no extended thinking)")),
    _score("claude-3-7-sonnet-20250219", "aime-2024", 61.3, S_37_SONNET, ("Thinking", "64K extended thinking"), ("Trials", "pass@1 averaged over up to 16 trials"), ("Also reported", "80.0% (parallel test-time compute, internal scoring); 23.3% (no extended thinking)")),
    # Claude Opus 4 / Sonnet 4: SWE-bench from the Claude 4 announcement; other rows from the Opus 4.1 announcement table
    # (the Claude 4 announcement's comparison table is not in its fetched text), which names Claude Opus 4 and Claude Sonnet 4.
    _score("claude-opus-4-20250514", "swe-bench-verified", 72.5, S_CLAUDE_4, ("Thinking", "No extended thinking"), ("Harness", "Bash tool and string-replacement file editing tool, full 500 problems"), ("Also reported", "79.4% (high compute: parallel attempts, internal scoring model)")),
    _score("claude-sonnet-4-20250514", "swe-bench-verified", 72.7, S_CLAUDE_4, ("Thinking", "No extended thinking"), ("Harness", "Bash tool and string-replacement file editing tool, full 500 problems"), ("Also reported", "80.2% (high compute: parallel attempts, internal scoring model)")),
    _score("claude-opus-4-20250514", "gpqa-diamond", 79.6, S_OPUS_41, ("Thinking", "Extended thinking up to 64K tokens"), ("Also reported", "74.9% without extended thinking (Claude 4 announcement)")),
    _score("claude-sonnet-4-20250514", "gpqa-diamond", 75.4, S_OPUS_41, ("Thinking", "Extended thinking up to 64K tokens"), ("Also reported", "70.0% without extended thinking (Claude 4 announcement)")),
    _score("claude-opus-4-20250514", "tau-bench-retail", 81.4, S_OPUS_41, ("Thinking", "Extended thinking up to 64K tokens"), ("Steps", "Prompt addendum; maximum steps raised from 30 to 100")),
    _score("claude-sonnet-4-20250514", "tau-bench-retail", 80.5, S_OPUS_41, ("Thinking", "Extended thinking up to 64K tokens"), ("Steps", "Prompt addendum; maximum steps raised from 30 to 100")),
    _score("claude-opus-4-20250514", "mmmlu", 88.8, S_OPUS_41, ("Languages", "Average over 14 non-English languages"), ("Thinking", "Extended thinking up to 64K tokens"), ("Also reported", "87.4% without extended thinking (Claude 4 announcement)")),
    _score("claude-sonnet-4-20250514", "mmmlu", 86.5, S_OPUS_41, ("Languages", "Average over 14 non-English languages"), ("Thinking", "Extended thinking up to 64K tokens"), ("Also reported", "85.4% without extended thinking (Claude 4 announcement)")),
    _score("claude-opus-4-20250514", "mmmu", 76.5, S_OPUS_41, ("Split", "validation"), ("Thinking", "Extended thinking up to 64K tokens"), ("Also reported", "73.7% without extended thinking (Claude 4 announcement)")),
    _score("claude-sonnet-4-20250514", "mmmu", 74.4, S_OPUS_41, ("Split", "validation"), ("Thinking", "Extended thinking up to 64K tokens"), ("Also reported", "72.6% without extended thinking (Claude 4 announcement)")),
    _score("claude-opus-4-20250514", "aime-2025", 75.5, S_OPUS_41, ("Sampling", "Nucleus sampling, top_p 0.95"), ("Thinking", "Extended thinking up to 64K tokens"), ("Also reported", "AIME 33.9% without extended thinking (Claude 4 announcement)")),
    _score("claude-sonnet-4-20250514", "aime-2025", 70.5, S_OPUS_41, ("Sampling", "Nucleus sampling, top_p 0.95"), ("Thinking", "Extended thinking up to 64K tokens"), ("Also reported", "AIME 33.1% without extended thinking (Claude 4 announcement)")),
    # Claude Opus 4.1: announcement table
    _score("claude-opus-4-1-20250805", "swe-bench-verified", 74.5, S_OPUS_41, ("Thinking", "No extended thinking"), ("Harness", "pass@1 with bash/editor tools, averaged over 10 trials, top_p 0.95")),
    _score("claude-opus-4-1-20250805", "gpqa-diamond", 80.9, S_OPUS_41, ("Thinking", "Extended thinking up to 64K tokens")),
    _score("claude-opus-4-1-20250805", "tau-bench-retail", 82.4, S_OPUS_41, ("Thinking", "Extended thinking up to 64K tokens"), ("Steps", "Prompt addendum; maximum steps raised from 30 to 100")),
    _score("claude-opus-4-1-20250805", "mmmlu", 89.5, S_OPUS_41, ("Languages", "Average over 14 non-English languages"), ("Thinking", "Extended thinking up to 64K tokens")),
    _score("claude-opus-4-1-20250805", "mmmu", 77.1, S_OPUS_41, ("Split", "validation"), ("Thinking", "Extended thinking up to 64K tokens")),
    _score("claude-opus-4-1-20250805", "aime-2025", 78.0, S_OPUS_41, ("Sampling", "Nucleus sampling, top_p 0.95"), ("Thinking", "Extended thinking up to 64K tokens")),
    # Claude Sonnet 4.5 (launch table image + methodology notes)
    _score("claude-sonnet-4-5-20250929", "swe-bench-verified", 77.2, SONNET_45_LAUNCH,
           ("Harness", "Simple scaffold with bash and string-replacement file editing tools"),
           ("Trials", "Averaged over 10 trials, no test-time compute"), ("Thinking budget", "200K"),
           ("Also reported", "82.0 (parallel test-time compute); 78.2 (1M context configuration)")),
    _score("claude-sonnet-4-5-20250929", "tau2-bench-retail", 86.2, SONNET_45_LAUNCH,
           ("Domain", "Retail"), ("Thinking", "Extended thinking with tool use"),
           ("Prompt", "Prompt addendum to the Airline and Telecom agent policy")),
    _score("claude-sonnet-4-5-20250929", "osworld-verified", 61.4, SONNET_45_LAUNCH,
           ("Harness", "Official OSWorld-Verified framework, 100 max steps"), ("Trials", "Averaged across 4 runs")),
    _score("claude-sonnet-4-5-20250929", "aime-2025-tools", 100.0, SONNET_45_LAUNCH,
           ("Tools", "Python"), ("Sampling", "Temperature 1.0; 64K reasoning tokens for the Python configuration")),
    _score("claude-sonnet-4-5-20250929", "aime-2025", 87.0, SONNET_45_LAUNCH,
           ("Tools", "No tools"), ("Also reported", "100.0 (with Python)")),
    _score("claude-sonnet-4-5-20250929", "gpqa-diamond", 83.4, SONNET_45_LAUNCH,
           ("Table row", "Graduate-level reasoning, GPQA Diamond")),
    _score("claude-sonnet-4-5-20250929", "mmmlu", 89.1, SONNET_45_LAUNCH,
           ("Runs", "Average of 5 runs over 14 non-English languages"), ("Thinking", "Extended thinking up to 128K")),
    _score("claude-sonnet-4-5-20250929", "mmmu", 77.8, SONNET_45_LAUNCH, ("Split", "Validation")),
    # Claude Opus 4.5 (general setup: 64K thinking budget, interleaved scratchpads, 200K context, default effort high,
    # averaged over 5 trials; exceptions SWE-bench Verified no thinking budget, Terminal Bench 128K thinking budget)
    _score("claude-opus-4-5-20251101", "swe-bench-verified", 80.9, OPUS_45_LAUNCH,
           ("Thinking", "No thinking budget"), ("Effort", "Default (high)"), ("Trials", "Averaged over 5 trials")),
    _score("claude-opus-4-5-20251101", "terminal-bench-2-0", 59.3, OPUS_45_LAUNCH,
           ("Thinking budget", "128K"), ("Effort", "Default (high)"), ("Trials", "Averaged over 5 trials")),
    _score("claude-opus-4-5-20251101", "tau2-bench-retail", 88.9, OPUS_45_LAUNCH,
           ("Domain", "Retail"), ("Thinking budget", "64K"), ("Trials", "Averaged over 5 trials")),
    _score("claude-opus-4-5-20251101", "osworld-verified", 66.3, OPUS_45_LAUNCH,
           ("Table label", "OSWorld; Anthropic's Sonnet 4.6 table lists this score as OSWorld-Verified"),
           ("Thinking budget", "64K"), ("Trials", "Averaged over 5 trials")),
    _score("claude-opus-4-5-20251101", "arc-agi-2", 37.6, OPUS_45_LAUNCH,
           ("Split", "ARC-AGI-2 (Verified)"), ("Thinking budget", "64K")),
    _score("claude-opus-4-5-20251101", "gpqa-diamond", 87.0, OPUS_45_LAUNCH,
           ("Thinking budget", "64K"), ("Trials", "Averaged over 5 trials")),
    _score("claude-opus-4-5-20251101", "mmmu", 80.7, OPUS_45_LAUNCH,
           ("Split", "Validation"), ("Thinking budget", "64K")),
    _score("claude-opus-4-5-20251101", "mmmlu", 90.8, OPUS_45_LAUNCH,
           ("Thinking budget", "64K"), ("Trials", "Averaged over 5 trials")),
    # Claude Opus 4.6
    _score("claude-opus-4-6", "terminal-bench-2-0", 65.4, OPUS_46_LAUNCH,
           ("Harness", "Terminus-2"), ("Resources", "1x guaranteed / 3x ceiling; 5-15 samples per task")),
    _score("claude-opus-4-6", "swe-bench-verified", 80.8, OPUS_46_LAUNCH,
           ("Trials", "Averaged over 25 trials"), ("Also reported", "81.42 (prompt modification)")),
    _score("claude-opus-4-6", "osworld-verified", 72.7, OPUS_46_LAUNCH,
           ("Table label", "OSWorld; Anthropic's Sonnet 4.6 table lists this score as OSWorld-Verified")),
    _score("claude-opus-4-6", "tau2-bench-retail", 91.9, OPUS_46_LAUNCH, ("Domain", "Retail")),
    _score("claude-opus-4-6", "browsecomp", 84.0, OPUS_46_LAUNCH,
           ("Tools", "Web search, web fetch, programmatic tool calling, compaction at 50K tokens (up to 10M total)"),
           ("Effort", "Max effort, no thinking"), ("Also reported", "86.8 (multi-agent harness)")),
    _score("claude-opus-4-6", "hle", 40.0, OPUS_46_LAUNCH, ("Tools", "Without tools")),
    _score("claude-opus-4-6", "hle-tools", 53.0, OPUS_46_LAUNCH,
           ("Tools", "Web search, web fetch, code execution, programmatic tool calling, compaction at 50K tokens (up to 3M)"),
           ("Effort", "Max effort, adaptive thinking"), ("Note", "Corrected from 53.1 on Feb 23, 2026")),
    _score("claude-opus-4-6", "arc-agi-2", 68.8, OPUS_46_LAUNCH,
           ("Effort", "Max effort"), ("Thinking budget", "120K")),
    _score("claude-opus-4-6", "gpqa-diamond", 91.3, OPUS_46_LAUNCH,
           ("Table row", "Graduate-level reasoning, GPQA Diamond")),
    _score("claude-opus-4-6", "mmmu-pro", 73.9, OPUS_46_LAUNCH, ("Tools", "Without tools")),
    _score("claude-opus-4-6", "mmmu-pro-tools", 77.3, OPUS_46_LAUNCH, ("Tools", "With tools")),
    _score("claude-opus-4-6", "mmmlu", 91.1, OPUS_46_LAUNCH, ("Table row", "Multilingual Q&A, MMMLU")),
    # Claude Sonnet 4.6
    _score("claude-sonnet-4-6", "terminal-bench-2-0", 59.1, SONNET_46_LAUNCH,
           ("Harness", "Terminus-2"), ("Thinking", "Off"),
           ("Resources", "1x guaranteed / 3x ceiling; 5-15 samples per task")),
    _score("claude-sonnet-4-6", "swe-bench-verified", 79.6, SONNET_46_LAUNCH,
           ("Trials", "Averaged over 10 trials"), ("Also reported", "80.2 (prompt modification)")),
    _score("claude-sonnet-4-6", "osworld-verified", 72.5, SONNET_46_LAUNCH, ("Benchmark version", "OSWorld-Verified")),
    _score("claude-sonnet-4-6", "tau2-bench-retail", 91.7, SONNET_46_LAUNCH, ("Domain", "Retail")),
    _score("claude-sonnet-4-6", "browsecomp", 74.7, SONNET_46_LAUNCH,
           ("Tools", "Web search, web fetch, programmatic tool calling, compaction at 50K tokens (up to 10M total)"),
           ("Effort", "Max effort, no thinking")),
    _score("claude-sonnet-4-6", "hle", 33.2, SONNET_46_LAUNCH, ("Tools", "Without tools")),
    _score("claude-sonnet-4-6", "hle-tools", 49.0, SONNET_46_LAUNCH,
           ("Tools", "Web search, web fetch, code execution, programmatic tool calling, compaction at 50K tokens (up to 3M)"),
           ("Effort", "Max effort, adaptive thinking")),
    _score("claude-sonnet-4-6", "arc-agi-2", 58.3, SONNET_46_LAUNCH,
           ("Effort", "Max effort"), ("Thinking budget", "120K"), ("Also reported", "60.4 (high effort)")),
    _score("claude-sonnet-4-6", "gpqa-diamond", 89.9, SONNET_46_LAUNCH,
           ("Table row", "Graduate-level reasoning, GPQA Diamond")),
    _score("claude-sonnet-4-6", "mmmu-pro", 74.5, SONNET_46_LAUNCH,
           ("Tools", "Without tools"), ("Grading", "Separate grader model; step-by-step prefix removed")),
    _score("claude-sonnet-4-6", "mmmu-pro-tools", 75.6, SONNET_46_LAUNCH,
           ("Tools", "With tools"), ("Grading", "Separate grader model; step-by-step prefix removed")),
    _score("claude-sonnet-4-6", "mmmlu", 89.3, SONNET_46_LAUNCH, ("Table row", "Multilingual Q&A, MMMLU")),
    # Claude Opus 4.7
    _score("claude-opus-4-7", "swe-bench-pro", 64.3, OPUS_47_LAUNCH,
           ("Table row", "Agentic coding, SWE-bench Pro"), ("Note", "Memorization screens flag a subset of problems")),
    _score("claude-opus-4-7", "swe-bench-verified", 87.6, OPUS_47_LAUNCH,
           ("Table row", "Agentic coding, SWE-bench Verified"), ("Note", "Memorization screens flag a subset of problems")),
    _score("claude-opus-4-7", "terminal-bench-2-0", 69.4, OPUS_47_LAUNCH,
           ("Harness", "Terminus-2, thinking disabled"),
           ("Resources", "1x guaranteed / 3x ceiling; averaged over five attempts per task")),
    _score("claude-opus-4-7", "hle", 46.9, OPUS_47_LAUNCH, ("Tools", "No tools")),
    _score("claude-opus-4-7", "hle-tools", 54.7, OPUS_47_LAUNCH, ("Tools", "With tools")),
    _score("claude-opus-4-7", "browsecomp", 79.3, OPUS_47_LAUNCH, ("Table row", "Agentic search, BrowseComp")),
    _score("claude-opus-4-7", "osworld-verified", 78.0, OPUS_47_LAUNCH, ("Benchmark version", "OSWorld-Verified")),
    _score("claude-opus-4-7", "cybergym", 73.1, OPUS_47_LAUNCH,
           ("Table row", "Cybersecurity vulnerability reproduction, CyberGym")),
    _score("claude-opus-4-7", "gpqa-diamond", 94.2, OPUS_47_LAUNCH,
           ("Table row", "Graduate-level reasoning, GPQA Diamond")),
    _score("claude-opus-4-7", "charxiv", 82.1, OPUS_47_LAUNCH,
           ("Variant", "CharXiv Reasoning, no tools"), ("Also reported", "91.0 (with tools)")),
    _score("claude-opus-4-7", "mmmlu", 91.5, OPUS_47_LAUNCH, ("Table row", "Multilingual Q&A, MMMLU")),
    # Fable 5 / Mythos 5 launch table (image, read from the WebFetch-saved PNG): one column "Claude Mythos 5 / Fable 5"
    # showing the higher of the two. Starred rows = Fable 5 lower due to blocking safeguards, so the value is Mythos 5's.
    _score("claude-mythos-5", "hle", 59.0, FABLE_5_MYTHOS_5_LAUNCH,
           ("Tools", "No tools"),
           ("Table note", "Starred row: column 'Claude Mythos 5 / Fable 5' shows the higher score; Fable 5 scores lower due to blocking safeguards")),
    _score("claude-mythos-5", "hle-tools", 64.5, FABLE_5_MYTHOS_5_LAUNCH,
           ("Tools", "With tools"),
           ("Table note", "Starred row: column 'Claude Mythos 5 / Fable 5' shows the higher score; Fable 5 scores lower due to blocking safeguards")),
    _score("claude-mythos-5", "terminal-bench-2-1", 88.0, FABLE_5_MYTHOS_5_LAUNCH,
           ("Table note", "Starred row: column 'Claude Mythos 5 / Fable 5' shows the higher score; Fable 5 scores lower due to blocking safeguards")),
    # Opus 5 launch table (image, read from the WebFetch-saved PNG). Page states no effort level for the table.
    _score("claude-opus-5", "browsecomp", 90.8, OPUS_5_LAUNCH,
           ("Table row", "Agentic search, BrowseComp"),
           ("Fallback", "Opus 4.8 served as fallback on safety-classifier refusals (launch-post footnote)")),
    _score("claude-opus-5", "hle", 56.3, OPUS_5_LAUNCH, ("Tools", "No tools")),
    _score("claude-opus-5", "hle-tools", 64.7, OPUS_5_LAUNCH, ("Tools", "With tools")),
    _score("claude-opus-5", "deep-swe-1-1", 68.8, OPUS_5_LAUNCH, ("Table row", "Agentic coding, DeepSWE v1.1")),
    # claude-fable-5: no Fable-5-only column in its own launch table; earliest later first-party post naming Fable 5 in its
    # own column is the Opus 5 announcement (table image, re-read from the WebFetch-saved PNG).
    _score("claude-fable-5", "hle", 56.5, OPUS_5_LAUNCH,
           ("Tools", "No tools"), ("Table", "Claude Opus 5 announcement comparison column")),
    _score("claude-fable-5", "hle-tools", 63.9, OPUS_5_LAUNCH,
           ("Tools", "With tools"), ("Table", "Claude Opus 5 announcement comparison column")),
    _score("claude-fable-5", "browsecomp", 87.4, OPUS_5_LAUNCH,
           ("Table", "Claude Opus 5 announcement comparison column"),
           ("Fallback", "Opus 4.8 served as fallback on safety-classifier refusals for Opus 5 and Fable 5 (launch-post footnote)")),
    _score("claude-fable-5", "deep-swe-1-1", 69.7, OPUS_5_LAUNCH,
           ("Table", "Claude Opus 5 announcement comparison column"),
           ("Table row", "Agentic coding, DeepSWE v1.1")),
    # Fable 5.1 / Mythos 5.1 launch table (text).
    _score("claude-fable-5-1", "terminal-bench-science-0-1", 52.6, FABLE_51_MYTHOS_51_LAUNCH,
           ("Safeguards", "Production safeguards enabled"),
           ("Standard error", "±3.5–4.5 pts per model")),
    _score("claude-fable-5-1", "terminal-bench-4-0", 55.8, FABLE_51_MYTHOS_51_LAUNCH,
           ("Safeguards", "Production safeguards enabled"),
           ("Also reported", "Mythos 5.1: 60.9%")),
    _score("claude-fable-5-1", "hle", 60.9, FABLE_51_MYTHOS_51_LAUNCH,
           ("Tools", "No tools"), ("Safeguards", "Production safeguards enabled")),
    _score("claude-fable-5-1", "hle-tools", 65.0, FABLE_51_MYTHOS_51_LAUNCH,
           ("Tools", "With tools"), ("Safeguards", "Production safeguards enabled")),
    _score("claude-mythos-5-1", "terminal-bench-4-0", 60.9, FABLE_51_MYTHOS_51_LAUNCH,
           ("Table note", "Mythos 5.1 value given in the Fable 5.1 Terminal-Bench 4.0 row")),
    # Fable 5.2 / Mythos 5.2 launch table (text).
    _score("claude-mythos-5-2", "terminal-bench-science-0-1", 75.3, FABLE_52_MYTHOS_52_LAUNCH,
           ("Effort", "Highest available effort"),
           ("Also reported", "Fable 5.2: 74.6%")),
    # Legacy scores for archived catalog model claude-haiku-4-5 (launch table image, read from the WebFetch-saved PNG).
    _score("claude-haiku-4-5", "aime-2025-tools", 96.3, HAIKU_45_LAUNCH,
           ("Tools", "Python"),
           ("Runs", "Average of 10 independent runs, each pass@1 over 16 trials; 128K thinking budget; default sampling")),
    _score("claude-haiku-4-5", "aime-2025", 80.7, HAIKU_45_LAUNCH,
           ("Tools", "No tools"), ("Also reported", "96.3 (with Python)")),
    _score("claude-haiku-4-5", "mmmu", 73.2, HAIKU_45_LAUNCH,
           ("Split", "Validation"),
           ("Runs", "Averaged over 10 runs; default sampling; 128K thinking budget")),
    _score("claude-haiku-4-5", "mmmlu", 83.0, HAIKU_45_LAUNCH,
           ("Languages", "14 non-English languages"),
           ("Runs", "Average of 10 runs; 128K thinking budget")),
)
