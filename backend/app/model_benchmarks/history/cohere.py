"""Cohere model history since 2022-11-30 (stage module; see history/__init__.py).

Cohere is a history-only provider: every record here is archived. Cohere For AI / Cohere Labs
(Aya, open-weights research releases) count as Cohere.
"""

from datetime import date

from app.model_benchmarks.builders import (
    not_applicable_pricing,
    not_reported_pricing,
    reported_pricing,
    source,
)
from app.model_benchmarks.history.benchmarks import GK, PROVIDER_SETUP, _benchmark, _info, _paper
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

FRONTIER = ModelTier.FRONTIER
MID = ModelTier.MID_RANGE
LITE = ModelTier.LITE
TEXT = (Modality.TEXT,)
TEXT_IMAGE = (Modality.TEXT, Modality.IMAGE)
API = Availability.OFFICIAL_API
WEIGHTS = Availability.OFFICIAL_WEIGHTS
API_WEIGHTS = Availability.OFFICIAL_API_AND_WEIGHTS
OPEN = WeightsStatus.OPEN_WEIGHT
CLOSED = WeightsStatus.CLOSED


def _src(title: str, url: str, published_at: date | None) -> SourceReference:
    return source(title, "Cohere", "cohere", url, published_at, verified_at=STAGE_DATE)


def _hf(repo: str, title: str) -> SourceReference:
    return _src(f"{title} model card", f"https://huggingface.co/CohereLabs/{repo}", None)


def _wb(timestamp: str, url: str, title: str, published_at: date) -> SourceReference:
    return _src(title, f"https://web.archive.org/web/{timestamp}/{url}", published_at)


# --- Sources -----------------------------------------------------------------------------------
CL = "https://docs.cohere.com/v2/changelog/"
CL_NIGHTLY = _src("Command Model Nightly Available!", CL + "command-model-nightly-available", date(2023, 1, 17))
CL_VISION = _src("Announcing Cohere's Command A Vision Model", CL + "2025-07-31-command-a-vision", date(2025, 7, 31))
CL_REASONING = _src(
    "Announcing Cohere's Command A Reasoning Model", CL + "2025-08-21-command-a-reasoning", date(2025, 8, 21)
)
CL_TRANSLATE = _src(
    "Announcing Cohere's Command A Translate Model", CL + "2025-08-28-command-a-translate", date(2025, 8, 28)
)
CL_A_PLUS = _src("Announcing Cohere's Command A+", CL + "command-a-plus-05-2026", date(2026, 5, 20))
CL_NORTH_CODE = _src("Announcing Cohere's North Mini Code", CL + "north-mini-code-1-0", date(2026, 6, 9))
CL_NORTH_TRANSLATE = _src(
    "Announcing Cohere's North Small Translate", CL + "north-small-translate-1-0", date(2026, 9, 9)
)
CL_NAMES = _src("Cohere Model Names Are Changing!", CL + "model-names-are-changing", date(2023, 4, 26))
CL_REFRESH = _src("Command models get an August refresh", CL + "command-gets-refreshed", date(2024, 8, 30))
CL_R7B = _src("Announcing Command R7b", CL + "command-r-7b", date(2024, 12, 13))

TINY_AYA_DOCS = _src("Tiny Aya (Cohere docs)", "https://docs.cohere.com/v2/docs/tiny-aya.md", None)

PRICING = "https://cohere.com/pricing"
PRICING_2023_06 = _wb("20230609012848", PRICING, "Cohere pricing", date(2023, 6, 9))
PRICING_2024_03 = _wb("20240324053320", PRICING, "Cohere pricing", date(2024, 3, 24))
PRICING_2024_04 = _wb("20240409111749", PRICING, "Cohere pricing", date(2024, 4, 9))
PRICING_2024_09 = _wb("20240913064105", PRICING, "Cohere pricing", date(2024, 9, 13))
PRICING_2024_11 = _wb("20241101230438", PRICING, "Cohere pricing", date(2024, 11, 1))
PRICING_2024_12 = _wb("20241227203103", PRICING, "Cohere pricing", date(2024, 12, 27))
PRICING_2025_03 = _wb("20250315140740", PRICING, "Cohere pricing", date(2025, 3, 15))

COMMAND_R_LAUNCH = _wb(
    "20240311205545",
    "https://txt.cohere.com/command-r/",
    "Command-R: Retrieval Augmented Generation at Production Scale",
    date(2024, 3, 11),
)
COMMAND_R_PLUS_BLOG = _src(
    "Introducing Command R+: A Scalable LLM Built for Business",
    "https://cohere.com/blog/command-r-plus-microsoft-azure",
    date(2024, 4, 4),
)
COMMAND_A_BLOG = _src(
    "Introducing Command A: Max performance, minimal compute", "https://cohere.com/blog/command-a", date(2025, 3, 13)
)
AYA_EXPANSE_BLOG = _src(
    "Aya Expanse: Connecting our world", "https://cohere.com/blog/aya-expanse-connecting-our-world", date(2024, 10, 24)
)
NORTH_VISION_BLOG = _src(
    "Meet North Micro Vision: A 2.4B Native-Resolution Vision-Language Model",
    "https://huggingface.co/blog/CohereLabs/meet-north-micro-vision-instruct",
    date(2026, 8, 12),
)

COMMAND_R7B_ARABIC_BLOG = _src(
    "Introducing Command R7B Arabic", "https://cohere.com/blog/command-r7b-arabic", date(2025, 2, 27)
)
COMMAND_A_REPORT = _src(
    "Command A: An Enterprise-Ready Large Language Model", "https://arxiv.org/abs/2504.00698", date(2025, 4, 1)
)
COMMAND_A_VISION_BLOG = _src(
    "Introducing Command A Vision: Multimodal AI built for business",
    "https://cohere.com/blog/command-a-vision",
    date(2025, 7, 31),
)
COMMAND_A_REASONING_BLOG = _src(
    "Command A Reasoning: Enterprise-grade control for AI agents",
    "https://cohere.com/blog/command-a-reasoning",
    date(2025, 8, 21),
)
COMMAND_A_TRANSLATE_BLOG = _src(
    "Command A Translate: Secure translation for global enterprises",
    "https://cohere.com/blog/command-a-translate",
    date(2025, 8, 28),
)
COMMAND_A_PLUS_BLOG = _src(
    "Introducing Command A+: Making sovereign agentic capabilities available to all",
    "https://cohere.com/blog/command-a-plus",
    date(2026, 5, 20),
)
NORTH_CODE_BLOG = _src(
    "Introducing North Mini Code: Cohere's first model for developers",
    "https://cohere.com/blog/north-mini-code",
    date(2026, 6, 9),
)
NORTH_VISION_CARD = _hf("North-Micro-Vision-Instruct", "North Micro Vision Instruct")

AYA_BLOG = _src(
    "C4AI launches Aya, an LLM covering more than 100 languages", "https://cohere.com/blog/aya", date(2024, 2, 13)
)
AYA_23_BLOG = _src(
    "C4AI Launches Aya 23, 8B and 35B Parameter Open Weights Release",
    "https://cohere.com/blog/aya23",
    date(2024, 5, 23),
)
AYA_23_REPORT = _src(
    "Aya 23: Open Weight Releases to Further Multilingual Progress",
    "https://arxiv.org/abs/2405.15032",
    date(2024, 5, 23),
)
AYA_EXPANSE_REPORT = _src(
    "Aya Expanse: Combining Research Breakthroughs for a New Multilingual Frontier",
    "https://arxiv.org/abs/2412.04261",
    date(2024, 12, 5),
)
AYA_VISION_BLOG = _src(
    "Aya Vision: Expanding the worlds AI can see", "https://cohere.com/blog/aya-vision", date(2025, 3, 4)
)
AYA_VISION_REPORT = _src(
    "Aya Vision: Advancing the Frontier of Multilingual Multimodality",
    "https://arxiv.org/abs/2505.08751",
    date(2025, 5, 13),
)
TINY_AYA_PAGE = _src(
    "Tiny Aya: Bridging Scale and Multilingual Depth",
    "https://cohere.com/research/papers/tiny-aya-bridging-scale-and-multilingual-depth-2026-02-17",
    date(2026, 2, 17),
)
TINY_AYA_REPORT = _src(
    "Tiny Aya: Bridging Scale and Multilingual Depth (technical report)",
    "https://arxiv.org/abs/2603.11510",
    date(2026, 3, 12),
)
TINY_AYA_THINKER_REPORT = _src(
    "Building Multilingual Bridges: Data Mixing as the Pillar of Generalization for In-Language Reasoning",
    "https://arxiv.org/abs/2609.10445",
    date(2026, 9, 9),
)


# --- Helpers -----------------------------------------------------------------------------------
def _priced(src: SourceReference, input_price: float, output_price: float, note: str) -> ModelPricing:
    return reported_pricing(src, input_price, None, output_price).model_copy(update={"note": note})


def _weights_only(src: SourceReference, licence: str) -> ModelPricing:
    return not_applicable_pricing(src, f"Weights-only release on Hugging Face ({licence}); Cohere publishes no token price.")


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
        provider_id="cohere",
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


def _score(model_id: str, benchmark_id: str, value: float, src: SourceReference, *setup: tuple[str, str]) -> BenchmarkScore:
    return BenchmarkScore(
        model_id=model_id,
        benchmark_id=benchmark_id,
        value=value,
        setup=tuple(SetupDetail(label=label, value=text) for label, text in setup),
        source=src,
    )


GENERATE_2023_NOTE = (
    "The June 2023 page gives one Generate-endpoint price for 'default' models ($15 per 1M tokens, input and "
    "output charged equally; $30 for custom models) without naming any model, so no per-model launch price is "
    "recorded."
)
NO_PRICE_PAGE = "The archived cohere.com/pricing snapshots after release do not show a readable price for this model."
CC_BY_NC = "CC-BY-NC research licence"

MODELS: tuple[ModelRecord, ...] = (
    # --- Command (2023) ------------------------------------------------------------------------
    _model(
        "command", "Command", "command", FRONTIER,
        "Cohere's flagship generation model at release: the `command` id replaced `command-xlarge` on "
        "2023-04-26 (the Command beta, command-xlarge-20221108, predates the 2022-11-30 floor). Context is "
        "the 4096 max tokens of the May 2023 docs models page.",
        date(2023, 4, 26), 4096, TEXT, CLOSED, API,
        not_reported_pricing(PRICING_2023_06, GENERATE_2023_NOTE),
        CL_NAMES,
    ),
    _model(
        "command-light", "Command Light", "command-light", LITE,
        "Smaller, faster version of Command at release; the `command-light` id replaced `command-medium` "
        "on 2023-04-26. Context is the 4096 max tokens of the May 2023 docs models page.",
        date(2023, 4, 26), 4096, TEXT, CLOSED, API,
        not_reported_pricing(
            PRICING_2023_06,
            GENERATE_2023_NOTE + " The March 2024 snapshot lists Command Light at $0.30 input / $0.60 output per 1M tokens.",
        ),
        CL_NAMES,
    ),
    _model(
        "command-nightly", "Command Nightly", "command-nightly", FRONTIER,
        "Weekly-retrained experimental build of the flagship Command model at release (launched as "
        "`command-xlarge-nightly` on 2023-01-17, renamed `command-nightly` on 2023-04-26); listed as its own "
        "model on the docs models page. Context is the 128k the November 2024 docs models page lists.",
        date(2023, 1, 17), 128_000, TEXT, CLOSED, API,
        not_reported_pricing(CL_NIGHTLY, "No separate price for the nightly models was found on Cohere's pricing pages."),
        CL_NIGHTLY,
    ),
    _model(
        "command-light-nightly", "Command Light Nightly", "command-light-nightly", LITE,
        "Experimental build of the small Command model at release (launched as `command-medium-nightly` on "
        "2023-01-17, renamed `command-light-nightly` on 2023-04-26); listed as its own model on the docs "
        "models page. Context is the 4k the November 2024 docs models page lists.",
        date(2023, 1, 17), 4096, TEXT, CLOSED, API,
        not_reported_pricing(CL_NIGHTLY, "No separate price for the nightly models was found on Cohere's pricing pages."),
        CL_NIGHTLY,
    ),
    # --- Command R series (2024) ---------------------------------------------------------------
    _model(
        "command-r-03-2024", "Command R (03-2024)", "command-r-03-2024", MID,
        "Cohere's 'scalable' 35B model at release (March 2024), below the flagship tier; alias `command-r` "
        f"pointed here. Research weights c4ai-command-r-v01 ({CC_BY_NC}).",
        date(2024, 3, 11), 128_000, TEXT, OPEN, API_WEIGHTS,
        _priced(PRICING_2024_03, 0.50, 1.50, "Same launch price stated in the Command R launch post (March 2024)."),
        COMMAND_R_LAUNCH,
    ),
    _model(
        "command-r-plus-04-2024", "Command R+ (04-2024)", "command-r-plus-04-2024", FRONTIER,
        "Cohere's most powerful model at release (April 2024); alias `command-r-plus` pointed here. "
        f"104B research weights c4ai-command-r-plus ({CC_BY_NC}).",
        date(2024, 4, 4), 128_000, TEXT, OPEN, API_WEIGHTS,
        _priced(PRICING_2024_04, 3.00, 15.00, "Same launch price stated in the Command R+ launch post (April 2024)."),
        COMMAND_R_PLUS_BLOG,
    ),
    _model(
        "command-r-08-2024", "Command R (08-2024)", "command-r-08-2024", MID,
        "August 2024 refresh of the mid-tier Command R at release; 32B research weights "
        f"c4ai-command-r-08-2024 ({CC_BY_NC}).",
        date(2024, 8, 30), 128_000, TEXT, OPEN, API_WEIGHTS,
        _priced(PRICING_2024_09, 0.15, 0.60, "Same launch price stated in the August 2024 refresh changelog."),
        CL_REFRESH,
    ),
    _model(
        "command-r-plus-08-2024", "Command R+ (08-2024)", "command-r-plus-08-2024", FRONTIER,
        "August 2024 refresh of the flagship Command R+ at release; 104B research weights "
        f"c4ai-command-r-plus-08-2024 ({CC_BY_NC}).",
        date(2024, 8, 30), 128_000, TEXT, OPEN, API_WEIGHTS,
        _priced(PRICING_2024_09, 2.50, 10.00, "Same launch price stated in the August 2024 refresh changelog."),
        CL_REFRESH,
    ),
    _model(
        "command-r7b-12-2024", "Command R7B", "command-r7b-12-2024", LITE,
        "Smallest and fastest model of the R series at release (December 2024); 7B research weights "
        f"c4ai-command-r7b-12-2024 ({CC_BY_NC}).",
        date(2024, 12, 13), 128_000, TEXT, OPEN, API_WEIGHTS,
        _priced(
            PRICING_2024_12, 0.0375, 0.15,
            "Archived pricing page two weeks after the 2024-12-13 launch; the January 2025 snapshot shows the same price.",
        ),
        CL_R7B,
    ),
    _model(
        "command-r7b-arabic-02-2025", "Command R7B Arabic", None, LITE,
        "Lightweight Arabic-optimised variant of Command R7B at release (February 2025); open-weights "
        f"release c4ai-command-r7b-arabic-02-2025 ({CC_BY_NC}).",
        date(2025, 2, 27), 128_000, TEXT, OPEN, WEIGHTS,
        not_applicable_pricing(
            _hf("c4ai-command-r7b-arabic-02-2025", "Cohere Labs Command R7B Arabic"),
            f"Open-weights release on Hugging Face ({CC_BY_NC}). The launch post says it is also available on the "
            "Cohere platform (the changelog points to the playground), but Cohere documents no API model id or token price.",
        ),
        COMMAND_R7B_ARABIC_BLOG,
    ),
    # --- Command A family (2025-2026) ----------------------------------------------------------
    _model(
        "command-a-03-2025", "Command A", "command-a-03-2025", FRONTIER,
        "Cohere's most performant model at release (March 2025), 111B parameters; research weights "
        f"c4ai-command-a-03-2025 ({CC_BY_NC}).",
        date(2025, 3, 13), 256_000, TEXT, OPEN, API_WEIGHTS,
        _priced(PRICING_2025_03, 2.50, 10.00, "Same launch price stated in the Command A launch post."),
        COMMAND_A_BLOG,
    ),
    _model(
        "command-a-vision-07-2025", "Command A Vision", "command-a-vision-07-2025", FRONTIER,
        "Cohere's first commercial image-understanding model at release (July 2025), 112B Command A-class; "
        f"research weights command-a-vision-07-2025 ({CC_BY_NC}).",
        date(2025, 7, 31), 128_000, TEXT_IMAGE, OPEN, API_WEIGHTS,
        not_reported_pricing(COMMAND_A_VISION_BLOG, NO_PRICE_PAGE + " The launch post points to sales for private-deployment pricing."),
        CL_VISION,
    ),
    _model(
        "command-a-reasoning-08-2025", "Command A Reasoning", "command-a-reasoning-08-2025", FRONTIER,
        "Cohere's most advanced reasoning model at release (August 2025), 111B parameters; research weights "
        f"command-a-reasoning-08-2025 ({CC_BY_NC}).",
        date(2025, 8, 21), 256_000, TEXT, OPEN, API_WEIGHTS,
        not_reported_pricing(COMMAND_A_REASONING_BLOG, NO_PRICE_PAGE),
        CL_REASONING,
    ),
    _model(
        "command-a-translate-08-2025", "Command A Translate", "command-a-translate-08-2025", FRONTIER,
        "Cohere's 111B Command A-class translation model at release (August 2025); 16K context = 8K input + 8K "
        f"output. Research weights command-a-translate-08-2025 ({CC_BY_NC}).",
        date(2025, 8, 28), 16_000, TEXT, OPEN, API_WEIGHTS,
        not_reported_pricing(COMMAND_A_TRANSLATE_BLOG, NO_PRICE_PAGE),
        CL_TRANSLATE,
    ),
    _model(
        "command-a-plus-05-2026", "Command A+", "command-a-plus-05-2026", FRONTIER,
        "Cohere's fastest and most powerful model at release (May 2026): first MoE, 218B total / 25B active, "
        "128K input and 64K output; Apache 2.0 weights (BF16, FP8, W4A4 repos).",
        date(2026, 5, 20), 128_000, TEXT_IMAGE, OPEN, API_WEIGHTS,
        not_reported_pricing(COMMAND_A_PLUS_BLOG, NO_PRICE_PAGE),
        CL_A_PLUS,
    ),
    # --- North models (2026) ---------------------------------------------------------------------
    _model(
        "north-mini-code-1-0", "North Mini Code 1.0", "north-mini-code-1.0", LITE,
        "Small agentic coding MoE at release (June 2026), 30B total / 3B active, 256K input and 64K output; "
        "Apache 2.0 weights.",
        date(2026, 6, 9), 256_000, TEXT, OPEN, API_WEIGHTS,
        not_reported_pricing(NORTH_CODE_BLOG, "No per-token price for north-mini-code-1.0 was found on Cohere's pricing pages."),
        CL_NORTH_CODE,
    ),
    _model(
        "north-micro-vision-instruct", "North Micro Vision Instruct", None, LITE,
        "Compact 2.4B vision-language model at release (August 2026); Apache 2.0 weights. Context is the "
        "128K language backbone window (multimodal prompts validated to 8K).",
        date(2026, 8, 12), 128_000, TEXT_IMAGE, OPEN, WEIGHTS,
        _weights_only(NORTH_VISION_CARD, "Apache 2.0"),
        NORTH_VISION_BLOG,
    ),
    _model(
        "north-small-translate-1-0", "North Small Translate 1.0", "north-small-translate-1.0", MID,
        "Translation-only MoE named 'Small' in the North family at release (September 2026), 218B total / 25B "
        "active, 16K context; CC BY-NC 4.0 weights; free-tier Chat API.",
        date(2026, 9, 9), 16_000, TEXT, OPEN, API_WEIGHTS,
        not_reported_pricing(CL_NORTH_TRANSLATE, "Offered on the free tier of the Chat V2 API; no per-token price published."),
        CL_NORTH_TRANSLATE,
    ),
    # --- Aya (Cohere For AI / Cohere Labs) -------------------------------------------------------
    _model(
        "aya-101", "Aya 101", None, MID,
        "13B massively multilingual (101 languages) research model at release (February 2024), "
        "mid-sized relative to Cohere's lineup; Apache 2.0 weights. No context length published.",
        date(2024, 2, 13), None, TEXT, OPEN, WEIGHTS,
        _weights_only(_hf("aya-101", "Aya 101"), "Apache 2.0"),
        AYA_BLOG,
    ),
    _model(
        "aya-23-8b", "Aya 23 8B", None, LITE,
        f"Small 8B multilingual research model of the Aya 23 family at release (May 2024); {CC_BY_NC} weights.",
        date(2024, 5, 23), 8192, TEXT, OPEN, WEIGHTS,
        _weights_only(_hf("aya-23-8B", "Aya 23 8B"), CC_BY_NC),
        AYA_23_BLOG,
    ),
    _model(
        "aya-23-35b", "Aya 23 35B", None, MID,
        f"Larger 35B multilingual research model of the Aya 23 family at release (May 2024); {CC_BY_NC} weights.",
        date(2024, 5, 23), 8192, TEXT, OPEN, WEIGHTS,
        _weights_only(_hf("aya-23-35B", "Aya 23 35B"), CC_BY_NC),
        AYA_23_BLOG,
    ),
    _model(
        "aya-expanse-8b", "Aya Expanse 8B", "c4ai-aya-expanse-8b", LITE,
        f"Small 8B multilingual model of the Aya Expanse family at release (October 2024); {CC_BY_NC} weights.",
        date(2024, 10, 24), 8_000, TEXT, OPEN, API_WEIGHTS,
        _priced(PRICING_2024_11, 0.50, 1.50, "Price stated for Aya Expanse 8B and 32B in the pricing FAQ; the model was retired from the API on 2026-04-04."),
        AYA_EXPANSE_BLOG,
    ),
    _model(
        "aya-expanse-32b", "Aya Expanse 32B", "c4ai-aya-expanse-32b", MID,
        f"Larger 32B multilingual model of the Aya Expanse family at release (October 2024); {CC_BY_NC} weights.",
        date(2024, 10, 24), 128_000, TEXT, OPEN, API_WEIGHTS,
        _priced(PRICING_2024_11, 0.50, 1.50, "Price stated for Aya Expanse 8B and 32B in the pricing FAQ."),
        AYA_EXPANSE_BLOG,
    ),
    _model(
        "aya-vision-8b", "Aya Vision 8B", "c4ai-aya-vision-8b", LITE,
        f"Small 8B multilingual vision model at release (March 2025); {CC_BY_NC} weights.",
        date(2025, 3, 4), 16_000, TEXT_IMAGE, OPEN, API_WEIGHTS,
        not_reported_pricing(AYA_VISION_BLOG, NO_PRICE_PAGE + " The model was retired from the API on 2026-04-04."),
        AYA_VISION_BLOG,
    ),
    _model(
        "aya-vision-32b", "Aya Vision 32B", "c4ai-aya-vision-32b", MID,
        f"Larger 32B multilingual vision model at release (March 2025); {CC_BY_NC} weights.",
        date(2025, 3, 4), 16_000, TEXT_IMAGE, OPEN, API_WEIGHTS,
        not_reported_pricing(AYA_VISION_BLOG, NO_PRICE_PAGE),
        AYA_VISION_BLOG,
    ),
    _model(
        "tiny-aya-base", "Tiny Aya Base", None, LITE,
        f"Pretrained 3.35B base model of the Tiny Aya family at release (February 2026); {CC_BY_NC} weights.",
        date(2026, 2, 17), 8_000, TEXT, OPEN, WEIGHTS,
        _weights_only(TINY_AYA_DOCS, CC_BY_NC),
        TINY_AYA_PAGE,
    ),
    *(
        _model(
            f"tiny-aya-{variant}", f"Tiny Aya {variant.title()}", f"tiny-aya-{variant}", LITE,
            f"3.35B instruction-tuned Tiny Aya variant ({focus}) at release (February 2026); {CC_BY_NC} weights.",
            date(2026, 2, 17), 8_000, TEXT, OPEN, API_WEIGHTS,
            not_reported_pricing(TINY_AYA_DOCS, "No per-token API price for Tiny Aya was found on Cohere's pricing pages."),
            TINY_AYA_PAGE,
        )
        for variant, focus in (
            ("global", "balanced across languages and regions"),
            ("earth", "West Asian and African languages"),
            ("fire", "South Asian languages"),
            ("water", "European and Asia-Pacific languages"),
        )
    ),
    _model(
        "tiny-aya-base-32k", "Tiny Aya Base 32K", None, LITE,
        f"32K-context 3.35B Tiny Aya base checkpoint at release (September 2026); {CC_BY_NC} weights.",
        date(2026, 9, 9), 32_000, TEXT, OPEN, WEIGHTS,
        _weights_only(_hf("tiny-aya-base-32K", "Tiny Aya Base 32K"), CC_BY_NC),
        TINY_AYA_THINKER_REPORT,
    ),
    _model(
        "tiny-aya-l2-thinker", "Tiny Aya L2-Thinker", None, LITE,
        f"3.35B reasoning model that thinks in the prompt's language at release (September 2026); {CC_BY_NC} weights.",
        date(2026, 9, 9), 32_000, TEXT, OPEN, WEIGHTS,
        _weights_only(_hf("tiny-aya-l2-thinker", "Tiny Aya L2-Thinker"), CC_BY_NC),
        TINY_AYA_THINKER_REPORT,
    ),
    _model(
        "tiny-aya-en-thinker", "Tiny Aya En-Thinker", None, LITE,
        f"3.35B reasoning model with English thinking traces at release (September 2026); {CC_BY_NC} weights.",
        date(2026, 9, 9), 32_000, TEXT, OPEN, WEIGHTS,
        _weights_only(_hf("tiny-aya-en-thinker", "Tiny Aya En-Thinker"), CC_BY_NC),
        TINY_AYA_THINKER_REPORT,
    ),
)

# Global-MMLU is used by three Aya reports' main tables and is in neither benchmarks.py nor catalog.py.
BENCHMARKS = (
    _benchmark(
        "global-mmlu",
        "Global-MMLU",
        GK,
        "Global-MMLU, MMLU translated into 42 languages with culturally sensitive / agnostic subsets",
        PROVIDER_SETUP,
        _info(
            "Multilingual general knowledge: MMLU questions professionally or community translated into many "
            "languages, with subsets tagged as culturally sensitive or culturally agnostic.",
            "Global-MMLU: the MMLU test set in 42 languages; reports average accuracy over the languages they cover.",
            "Multiple-choice accuracy reported as a percentage, averaged over the evaluated languages.",
            "Higher scores indicate broader multilingual knowledge; random chance is 25%.",
            ("Shot count and the set of languages averaged are recorded per score.",),
            ("Averages over different language sets are not directly comparable.",),
        ),
        _paper(
            "Global MMLU: Understanding and Addressing Cultural and Linguistic Biases in Multilingual Evaluation",
            "Singh et al.",
            "https://arxiv.org/abs/2412.03304",
            date(2024, 12, 4),
        ),
    ),
)

T3 = ("Table", "Command A report Table 3 (standard benchmarks)")
T12 = ("Table", "Command A report Table 12 (code understanding); 1-shot pass@1")
T13 = ("Table", "Command A report Table 13 (code editing); internal reproduction, identical prompt")
R_PLUS_REFRESH = ("Model label", "'Command R+ Refresh' (the August 2024 refresh, command-r-plus-08-2024)")
R_REFRESH = ("Model label", "'Command R Refresh' (the August 2024 refresh, command-r-08-2024)")
MMLU_SETUP = ("Shots", "5-shot, chain-of-thought (simple-evals)")
GPQA_SETUP = ("Shots", "0-shot, chain-of-thought; diamond subset")
IFEVAL_SETUP = ("Metric", "Average of prompt-level and instruction-level strict accuracy")
LCB_SETUP = ("Version", "LiveCodeBench v5 (10/24-2/25)")
AYA23_MGSM = ("Shots", "5-shot native-language CoT, strict match, average of 7 languages")
EXPANSE_GMMLU = ("Shots", "5-shot; Global-MMLU over the 23 Aya languages")
AYA_VISION_TABLE = ("Table", "Aya Vision report Table 5 (multilingual text-only benchmarks)")
APLUS_POST = ("Reported in", "Command A+ launch post, multimodal comparison with Command A Vision (no setup given)")
NMV_HARNESS = ("Harness", "VLMEvalKit, generation capped at 1,024 tokens; card value converted from a 0-1 fraction")

SCORES: tuple[BenchmarkScore, ...] = (
    # Command A technical report (Command A, Command R7B, August 2024 refresh models)
    _score("command-a-03-2025", "mmlu", 85.5, COMMAND_A_REPORT, MMLU_SETUP, T3),
    _score("command-a-03-2025", "mmlu-pro", 69.6, COMMAND_A_REPORT, ("Shots", "5-shot, chain-of-thought"), T3),
    _score("command-a-03-2025", "gpqa-diamond", 50.8, COMMAND_A_REPORT, GPQA_SETUP, T3),
    _score("command-a-03-2025", "ifeval", 90.9, COMMAND_A_REPORT, IFEVAL_SETUP, T3),
    _score("command-a-03-2025", "math", 80.0, COMMAND_A_REPORT, ("Split", "MATH (all)"), ("Table", "Command A report Tables 1 and 15")),
    _score("command-a-03-2025", "aime-2024", 23.3, COMMAND_A_REPORT, ("Table", "Command A report Table 15 (reasoning)")),
    _score("command-a-03-2025", "mbpp-plus", 86.2, COMMAND_A_REPORT, T12),
    _score("command-a-03-2025", "livecodebench", 26.9, COMMAND_A_REPORT, LCB_SETUP, T12),
    _score("command-a-03-2025", "swe-bench-verified", 26.8, COMMAND_A_REPORT, T13),
    _score("command-a-03-2025", "aider-polyglot", 14.7, COMMAND_A_REPORT, T13),
    _score(
        "command-a-03-2025", "ruler", 95.0, COMMAND_A_REPORT,
        ("Context", "Average over 4K-128K"), ("Also reported", "84.6 (256K)"), ("Table", "Command A report Table 21"),
    ),
    _score("command-r7b-12-2024", "mmlu", 65.2, COMMAND_A_REPORT, MMLU_SETUP, T3),
    _score("command-r7b-12-2024", "mmlu-pro", 42.4, COMMAND_A_REPORT, ("Shots", "5-shot, chain-of-thought"), T3),
    _score("command-r7b-12-2024", "gpqa-diamond", 26.3, COMMAND_A_REPORT, GPQA_SETUP, T3),
    _score("command-r7b-12-2024", "ifeval", 77.9, COMMAND_A_REPORT, IFEVAL_SETUP, T3),
    _score("command-r7b-12-2024", "math", 59.1, COMMAND_A_REPORT, ("Table", "Command A report Table 1 (key results)")),
    _score("command-r7b-12-2024", "mbpp-plus", 72.0, COMMAND_A_REPORT, T12),
    _score("command-r7b-12-2024", "livecodebench", 9.0, COMMAND_A_REPORT, LCB_SETUP, T12),
    _score("command-r7b-12-2024", "swe-bench-verified", 3.6, COMMAND_A_REPORT, T13),
    _score("command-r7b-12-2024", "aider-polyglot", 2.7, COMMAND_A_REPORT, T13),
    _score("command-r-plus-08-2024", "swe-bench-verified", 17.0, COMMAND_A_REPORT, T13, R_PLUS_REFRESH),
    _score("command-r-plus-08-2024", "aider-polyglot", 2.2, COMMAND_A_REPORT, T13, R_PLUS_REFRESH),
    _score(
        "command-r-plus-08-2024", "ruler", 87.9, COMMAND_A_REPORT,
        ("Context", "Average over 4K-128K"), ("Table", "Command A report Table 21"), R_PLUS_REFRESH,
    ),
    _score("command-r-08-2024", "swe-bench-verified", 11.6, COMMAND_A_REPORT, T13, R_REFRESH),
    _score("command-r-08-2024", "aider-polyglot", 1.8, COMMAND_A_REPORT, T13, R_REFRESH),
    # Command A+ launch post (multimodal), which also reports Command A Vision
    _score("command-a-plus-05-2026", "mmmu-pro", 63.0, COMMAND_A_PLUS_BLOG, APLUS_POST),
    _score("command-a-plus-05-2026", "mmmu", 75.1, COMMAND_A_PLUS_BLOG, APLUS_POST),
    _score("command-a-plus-05-2026", "mathvista", 80.6, COMMAND_A_PLUS_BLOG, APLUS_POST),
    _score("command-a-plus-05-2026", "charxiv", 52.7, COMMAND_A_PLUS_BLOG, ("Subset", "CharXiv reasoning"), APLUS_POST),
    _score("command-a-vision-07-2025", "mmmu", 65.3, COMMAND_A_PLUS_BLOG, APLUS_POST),
    _score("command-a-vision-07-2025", "mathvista", 73.5, COMMAND_A_PLUS_BLOG, APLUS_POST),
    _score("command-a-vision-07-2025", "charxiv", 46.9, COMMAND_A_PLUS_BLOG, ("Subset", "CharXiv reasoning"), APLUS_POST),
    # North Micro Vision Instruct model card
    _score("north-micro-vision-instruct", "mmbench", 68.7, NORTH_VISION_CARD, ("Version", "MMBench DEV EN v1.1"), NMV_HARNESS),
    _score("north-micro-vision-instruct", "chartqa", 80.8, NORTH_VISION_CARD, ("Split", "test"), NMV_HARNESS),
    _score("north-micro-vision-instruct", "docvqa", 92.1, NORTH_VISION_CARD, ("Split", "validation"), NMV_HARNESS),
    _score("north-micro-vision-instruct", "ai2d", 77.5, NORTH_VISION_CARD, ("Split", "test"), NMV_HARNESS),
    _score("north-micro-vision-instruct", "mmmu", 32.9, NORTH_VISION_CARD, ("Split", "dev/validation"), NMV_HARNESS),
    _score("north-micro-vision-instruct", "mmlu", 50.4, NORTH_VISION_CARD, ("Split", "test"), NMV_HARNESS),
    _score("north-micro-vision-instruct", "mmlu-pro", 30.7, NORTH_VISION_CARD, ("Split", "test"), NMV_HARNESS),
    _score("north-micro-vision-instruct", "ifeval", 74.9, NORTH_VISION_CARD, NMV_HARNESS),
    # Aya reports
    _score("aya-23-8b", "mgsm", 36.6, AYA_23_REPORT, AYA23_MGSM, ("Also reported", "36.5 (Aya Expanse report, 5-shot)")),
    _score("aya-23-35b", "mgsm", 53.7, AYA_23_REPORT, AYA23_MGSM, ("Also reported", "53.7 (Aya Expanse report, 5-shot)")),
    _score(
        "aya-101", "mgsm", 8.1, AYA_23_REPORT, AYA23_MGSM,
        ("Evaluated in", "Aya 23 report Table 6, with the Aya 23 evaluation framework"),
    ),
    _score("aya-23-8b", "global-mmlu", 48.1, AYA_EXPANSE_REPORT, EXPANSE_GMMLU, ("Evaluated in", "Aya Expanse report Table 2")),
    _score("aya-23-35b", "global-mmlu", 57.9, AYA_EXPANSE_REPORT, EXPANSE_GMMLU, ("Evaluated in", "Aya Expanse report Table 3")),
    _score("aya-expanse-8b", "mgsm", 67.0, AYA_EXPANSE_REPORT, ("Shots", "5-shot"), ("Table", "Aya Expanse report Table 2")),
    _score("aya-expanse-8b", "global-mmlu", 53.7, AYA_EXPANSE_REPORT, EXPANSE_GMMLU, ("Table", "Aya Expanse report Table 2")),
    _score("aya-expanse-32b", "mgsm", 73.4, AYA_EXPANSE_REPORT, ("Shots", "5-shot"), ("Table", "Aya Expanse report Table 3")),
    _score("aya-expanse-32b", "global-mmlu", 66.9, AYA_EXPANSE_REPORT, EXPANSE_GMMLU, ("Table", "Aya Expanse report Table 3")),
    _score("aya-vision-8b", "mgsm", 76.42, AYA_VISION_REPORT, ("Languages", "6 MGSM languages within Aya's 23"), AYA_VISION_TABLE),
    _score("aya-vision-8b", "ifeval", 82.78, AYA_VISION_REPORT, ("Metric", "Accuracy (English)"), AYA_VISION_TABLE),
    _score("aya-vision-32b", "mgsm", 79.46, AYA_VISION_REPORT, ("Languages", "6 MGSM languages within Aya's 23"), AYA_VISION_TABLE),
    _score("aya-vision-32b", "ifeval", 78.50, AYA_VISION_REPORT, ("Metric", "Accuracy (English)"), AYA_VISION_TABLE),
    _score(
        "tiny-aya-global", "global-mmlu", 44.9, TINY_AYA_REPORT,
        ("Harness", "lm-eval harness default configuration; average of 42 languages (std 7.3)"),
        ("Table", "Tiny Aya report Table 4"),
    ),
)
