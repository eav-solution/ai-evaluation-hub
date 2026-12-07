"""Alibaba (Qwen) model history, 2025-01-01 to 2026-12-06 (stage module; see history/__init__.py).

API records are the International (Singapore) Model Studio ids; release dates come from the
Model Studio "Model releases and updates" log unless a release post dates the model.
Archived Model Studio pages merge cells across rows (rowspan); a price or context window shared
by several rows of one family table is read as applying to each of those rows.
"""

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
VISION = (Modality.TEXT, Modality.IMAGE, Modality.VIDEO)
OMNI_IN = (Modality.TEXT, Modality.IMAGE, Modality.AUDIO, Modality.VIDEO)
TEXT_AUDIO = (Modality.TEXT, Modality.AUDIO)


def _src(title: str, url: str, published: date | None = None, publisher: str = "Qwen, Alibaba Cloud") -> SourceReference:
    return source(title, publisher, "alibaba", url, published, verified_at=STAGE_DATE)


def _studio(title: str, url: str, published: date | None = None) -> SourceReference:
    return _src(title, url, published, publisher="Alibaba Cloud")


def _archived(timestamp: str, page: str, title: str, published: date) -> SourceReference:
    return _studio(
        f"{title} (archived {published.isoformat()})",
        f"https://web.archive.org/web/{timestamp}/https://www.alibabacloud.com/help/en/model-studio/{page}",
        published,
    )


def _card(repo: str) -> SourceReference:
    return _src(f"{repo} model card", f"https://huggingface.co/Qwen/{repo}")


# Model Studio documentation
STUDIO_LOG = _studio(
    "Alibaba Cloud Model Studio: Model releases and updates",
    "https://www.alibabacloud.com/help/en/model-studio/newly-released-models",
)
MS_2025_04 = _archived("20250409115449", "models", "Model Studio models", date(2025, 4, 9))
MS_2025_05 = _archived("20250501130815", "models", "Model Studio models", date(2025, 5, 1))
MS_2025_06 = _archived("20250614205430", "models", "Model Studio models", date(2025, 6, 14))
MS_2025_07 = _archived("20250724002411", "models", "Model Studio models", date(2025, 7, 24))
MS_2025_08 = _archived("20250801172923", "models", "Model Studio models", date(2025, 8, 1))
MS_2025_09 = _archived("20250908201053", "models", "Model Studio models", date(2025, 9, 8))
MS_2025_10 = _archived("20251002105154", "models", "Model Studio models", date(2025, 10, 2))
MS_2025_11 = _archived("20251102163238", "models", "Model Studio models", date(2025, 11, 2))
MS_2026_01 = _archived("20260109181523", "models", "Model Studio models", date(2026, 1, 9))

# Technical reports
QWEN25_1M_REPORT = _src("Qwen2.5-1M Technical Report", "https://arxiv.org/abs/2501.15383", date(2025, 1, 26))
QWEN3_REPORT = _src("Qwen3 Technical Report", "https://arxiv.org/abs/2505.09388", date(2025, 5, 14))
QWEN3_VL_REPORT = _src("Qwen3-VL Technical Report", "https://arxiv.org/abs/2511.21631", date(2025, 11, 26))

PER_1K_NOTE = "Page lists prices per 1,000 tokens; multiplied by 1,000 to per-1M tokens (unit conversion only)."


def _with_note(pricing: ModelPricing, note: str) -> ModelPricing:
    return pricing.model_copy(update={"note": note})


def _weights_only(card: SourceReference) -> ModelPricing:
    return not_applicable_pricing(card, "Open weights on Hugging Face; no first-party API price found for this release.")


def _free_trial(page: SourceReference, later: str) -> ModelPricing:
    return not_reported_pricing(page, f"Listed as a time-limited free trial at launch; {later}")


def _modes(page: SourceReference, inp: float, non_thinking_out: float, thinking_out: float, note: str | None = None) -> ModelPricing:
    pricing = reported_pricing_bands(
        page,
        (
            reported_band("non-thinking", "Non-thinking", "International price per 1M tokens, non-thinking output", inp, None, non_thinking_out, is_base=True),
            reported_band("thinking", "Thinking", "International price per 1M tokens, thinking-mode output (chain of thought + response)", inp, None, thinking_out),
        ),
    )
    return _with_note(pricing, note) if note else pricing


def _tiers(page: SourceReference, *rows: tuple[str, float, float], note: str | None = None) -> ModelPricing:
    bands = tuple(
        reported_band(
            f"input-{label.lower().replace(' ', '').replace('–', '-')}",
            f"Input {label}",
            f"International tiered price per 1M tokens when request input is {label}",
            inp,
            None,
            out,
            is_base=index == 0,
        )
        for index, (label, inp, out) in enumerate(rows)
    )
    pricing = reported_pricing_bands(page, bands)
    return _with_note(pricing, note) if note else pricing


def _plus_tiers(page: SourceReference) -> ModelPricing:
    """Qwen-Plus 1M-context tiers: input price, non-thinking and thinking output per input tier."""
    return reported_pricing_bands(
        page,
        (
            reported_band("le-256k-non-thinking", "Input 0-256K, non-thinking", "International price per 1M tokens, input up to 256K, non-thinking output", 0.4, None, 1.2, is_base=True),
            reported_band("le-256k-thinking", "Input 0-256K, thinking", "International price per 1M tokens, input up to 256K, thinking output", 0.4, None, 4.0),
            reported_band("256k-1m-non-thinking", "Input 256K-1M, non-thinking", "International price per 1M tokens, input 256K to 1M, non-thinking output", 1.2, None, 3.6),
            reported_band("256k-1m-thinking", "Input 256K-1M, thinking", "International price per 1M tokens, input 256K to 1M, thinking output", 1.2, None, 12.0),
        ),
    )


def _model(
    model_id: str,
    name: str,
    tier: ModelTier,
    reason: str,
    released: date,
    context: int | None,
    inputs: tuple[Modality, ...],
    spec: SourceReference,
    pricing: ModelPricing,
    *,
    api_id: str | None = None,
    outputs: tuple[Modality, ...] = TEXT,
    open_weights: bool = True,
) -> ModelRecord:
    if open_weights:
        availability = Availability.OFFICIAL_API_AND_WEIGHTS if api_id else Availability.OFFICIAL_WEIGHTS
    else:
        availability = Availability.OFFICIAL_API
    return ModelRecord(
        id=model_id,
        display_name=name,
        api_model_id=api_id,
        provider_id="alibaba",
        tier=tier,
        tier_reason=reason,
        release_date=released,
        context_window_tokens=context,
        input_modalities=inputs,
        output_modalities=outputs,
        weights_status=WeightsStatus.OPEN_WEIGHT if open_weights else WeightsStatus.CLOSED,
        availability=availability,
        pricing=pricing,
        specification_source=spec,
        verified_at=STAGE_DATE,
        archived_at=STAGE_DATE,
    )


def _api(model_id: str, name: str, tier: ModelTier, reason: str, released: date, context: int | None, inputs, spec, pricing, *, outputs=TEXT, api_id: str | None = None) -> ModelRecord:
    return _model(model_id, name, tier, reason, released, context, inputs, spec, pricing, api_id=api_id or model_id, outputs=outputs, open_weights=False)


def _s(model_id: str, benchmark_id: str, value: float, src: SourceReference, *setup: tuple[str, str]) -> BenchmarkScore:
    return BenchmarkScore(
        model_id=model_id,
        benchmark_id=benchmark_id,
        value=value,
        setup=tuple(SetupDetail(label=label, value=detail) for label, detail in setup),
        source=src,
    )


# Cards
C_Q25_7B_1M = _card("Qwen2.5-7B-Instruct-1M")
C_Q25_14B_1M = _card("Qwen2.5-14B-Instruct-1M")
C_VL_3B = _card("Qwen2.5-VL-3B-Instruct")
C_VL_7B = _card("Qwen2.5-VL-7B-Instruct")
C_VL_32B = _card("Qwen2.5-VL-32B-Instruct")
C_VL_72B = _card("Qwen2.5-VL-72B-Instruct")
C_QWQ = _card("QwQ-32B")
C_OMNI_7B = _card("Qwen2.5-Omni-7B")
C_OMNI_3B = _card("Qwen2.5-Omni-3B")


def _q3card(size: str) -> SourceReference:
    return _card(f"Qwen3-{size}")


MODELS_2025: tuple[ModelRecord, ...] = (
    # ---- January 2025
    _api(
        "qwen-max-2025-01-25", "Qwen2.5-Max (qwen-max-2025-01-25)", FRONTIER,
        "Qwen-Max flagship at release (January 2025): the release post names qwen-max-2025-01-25 as the Qwen2.5-Max API; "
        "the qwen-max alias pointed at this snapshot.",
        date(2025, 1, 28), 32_768, TEXT, MS_2025_04,
        _with_note(reported_pricing(MS_2025_04, 1.6, None, 6.4), f"Earliest archived Model Studio page (April 2025). {PER_1K_NOTE} Batch calls half price."),
    ),
    _api(
        "qwen-plus-2025-01-25", "Qwen-Plus (qwen-plus-2025-01-25)", MID,
        "Qwen-Plus balanced tier at release (January 2025), between Qwen-Max and Qwen-Turbo; the qwen-plus alias pointed at this snapshot.",
        date(2025, 1, 30), 131_072, TEXT, MS_2025_04,
        _with_note(reported_pricing(MS_2025_04, 0.4, None, 1.2), f"Earliest archived Model Studio page (April 2025). {PER_1K_NOTE} Batch calls half price."),
    ),
    _model(
        "qwen2-5-7b-instruct-1m", "Qwen2.5-7B-Instruct-1M", LITE,
        "Smaller of the two Qwen2.5-1M long-context open models at release (January 2025).",
        date(2025, 1, 27), 1_010_000, TEXT, C_Q25_7B_1M,
        _free_trial(MS_2025_04, "the July 2025 Model Studio page lists $0.368 input / $1.47 output per 1M tokens."),
        api_id="qwen2.5-7b-instruct-1m",
    ),
    _model(
        "qwen2-5-14b-instruct-1m", "Qwen2.5-14B-Instruct-1M", LITE,
        "Smaller open-weight size at release (January 2025); lite, below the largest open Qwen2.5 model (Qwen2.5-72B-Instruct). Larger of the two Qwen2.5-1M long-context models.",
        date(2025, 1, 27), 1_010_000, TEXT, C_Q25_14B_1M,
        _free_trial(MS_2025_04, "the July 2025 Model Studio page lists $0.805 input / $3.22 output per 1M tokens."),
        api_id="qwen2.5-14b-instruct-1m",
    ),
    _model(
        "qwen2-5-vl-3b-instruct", "Qwen2.5-VL-3B-Instruct", LITE,
        "Smallest Qwen2.5-VL open model at release (January 2025).",
        date(2025, 1, 26), 32_768, VISION, C_VL_3B,
        _free_trial(MS_2025_04, "the June 2025 Model Studio page lists $0.21 input / $0.63 output per 1M tokens."),
        api_id="qwen2.5-vl-3b-instruct",
    ),
    _model(
        "qwen2-5-vl-7b-instruct", "Qwen2.5-VL-7B-Instruct", LITE,
        "Small Qwen2.5-VL open model at release (January 2025).",
        date(2025, 1, 26), 32_768, VISION, C_VL_7B,
        _free_trial(MS_2025_04, "the June 2025 Model Studio page lists $0.35 input / $1.05 output per 1M tokens."),
        api_id="qwen2.5-vl-7b-instruct",
    ),
    _model(
        "qwen2-5-vl-72b-instruct", "Qwen2.5-VL-72B-Instruct", MID,
        "Largest open-weight size of Qwen's Qwen2.5-VL line at release (January 2025); mid-range, with the API Max tier above it.",
        date(2025, 1, 26), 32_768, VISION, C_VL_72B,
        _free_trial(MS_2025_04, "the June 2025 Model Studio page lists $2.8 input / $8.4 output per 1M tokens."),
        api_id="qwen2.5-vl-72b-instruct",
    ),
    _api(
        "qwen-vl-plus-2025-01-25", "Qwen-VL-Plus (qwen-vl-plus-2025-01-25)", MID,
        "Qwen-VL-Plus tier at release (January 2025), below Qwen-VL-Max; the page describes it as a Qwen2.5-VL series snapshot "
        "with a 128,000 context window.",
        date(2025, 1, 25), 131_072, TEXT_IMAGE, MS_2025_06,
        _with_note(reported_pricing(MS_2025_06, 0.21, None, 0.63), "Earliest archived page that lists this snapshot (June 2025); price shared with the qwen-vl-plus row."),
    ),
    # ---- March 2025
    _api(
        "qwq-plus", "QwQ-Plus (qwq-plus)", MID,
        "Qwen's commercial reasoning model at release (March 2025), priced between Qwen-Plus and Qwen-Max; listed with no dated snapshot.",
        date(2025, 3, 5), 131_072, TEXT, MS_2025_04,
        _with_note(reported_pricing(MS_2025_04, 0.8, None, 2.4), f"Earliest archived Model Studio page (April 2025). {PER_1K_NOTE}"),
    ),
    _model(
        "qwq-32b", "QwQ-32B", LITE,
        "Smaller open-weight size at release (March 2025); lite, below the largest open Qwen2.5 model (72B class). Open 32B reasoning model, below the QwQ-Plus API model.",
        date(2025, 3, 6), 131_072, TEXT, C_QWQ, _weights_only(C_QWQ),
    ),
    _model(
        "qwen2-5-vl-32b-instruct", "Qwen2.5-VL-32B-Instruct", LITE,
        "Smaller open-weight size at release (March 2025); lite, below the largest open Qwen2.5-VL model (Qwen2.5-VL-72B-Instruct).",
        date(2025, 3, 24), 32_768, VISION, C_VL_32B,
        _free_trial(MS_2025_04, "the June 2025 Model Studio page lists $1.4 input / $4.2 output per 1M tokens."),
        api_id="qwen2.5-vl-32b-instruct",
    ),
    _api(
        "qvq-max-2025-03-25", "QVQ-Max (qvq-max-2025-03-25)", FRONTIER,
        "Max tier of the QVQ visual-reasoning line at release (March 2025); the qvq-max alias pointed at this snapshot.",
        date(2025, 3, 26), 122_880, TEXT_IMAGE, MS_2025_04,
        _free_trial(MS_2025_04, "no per-token price was published on the April 2025 page."),
    ),
    _model(
        "qwen2-5-omni-7b", "Qwen2.5-Omni-7B", LITE,
        "Qwen's first end-to-end omni model at release (March 2025), a 7B open model.",
        date(2025, 3, 27), 32_768, OMNI_IN, MS_2025_04,
        not_reported_pricing(MS_2025_04, "April 2025 page lists only a 1M-token free quota for qwen2.5-omni-7b, with no per-token price."),
        api_id="qwen2.5-omni-7b", outputs=TEXT_AUDIO,
    ),
    # ---- April 2025
    _api(
        "qwen-vl-max-2025-04-08", "Qwen-VL-Max (qwen-vl-max-2025-04-08)", FRONTIER,
        "Qwen-VL-Max, the most capable Qwen-VL API tier at release (April 2025); the page describes it as a Qwen2.5-VL series snapshot "
        "with a 128,000 context window; the qwen-vl-max alias pointed at it.",
        date(2025, 4, 8), 131_072, TEXT_IMAGE, MS_2025_06,
        _with_note(reported_pricing(MS_2025_06, 0.8, None, 3.2), "Earliest archived page that lists this snapshot (June 2025); price shared with the qwen-vl-max row."),
    ),
    _api(
        "qwen-plus-2025-04-28", "Qwen-Plus (qwen-plus-2025-04-28)", MID,
        "Qwen-Plus balanced tier at release (April 2025), the first Qwen3-series Plus snapshot with thinking and non-thinking modes.",
        date(2025, 4, 29), 131_072, TEXT, MS_2025_05,
        _modes(MS_2025_05, 0.4, 1.2, 8.0, "May 2025 page; by August 2025 the thinking output price was $4 per 1M tokens."),
    ),
    _api(
        "qwen-turbo-2025-04-28", "Qwen-Turbo (qwen-turbo-2025-04-28)", LITE,
        "Qwen-Turbo fast, low-cost tier at release (April 2025), a Qwen3-series snapshot; 1,000,000-token context in non-thinking "
        "mode, 131,072 in thinking mode.",
        date(2025, 4, 28), 1_000_000, TEXT, MS_2025_05,
        _modes(MS_2025_05, 0.05, 0.2, 1.0, "May 2025 page (snapshot date from the model id)."),
    ),
    _model(
        "qwen2-5-omni-3b", "Qwen2.5-Omni-3B", LITE,
        "Smaller Qwen2.5-Omni open model at release (April 2025); QwenLM/Qwen2.5-Omni news dates it 2025-04-30.",
        date(2025, 4, 30), None, OMNI_IN, C_OMNI_3B, _weights_only(C_OMNI_3B), outputs=TEXT_AUDIO,
    ),
)


def _qwen3(size: str, model_id: str, tier: ModelTier, reason: str, context: int, pricing: ModelPricing | None, api_id: str | None) -> ModelRecord:
    card = _q3card(size)
    return _model(
        model_id, f"Qwen3-{size}", tier, reason, date(2025, 4, 29), context, TEXT, card,
        pricing or _weights_only(card), api_id=api_id,
    )


Q3_API_NOTE = "Model Studio added the open Qwen3 API models on 2025-05-12; June 2025 is the earliest archived page with their prices."
Q3_SMALL_NOTE = (
    "June 2025 page lists output at $0.42 (non-thinking) / $1.26 (thinking) per 1M tokens; the input-price cell is merged "
    "across the qwen3-4b, qwen3-1.7b and qwen3-0.6b rows, so no input price is recorded."
)

MODELS_QWEN3: tuple[ModelRecord, ...] = (
    _qwen3("235B-A22B", "qwen3-235b-a22b", MID, "Largest open-weight size of Qwen's Qwen3 family at release (April 2025); mid-range, with the API Max tier above it.", 32_768,
           _modes(MS_2025_06, 0.7, 2.8, 8.4, Q3_API_NOTE), "qwen3-235b-a22b"),
    _qwen3("32B", "qwen3-32b", LITE, "Smaller open-weight size at release (April 2025); lite, below the largest open Qwen3 model (Qwen3-235B-A22B). Largest dense Qwen3 model.", 32_768,
           _modes(MS_2025_06, 0.7, 2.8, 8.4, Q3_API_NOTE), "qwen3-32b"),
    _qwen3("30B-A3B", "qwen3-30b-a3b", LITE, "Smaller open-weight size at release (April 2025); lite, below the largest open Qwen3 model (Qwen3-235B-A22B). Small MoE model.", 32_768,
           _modes(MS_2025_06, 0.2, 0.8, 2.4, Q3_API_NOTE), "qwen3-30b-a3b"),
    _qwen3("14B", "qwen3-14b", LITE, "Smaller open-weight size at release (April 2025); lite, below the largest open Qwen3 model (Qwen3-235B-A22B). Mid-size dense model.", 32_768,
           _modes(MS_2025_06, 0.35, 1.4, 4.2, Q3_API_NOTE), "qwen3-14b"),
    _qwen3("8B", "qwen3-8b", LITE, "Small dense Qwen3 model at release (April 2025).", 32_768,
           _modes(MS_2025_06, 0.18, 0.7, 2.1, Q3_API_NOTE), "qwen3-8b"),
    _qwen3("4B", "qwen3-4b", LITE, "Small dense Qwen3 model at release (April 2025).", 32_768,
           _modes(MS_2025_06, 0.11, 0.42, 1.26, Q3_API_NOTE), "qwen3-4b"),
    _qwen3("1.7B", "qwen3-1-7b", LITE, "Edge-size dense Qwen3 model at release (April 2025).", 32_768,
           not_reported_pricing(MS_2025_06, Q3_SMALL_NOTE), "qwen3-1.7b"),
    _qwen3("0.6B", "qwen3-0-6b", LITE, "Smallest Qwen3 model at release (April 2025).", 32_768,
           not_reported_pricing(MS_2025_06, Q3_SMALL_NOTE), "qwen3-0.6b"),
    _qwen3("30B-A3B-Base", "qwen3-30b-a3b-base", LITE, "Smaller open-weight size at release (April 2025); lite, below the largest open Qwen3 model (Qwen3-235B-A22B). Pre-trained base of the small MoE model.", 32_768, None, None),
    _qwen3("14B-Base", "qwen3-14b-base", LITE, "Smaller open-weight size at release (April 2025); lite, below the largest open Qwen3 model (Qwen3-235B-A22B). Pre-trained base of the 14B dense model.", 32_768, None, None),
    _qwen3("8B-Base", "qwen3-8b-base", LITE, "Pre-trained base of the 8B dense Qwen3 model at release (April 2025).", 32_768, None, None),
    _qwen3("4B-Base", "qwen3-4b-base", LITE, "Pre-trained base of the 4B dense Qwen3 model at release (April 2025).", 32_768, None, None),
    _qwen3("1.7B-Base", "qwen3-1-7b-base", LITE, "Pre-trained base of the 1.7B dense Qwen3 model at release (April 2025).", 32_768, None, None),
    _qwen3("0.6B-Base", "qwen3-0-6b-base", LITE, "Pre-trained base of the smallest Qwen3 model at release (April 2025).", 32_768, None, None),
)

C_Q3_235B_I2507 = _card("Qwen3-235B-A22B-Instruct-2507")
C_Q3_235B_T2507 = _card("Qwen3-235B-A22B-Thinking-2507")
C_Q3_30B_I2507 = _card("Qwen3-30B-A3B-Instruct-2507")
C_Q3_30B_T2507 = _card("Qwen3-30B-A3B-Thinking-2507")
C_Q3_4B_I2507 = _card("Qwen3-4B-Instruct-2507")
C_Q3_4B_T2507 = _card("Qwen3-4B-Thinking-2507")
C_CODER_480B = _card("Qwen3-Coder-480B-A35B-Instruct")
C_CODER_30B = _card("Qwen3-Coder-30B-A3B-Instruct")
C_NEXT_I = _card("Qwen3-Next-80B-A3B-Instruct")
C_NEXT_T = _card("Qwen3-Next-80B-A3B-Thinking")
C_OMNI3_I = _card("Qwen3-Omni-30B-A3B-Instruct")
C_OMNI3_T = _card("Qwen3-Omni-30B-A3B-Thinking")

CODER_PLUS_TIERS = (("0-32K", 1.0, 5.0), ("32K-128K", 1.8, 9.0), ("128K-256K", 3.0, 15.0), ("256K-1M", 6.0, 60.0))
MAX3_TIERS = (("0-32K", 1.2, 6.0), ("32K-128K", 2.4, 12.0), ("128K-252K", 3.0, 15.0))
VL_PLUS_TIERS = (("0-32K", 0.2, 1.6), ("32K-128K", 0.3, 2.4), ("128K-256K", 0.6, 4.8))
ROWSPAN_NOTE = "Input-price cell is merged with the paired thinking/instruct row of the same table."
TEXT_ONLY_COND = "International price per 1M tokens for text input and text output when input contains only text"

MODELS_2025_H2: tuple[ModelRecord, ...] = (
    _api(
        "qwen-omni-turbo-2025-03-26", "Qwen-Omni-Turbo (qwen-omni-turbo-2025-03-26)", LITE,
        "Qwen-Omni-Turbo, the low-cost Qwen2.5-based omni API model at release in the International region (July 2025); "
        "the qwen-omni-turbo alias pointed at this snapshot.",
        date(2025, 7, 18), 32_768, OMNI_IN, MS_2025_07,
        _with_note(
            reported_pricing(MS_2025_07, 0.07, None, 0.27, TEXT_ONLY_COND),
            "July 2025 page; other items: audio input $4.44, image/video input $0.21, text output with image/audio/video input $0.63, "
            "audio output $8.89 per 1M tokens.",
        ),
        outputs=TEXT_AUDIO,
    ),
    _model(
        "qwen3-235b-a22b-instruct-2507", "Qwen3-235B-A22B-Instruct-2507", MID,
        "Largest open-weight size of Qwen's Qwen3-2507 update (non-thinking) at release (July 2025); mid-range, with the API Max tier above it. QwenLM/Qwen3 news dates it 2025-07-21.",
        date(2025, 7, 21), 262_144, TEXT, C_Q3_235B_I2507,
        _with_note(reported_pricing(MS_2025_07, 0.7, None, 2.8), "July 2025 page; the API context window was 131,072 tokens."),
        api_id="qwen3-235b-a22b-instruct-2507",
    ),
    _model(
        "qwen3-coder-480b-a35b-instruct", "Qwen3-Coder-480B-A35B-Instruct", MID,
        "Largest open-weight size of Qwen's Qwen3-Coder line at release (July 2025); mid-range, with the API Max tier above it.",
        date(2025, 7, 22), 262_144, TEXT, C_CODER_480B,
        _tiers(MS_2025_07, ("0-32K", 1.5, 7.5), ("32K-128K", 2.7, 13.5), ("128K-200K", 4.5, 22.5), note="July 2025 page."),
        api_id="qwen3-coder-480b-a35b-instruct",
    ),
    _api(
        "qwen3-coder-plus-2025-07-22", "Qwen3-Coder-Plus (qwen3-coder-plus-2025-07-22)", MID,
        "Plus tier of the Qwen3-Coder API line at release (July 2025); the qwen3-coder-plus alias pointed at this snapshot.",
        date(2025, 7, 23), 1_048_576, TEXT, MS_2025_07,
        _tiers(MS_2025_07, *CODER_PLUS_TIERS, note="July 2025 page; a limited-time discount on the qwen3-coder-plus alias started 2025-07-24."),
    ),
    _api(
        "qwen-plus-2025-07-14", "Qwen-Plus (qwen-plus-2025-07-14)", MID,
        "Qwen-Plus balanced tier at release (July 2025), a Qwen3-series snapshot.",
        date(2025, 7, 23), 131_072, TEXT, MS_2025_07,
        _modes(MS_2025_07, 0.4, 1.2, 4.0, "July 2025 page."),
    ),
    _model(
        "qwen3-235b-a22b-thinking-2507", "Qwen3-235B-A22B-Thinking-2507", MID,
        "Largest open-weight size of Qwen's Qwen3-2507 update (thinking) at release (July 2025); mid-range, with the API Max tier above it. QwenLM/Qwen3 news dates it 2025-07-25.",
        date(2025, 7, 25), 262_144, TEXT, C_Q3_235B_T2507,
        _with_note(reported_pricing(MS_2025_08, 0.7, None, 8.4), "August 2025 page; the API context window was 131,072 tokens."),
        api_id="qwen3-235b-a22b-thinking-2507",
    ),
    _api(
        "qwen-plus-2025-07-28", "Qwen-Plus (qwen-plus-2025-07-28)", MID,
        "Qwen-Plus balanced tier at release (July 2025), the first 1M-context Qwen3 Plus snapshot.",
        date(2025, 7, 29), 1_000_000, TEXT, MS_2025_08, _with_note(_plus_tiers(MS_2025_08), "August 2025 page."),
    ),
    _api(
        "qwen3-coder-flash-2025-07-28", "Qwen3-Coder-Flash (qwen3-coder-flash-2025-07-28)", LITE,
        "Flash (low-cost) tier of the Qwen3-Coder API line at release (July 2025).",
        date(2025, 7, 29), None, TEXT, STUDIO_LOG,
        not_reported_pricing(MS_2025_08, "The August 2025 tiered price table for this snapshot could not be read unambiguously from the archived page."),
    ),
    _model(
        "qwen3-30b-a3b-instruct-2507", "Qwen3-30B-A3B-Instruct-2507", LITE,
        "Smaller open-weight size at release (July 2025); lite, below the largest open Qwen3-2507 model (Qwen3-235B-A22B-Instruct-2507). QwenLM/Qwen3 news dates it 2025-07-30.",
        date(2025, 7, 30), 262_144, TEXT, C_Q3_30B_I2507,
        _with_note(reported_pricing(MS_2025_08, 0.2, None, 0.8), f"August 2025 page. {ROWSPAN_NOTE}"),
        api_id="qwen3-30b-a3b-instruct-2507",
    ),
    _model(
        "qwen3-30b-a3b-thinking-2507", "Qwen3-30B-A3B-Thinking-2507", LITE,
        "Smaller open-weight size at release (July 2025); lite, below the largest open Qwen3-2507 model (Qwen3-235B-A22B-Thinking-2507). QwenLM/Qwen3 news dates it 2025-07-31.",
        date(2025, 7, 31), 262_144, TEXT, C_Q3_30B_T2507,
        _with_note(reported_pricing(MS_2025_08, 0.2, None, 2.4), "August 2025 page."),
        api_id="qwen3-30b-a3b-thinking-2507",
    ),
    _model(
        "qwen3-coder-30b-a3b-instruct", "Qwen3-Coder-30B-A3B-Instruct", LITE,
        "Smaller open-weight size at release (July 2025); lite, below the largest open Qwen3-Coder model (Qwen3-Coder-480B-A35B-Instruct). The Model Studio log dates its API 2025-07-31.",
        date(2025, 7, 31), 262_144, TEXT, C_CODER_30B,
        _tiers(MS_2025_08, ("0-32K", 0.45, 2.25), ("32K-128K", 0.75, 3.75), ("128K-200K", 1.2, 6.0), note="August 2025 page."),
        api_id="qwen3-coder-30b-a3b-instruct",
    ),
    _api(
        "qwen-flash-2025-07-28", "Qwen-Flash (qwen-flash-2025-07-28)", LITE,
        "Qwen-Flash, the fast low-cost tier that replaced Qwen-Turbo, at release (August 2025).",
        date(2025, 8, 1), 1_000_000, TEXT, MS_2025_09,
        _tiers(MS_2025_09, ("0-256K", 0.05, 0.4), ("256K-1M", 0.25, 2.0), note="September 2025 page; no earlier archived page listed the model."),
    ),
    _model(
        "qwen3-4b-instruct-2507", "Qwen3-4B-Instruct-2507", LITE,
        "Non-thinking 4B update at release (August 2025), the final Qwen3-2507 open release; QwenLM/Qwen3 news dates it 2025-08-06.",
        date(2025, 8, 6), 262_144, TEXT, C_Q3_4B_I2507, _weights_only(C_Q3_4B_I2507),
    ),
    _model(
        "qwen3-4b-thinking-2507", "Qwen3-4B-Thinking-2507", LITE,
        "Thinking 4B update at release (August 2025), the final Qwen3-2507 open release; QwenLM/Qwen3 news dates it 2025-08-06.",
        date(2025, 8, 6), 262_144, TEXT, C_Q3_4B_T2507, _weights_only(C_Q3_4B_T2507),
    ),
    # ---- September 2025
    _api(
        "qwen3-max-preview", "Qwen3-Max-Preview", FRONTIER,
        "Preview of the Qwen3 Max flagship at release (September 2025).",
        date(2025, 9, 5), 262_144, TEXT, MS_2025_09, _tiers(MS_2025_09, *MAX3_TIERS, note="September 2025 page."),
    ),
    _model(
        "qwen3-next-80b-a3b-instruct", "Qwen3-Next-80B-A3B-Instruct", LITE,
        "Smaller open-weight size at release (September 2025); lite, below the largest open Qwen3 model (Qwen3-235B-A22B-Instruct/Thinking-2507). First Qwen3-Next hybrid-attention MoE model, non-thinking.",
        date(2025, 9, 11), 262_144, TEXT, C_NEXT_I,
        _with_note(reported_pricing(MS_2025_10, 0.5, None, 2.0), f"October 2025 page. {ROWSPAN_NOTE}"),
        api_id="qwen3-next-80b-a3b-instruct",
    ),
    _model(
        "qwen3-next-80b-a3b-thinking", "Qwen3-Next-80B-A3B-Thinking", LITE,
        "Smaller open-weight size at release (September 2025); lite, below the largest open Qwen3 model (Qwen3-235B-A22B-Instruct/Thinking-2507). First Qwen3-Next hybrid-attention MoE model, thinking.",
        date(2025, 9, 11), 262_144, TEXT, C_NEXT_T,
        _with_note(reported_pricing(MS_2025_10, 0.5, None, 6.0), "October 2025 page."),
        api_id="qwen3-next-80b-a3b-thinking",
    ),
    _api(
        "qwen-plus-2025-09-11", "Qwen-Plus (qwen-plus-2025-09-11)", MID,
        "Qwen-Plus balanced tier at release (September 2025), a Qwen3-series snapshot.",
        date(2025, 9, 11), 1_000_000, TEXT, MS_2025_10, _with_note(_plus_tiers(MS_2025_10), "October 2025 page."),
    ),
    _api(
        "qwen3-omni-flash-2025-09-15", "Qwen3-Omni-Flash (qwen3-omni-flash-2025-09-15)", LITE,
        "Flash tier of the Qwen3-Omni API line at release (September 2025).",
        date(2025, 9, 17), 65_536, OMNI_IN, MS_2025_10,
        _with_note(
            reported_pricing(MS_2025_10, 0.43, None, 1.66, TEXT_ONLY_COND),
            "October 2025 page; other items: audio input $3.81, image/video input $0.78, text output with image or audio input $3.96, "
            "audio output $15.11 per 1M tokens.",
        ),
        outputs=TEXT_AUDIO,
    ),
    _model(
        "qwen3-omni-30b-a3b-instruct", "Qwen3-Omni-30B-A3B-Instruct", LITE,
        "Smaller open-weight size at release (September 2025); lite, below the largest open Qwen3 model (Qwen3-235B-A22B-Instruct/Thinking-2507). Omni model with thinker and talker; QwenLM/Qwen3-Omni news dates it 2025-09-22.",
        date(2025, 9, 22), None, OMNI_IN, C_OMNI3_I, _weights_only(C_OMNI3_I), outputs=TEXT_AUDIO,
    ),
    _model(
        "qwen3-omni-30b-a3b-thinking", "Qwen3-Omni-30B-A3B-Thinking", LITE,
        "Smaller open-weight size at release (September 2025); lite, below the largest open Qwen3 model (Qwen3-235B-A22B-Instruct/Thinking-2507). Thinking (text-output) variant of Qwen3-Omni.",
        date(2025, 9, 22), None, OMNI_IN, C_OMNI3_T, _weights_only(C_OMNI3_T),
    ),
    _api(
        "qwen3-coder-plus-2025-09-23", "Qwen3-Coder-Plus (qwen3-coder-plus-2025-09-23)", MID,
        "Plus tier of the Qwen3-Coder API line at release (September 2025).",
        date(2025, 9, 23), 1_000_000, TEXT, MS_2025_10, _tiers(MS_2025_10, *CODER_PLUS_TIERS, note="October 2025 page."),
    ),
    _api(
        "qwen3-vl-plus-2025-09-23", "Qwen3-VL-Plus (qwen3-vl-plus-2025-09-23)", MID,
        "Plus tier of the Qwen3-VL API line at release (September 2025).",
        date(2025, 9, 23), 262_144, TEXT_IMAGE, MS_2025_10,
        _tiers(MS_2025_10, *VL_PLUS_TIERS, note="October 2025 page; same price in thinking and non-thinking modes."),
    ),
    _model(
        "qwen3-vl-235b-a22b-instruct", "Qwen3-VL-235B-A22B-Instruct", MID,
        "Largest open-weight size of Qwen's Qwen3-VL line (non-thinking) at release (September 2025); mid-range, with the API Max tier above it.",
        date(2025, 9, 23), 262_144, VISION, _card("Qwen3-VL-235B-A22B-Instruct"),
        _with_note(reported_pricing(MS_2025_10, 0.7, None, 2.8), f"October 2025 page; API context 131,072 tokens. {ROWSPAN_NOTE}"),
        api_id="qwen3-vl-235b-a22b-instruct",
    ),
    _model(
        "qwen3-vl-235b-a22b-thinking", "Qwen3-VL-235B-A22B-Thinking", MID,
        "Largest open-weight size of Qwen's Qwen3-VL line (thinking) at release (September 2025); mid-range, with the API Max tier above it.",
        date(2025, 9, 23), 262_144, VISION, _card("Qwen3-VL-235B-A22B-Thinking"),
        _with_note(reported_pricing(MS_2025_10, 0.7, None, 8.4), "October 2025 page; API context 131,072 tokens."),
        api_id="qwen3-vl-235b-a22b-thinking",
    ),
    _api(
        "qwen3-max-2025-09-23", "Qwen3-Max (qwen3-max-2025-09-23)", FRONTIER,
        "Qwen3-Max flagship at release (September 2025); the qwen3-max alias pointed at this snapshot.",
        date(2025, 9, 24), 262_144, TEXT, MS_2025_10, _tiers(MS_2025_10, *MAX3_TIERS, note="October 2025 page."),
    ),
    # ---- October 2025
    _model(
        "qwen3-vl-30b-a3b-instruct", "Qwen3-VL-30B-A3B-Instruct", LITE,
        "Smaller open-weight size at release (October 2025); lite, below the largest open Qwen3-VL model (Qwen3-VL-235B-A22B). Non-thinking; QwenLM/Qwen3-VL news dates it 2025-10-04.",
        date(2025, 10, 4), 262_144, VISION, _card("Qwen3-VL-30B-A3B-Instruct"),
        _with_note(reported_pricing(MS_2025_11, 0.2, None, 0.8), f"November 2025 page. {ROWSPAN_NOTE}"),
        api_id="qwen3-vl-30b-a3b-instruct",
    ),
    _model(
        "qwen3-vl-30b-a3b-thinking", "Qwen3-VL-30B-A3B-Thinking", LITE,
        "Smaller open-weight size at release (October 2025); lite, below the largest open Qwen3-VL model (Qwen3-VL-235B-A22B). Thinking.",
        date(2025, 10, 4), 262_144, VISION, _card("Qwen3-VL-30B-A3B-Thinking"),
        _with_note(reported_pricing(MS_2025_11, 0.2, None, 2.4), "November 2025 page."),
        api_id="qwen3-vl-30b-a3b-thinking",
    ),
    _api(
        "qwen3-vl-flash-2025-10-15", "Qwen3-VL-Flash (qwen3-vl-flash-2025-10-15)", LITE,
        "Flash tier of the Qwen3-VL API line at release (October 2025).",
        date(2025, 10, 15), 262_144, TEXT_IMAGE, MS_2025_11,
        _tiers(MS_2025_11, ("0-32K", 0.05, 0.4), ("32K-128K", 0.075, 0.6), ("128K-256K", 0.12, 0.96), note="November 2025 page."),
    ),
    _model(
        "qwen3-vl-8b-instruct", "Qwen3-VL-8B-Instruct", LITE,
        "Small dense Qwen3-VL model at release (October 2025), non-thinking; QwenLM/Qwen3-VL news dates it 2025-10-15.",
        date(2025, 10, 15), 262_144, VISION, _card("Qwen3-VL-8B-Instruct"),
        _with_note(reported_pricing(MS_2025_11, 0.18, None, 0.7), f"November 2025 page. {ROWSPAN_NOTE}"),
        api_id="qwen3-vl-8b-instruct",
    ),
    _model(
        "qwen3-vl-8b-thinking", "Qwen3-VL-8B-Thinking", LITE,
        "Small dense Qwen3-VL model at release (October 2025), thinking.",
        date(2025, 10, 15), 262_144, VISION, _card("Qwen3-VL-8B-Thinking"),
        _with_note(reported_pricing(MS_2025_11, 0.18, None, 2.1), "November 2025 page."),
        api_id="qwen3-vl-8b-thinking",
    ),
    _model(
        "qwen3-vl-4b-instruct", "Qwen3-VL-4B-Instruct", LITE,
        "Edge-size Qwen3-VL model at release (October 2025), non-thinking.",
        date(2025, 10, 15), 262_144, VISION, _card("Qwen3-VL-4B-Instruct"), _weights_only(_card("Qwen3-VL-4B-Instruct")),
    ),
    _model(
        "qwen3-vl-4b-thinking", "Qwen3-VL-4B-Thinking", LITE,
        "Edge-size Qwen3-VL model at release (October 2025), thinking.",
        date(2025, 10, 15), 262_144, VISION, _card("Qwen3-VL-4B-Thinking"), _weights_only(_card("Qwen3-VL-4B-Thinking")),
    ),
    _model(
        "qwen3-vl-32b-instruct", "Qwen3-VL-32B-Instruct", LITE,
        "Smaller open-weight size at release (October 2025); lite, below the largest open Qwen3-VL model (Qwen3-VL-235B-A22B). Largest dense Qwen3-VL model, non-thinking; QwenLM/Qwen3-VL news dates it 2025-10-21.",
        date(2025, 10, 21), 262_144, VISION, _card("Qwen3-VL-32B-Instruct"),
        _with_note(reported_pricing(MS_2025_11, 0.7, None, 2.8), f"November 2025 page. {ROWSPAN_NOTE}"),
        api_id="qwen3-vl-32b-instruct",
    ),
    _model(
        "qwen3-vl-32b-thinking", "Qwen3-VL-32B-Thinking", LITE,
        "Smaller open-weight size at release (October 2025); lite, below the largest open Qwen3-VL model (Qwen3-VL-235B-A22B). Largest dense Qwen3-VL model, thinking.",
        date(2025, 10, 21), 262_144, VISION, _card("Qwen3-VL-32B-Thinking"),
        _with_note(reported_pricing(MS_2025_11, 0.7, None, 8.4), "November 2025 page."),
        api_id="qwen3-vl-32b-thinking",
    ),
    _model(
        "qwen3-vl-2b-instruct", "Qwen3-VL-2B-Instruct", LITE,
        "Smallest Qwen3-VL model at release (October 2025), non-thinking.",
        date(2025, 10, 21), 262_144, VISION, _card("Qwen3-VL-2B-Instruct"), _weights_only(_card("Qwen3-VL-2B-Instruct")),
    ),
    _model(
        "qwen3-vl-2b-thinking", "Qwen3-VL-2B-Thinking", LITE,
        "Smallest Qwen3-VL model at release (October 2025), thinking.",
        date(2025, 10, 21), 262_144, VISION, _card("Qwen3-VL-2B-Thinking"), _weights_only(_card("Qwen3-VL-2B-Thinking")),
    ),
    # ---- December 2025
    _api(
        "qwen-plus-2025-12-01", "Qwen-Plus (qwen-plus-2025-12-01)", MID,
        "Qwen-Plus balanced tier at release (December 2025), a Qwen3-series snapshot.",
        date(2025, 12, 1), 1_000_000, TEXT, MS_2026_01, _with_note(_plus_tiers(MS_2026_01), "January 2026 page."),
    ),
    _api(
        "qwen3-omni-flash-2025-12-01", "Qwen3-Omni-Flash (qwen3-omni-flash-2025-12-01)", LITE,
        "Flash tier of the Qwen3-Omni API line at release (December 2025); the qwen3-omni-flash alias pointed at this snapshot.",
        date(2025, 12, 4), 65_536, OMNI_IN, MS_2026_01,
        _with_note(
            reported_pricing(MS_2026_01, 0.43, None, 1.66, TEXT_ONLY_COND),
            "January 2026 page; other items: audio input $3.81, image/video input $0.78, text output with image, video or audio input $3.06, "
            "audio output $15.11 per 1M tokens.",
        ),
        outputs=TEXT_AUDIO,
    ),
    _api(
        "qwen3-vl-plus-2025-12-19", "Qwen3-VL-Plus (qwen3-vl-plus-2025-12-19)", MID,
        "Plus tier of the Qwen3-VL API line at release (December 2025).",
        date(2025, 12, 18), 262_144, TEXT_IMAGE, MS_2026_01,
        _tiers(MS_2026_01, *VL_PLUS_TIERS, note="January 2026 page; same price in thinking and non-thinking modes."),
    ),
)


# ---------------------------------------------------------------------------
# 2026 releases
PRICE_2026_02 = _archived("20260210034228", "model-pricing", "Model Studio model pricing", date(2026, 2, 10))
PRICE_2026_03 = _archived("20260301130655", "model-pricing", "Model Studio model pricing", date(2026, 3, 1))
PRICE_2026_04 = _archived("20260402181911", "model-pricing", "Model Studio model pricing", date(2026, 4, 2))
PRICE_2026_07 = _archived("20260711091745", "model-pricing", "Model Studio model pricing", date(2026, 7, 11))
MS_2026_02 = _archived("20260203144306", "models", "Model Studio models", date(2026, 2, 3))
MS_2026_03 = _archived("20260304021333", "models", "Model Studio models", date(2026, 3, 4))
MS_2026_04 = _archived("20260415072213", "models", "Model Studio models", date(2026, 4, 15))

C_Q35_397B = _card("Qwen3.5-397B-A17B")
C_Q35_122B = _card("Qwen3.5-122B-A10B")
C_Q35_27B = _card("Qwen3.5-27B")
C_Q35_35B = _card("Qwen3.5-35B-A3B")
C_Q35_9B = _card("Qwen3.5-9B")
C_Q35_4B = _card("Qwen3.5-4B")
C_Q35_2B = _card("Qwen3.5-2B")
C_Q35_08B = _card("Qwen3.5-0.8B")
C_Q36_35B = _card("Qwen3.6-35B-A3B")
C_Q36_27B = _card("Qwen3.6-27B")
C_Q38_24T = _card("Qwen3.8-2.4T-A95B")
C_CODER_NEXT = _card("Qwen3-Coder-Next")

SAME_MODES = "same output price in thinking and non-thinking modes"
LATE_LISTING = (
    "July 2026 capture is the earliest archived pricing page that lists this model "
    "(the May and June 2026 captures still show the page last updated Apr 01, 2026)."
)


def _open_api(page: SourceReference, inp: float, out: float, limit: str, note: str) -> ModelPricing:
    return _with_note(
        reported_pricing(page, inp, None, out, condition=f"International price per 1M tokens, input up to {limit}; {SAME_MODES}"),
        note,
    )


def _q35_small(size: str, model_id: str, released: date, base: bool) -> ModelRecord:
    repo = f"Qwen3.5-{size}{'-Base' if base else ''}"
    card = _card(repo)
    kind = "pre-trained base" if base else "post-trained model"
    return _model(
        model_id, repo, LITE,
        f"Small Qwen3.5 {kind} at release (March 2026); QwenLM/Qwen3.8 news dates the small Qwen3.5 models 2026-03-02.",
        released, 262_144, VISION, card, _weights_only(card),
    )


MODELS_2026: tuple[ModelRecord, ...] = (
    _api(
        "qwen3-vl-flash-2026-01-22", "Qwen3-VL-Flash (qwen3-vl-flash-2026-01-22)", LITE,
        "Flash tier of the Qwen3-VL API line at release (January 2026).",
        date(2026, 1, 22), 262_144, TEXT_IMAGE, MS_2026_02,
        _tiers(PRICE_2026_02, ("0-32K", 0.05, 0.4), ("32K-128K", 0.075, 0.6), ("128K-256K", 0.12, 0.96),
               note="February 2026 page; same price in thinking and non-thinking modes."),
    ),
    _api(
        "qwen3-max-2026-01-23", "Qwen3-Max (qwen3-max-2026-01-23)", FRONTIER,
        "Flagship Qwen3-Max snapshot at release (January 2026); the models page calls it Qwen3-Max-Thinking.",
        date(2026, 1, 23), 262_144, TEXT, MS_2026_02,
        _tiers(PRICE_2026_02, *MAX3_TIERS, note="February 2026 page; same price in thinking and non-thinking modes."),
    ),
    _api(
        "qwen3-5-plus-2026-02-15", "Qwen3.5-Plus (qwen3.5-plus-2026-02-15)", MID,
        "Plus tier of the Qwen3.5 API line at release (February 2026); the Qwen3.5-397B-A17B card names it the hosted version.",
        date(2026, 2, 15), 1_000_000, VISION, MS_2026_03,
        _tiers(PRICE_2026_03, ("0-256K", 0.4, 2.4), ("256K-1M", 0.5, 3.0), note=f"March 2026 page; {SAME_MODES}."),
        api_id="qwen3.5-plus-2026-02-15",
    ),
    _model(
        "qwen3-5-397b-a17b", "Qwen3.5-397B-A17B", MID,
        "Largest open-weight size of Qwen's Qwen3.5 line at release (February 2026); mid-range, with the API Max tier above it. API listed 2026-02-15, QwenLM/Qwen3.8 news dates the weights 2026-02-16.",
        date(2026, 2, 15), 262_144, VISION, C_Q35_397B,
        _open_api(PRICE_2026_03, 0.6, 3.6, "256K", "March 2026 page."), api_id="qwen3.5-397b-a17b",
    ),
    _model(
        "qwen3-coder-next", "Qwen3-Coder-Next", LITE,
        "Smaller open-weight size at release (February 2026); lite, below the largest open Qwen3.5-era model (Qwen3.5-397B-A17B). Hybrid MoE coding model (80B total, 3B active); dated by its Model Studio listing.",
        date(2026, 2, 20), 262_144, TEXT, C_CODER_NEXT,
        _tiers(PRICE_2026_03, ("0-32K", 0.3, 1.5), ("32K-128K", 0.5, 2.5), ("128K-256K", 0.8, 4.0), note="March 2026 page."),
        api_id="qwen3-coder-next",
    ),
    _model(
        "qwen3-coder-next-base", "Qwen3-Coder-Next-Base", LITE,
        "Smaller open-weight size at release (February 2026); lite, below the largest open Qwen3.5-era model (Qwen3.5-397B-A17B). Pre-trained base of Qwen3-Coder-Next.",
        date(2026, 2, 20), 262_144, TEXT, _card("Qwen3-Coder-Next-Base"), _weights_only(_card("Qwen3-Coder-Next-Base")),
    ),
    _api(
        "qwen3-5-flash-2026-02-23", "Qwen3.5-Flash (qwen3.5-flash-2026-02-23)", LITE,
        "Flash tier of the Qwen3.5 API line at release (February 2026); the Qwen3.5-35B-A3B card names it the hosted version.",
        date(2026, 2, 23), 1_000_000, VISION, MS_2026_03,
        _with_note(reported_pricing(PRICE_2026_03, 0.1, None, 0.4, condition="International price per 1M tokens, input up to 1M"), "March 2026 page."),
        api_id="qwen3.5-flash-2026-02-23",
    ),
    _model(
        "qwen3-5-122b-a10b", "Qwen3.5-122B-A10B", LITE,
        "Smaller open-weight size at release (February 2026); lite, below the largest open Qwen3.5 model (Qwen3.5-397B-A17B). Mid-size MoE model.",
        date(2026, 2, 23), 262_144, VISION, C_Q35_122B,
        _open_api(PRICE_2026_03, 0.4, 3.2, "256K", "March 2026 page."), api_id="qwen3.5-122b-a10b",
    ),
    _model(
        "qwen3-5-27b", "Qwen3.5-27B", LITE,
        "Dense medium Qwen3.5 model at release (February 2026).",
        date(2026, 2, 23), 262_144, VISION, C_Q35_27B,
        _open_api(PRICE_2026_03, 0.3, 2.4, "256K", "March 2026 page."), api_id="qwen3.5-27b",
    ),
    _model(
        "qwen3-5-35b-a3b", "Qwen3.5-35B-A3B", LITE,
        "Small Qwen3.5 MoE model at release (February 2026).",
        date(2026, 2, 23), 262_144, VISION, C_Q35_35B,
        _open_api(PRICE_2026_03, 0.25, 2.0, "256K", "March 2026 page."), api_id="qwen3.5-35b-a3b",
    ),
    _model(
        "qwen3-5-35b-a3b-base", "Qwen3.5-35B-A3B-Base", LITE,
        "Pre-trained base of Qwen3.5-35B-A3B at release (February 2026); QwenLM/Qwen3.8 news dates it 2026-02-24.",
        date(2026, 2, 24), 262_144, VISION, _card("Qwen3.5-35B-A3B-Base"), _weights_only(_card("Qwen3.5-35B-A3B-Base")),
    ),
    _q35_small("9B", "qwen3-5-9b", date(2026, 3, 2), False),
    _q35_small("4B", "qwen3-5-4b", date(2026, 3, 2), False),
    _q35_small("2B", "qwen3-5-2b", date(2026, 3, 2), False),
    _q35_small("0.8B", "qwen3-5-0-8b", date(2026, 3, 2), False),
    _q35_small("9B", "qwen3-5-9b-base", date(2026, 3, 2), True),
    _q35_small("4B", "qwen3-5-4b-base", date(2026, 3, 2), True),
    _q35_small("2B", "qwen3-5-2b-base", date(2026, 3, 2), True),
    _q35_small("0.8B", "qwen3-5-0-8b-base", date(2026, 3, 2), True),
    _api(
        "qwen3-5-omni-plus-2026-03-15", "Qwen3.5-Omni-Plus (qwen3.5-omni-plus-2026-03-15)", MID,
        "Plus tier of the Qwen3.5-Omni API line at release (March 2026).",
        date(2026, 3, 26), 262_144, OMNI_IN, MS_2026_04,
        _free_trial(PRICE_2026_04, "the April 2026 page lists it as an invocation-free preview with no token price."),
        outputs=TEXT_AUDIO, api_id="qwen3.5-omni-plus-2026-03-15",
    ),
    _api(
        "qwen3-5-omni-flash-2026-03-15", "Qwen3.5-Omni-Flash (qwen3.5-omni-flash-2026-03-15)", LITE,
        "Flash tier of the Qwen3.5-Omni API line at release (March 2026).",
        date(2026, 3, 26), 262_144, OMNI_IN, MS_2026_04,
        _free_trial(PRICE_2026_04, "the April 2026 page lists it as an invocation-free preview with no token price."),
        outputs=TEXT_AUDIO, api_id="qwen3.5-omni-flash-2026-03-15",
    ),
    _api(
        "qwen3-6-max-preview", "Qwen3.6-Max-Preview", FRONTIER,
        "Preview of the Qwen3.6 Max flagship at release (April 2026), text-only at launch.",
        date(2026, 4, 14), None, TEXT, STUDIO_LOG,
        _tiers(PRICE_2026_07, ("0-128K", 1.3, 7.8), ("128K-256K", 2.0, 12.0), note=f"{LATE_LISTING} Same price in thinking and non-thinking modes."),
        api_id="qwen3.6-max-preview",
    ),
    _model(
        "qwen3-6-35b-a3b", "Qwen3.6-35B-A3B", LITE,
        "Small Qwen3.6 MoE model at release (April 2026); QwenLM/Qwen3.8 news dates the weights 2026-04-16.",
        date(2026, 4, 16), 262_144, VISION, C_Q36_35B,
        _open_api(PRICE_2026_07, 0.375, 2.25, "256K", LATE_LISTING), api_id="qwen3.6-35b-a3b",
    ),
    _model(
        "qwen3-6-27b", "Qwen3.6-27B", LITE,
        "Dense medium Qwen3.6 model at release (April 2026).",
        date(2026, 4, 22), 262_144, VISION, C_Q36_27B,
        _open_api(PRICE_2026_07, 0.6, 3.6, "256K", LATE_LISTING), api_id="qwen3.6-27b",
    ),
    _api(
        "qwen3-5-plus-2026-04-20", "Qwen3.5-Plus (qwen3.5-plus-2026-04-20)", MID,
        "Updated Plus snapshot of the Qwen3.5 API line at release (April 2026).",
        date(2026, 4, 23), None, VISION, STUDIO_LOG,
        _tiers(PRICE_2026_07, ("0-256K", 0.4, 2.4), ("256K-1M", 0.5, 3.0), note=f"{LATE_LISTING} {SAME_MODES.capitalize()}."),
        api_id="qwen3.5-plus-2026-04-20",
    ),
    _api(
        "qwen3-7-max-2026-05-17", "Qwen3.7-Max-Preview (qwen3.7-max-2026-05-17)", FRONTIER,
        "Preview snapshot of the Qwen3.7 Max flagship at release (May 2026), thinking-only and text-only.",
        date(2026, 5, 20), None, TEXT, STUDIO_LOG,
        _with_note(
            reported_pricing(PRICE_2026_07, 2.5, None, 7.5, condition="International price per 1M tokens, input up to 1M, thinking mode only"),
            "July 2026 page, the earliest archived pricing page listing Qwen3.7 models.",
        ),
        api_id="qwen3.7-max-2026-05-17",
    ),
    _api(
        "qwen3-7-max-2026-06-08", "Qwen3.7-Max (qwen3.7-max-2026-06-08)", FRONTIER,
        "Qwen3.7 Max flagship snapshot at release (June 2026), adding visual understanding to the May 20 snapshot.",
        date(2026, 6, 10), None, TEXT_IMAGE, STUDIO_LOG,
        _with_note(
            reported_pricing(PRICE_2026_07, 2.5, None, 7.5, condition=f"International price per 1M tokens, input up to 1M; {SAME_MODES}"),
            "July 2026 page.",
        ),
        api_id="qwen3.7-max-2026-06-08",
    ),
)

PRICE_2026_09 = _archived("20260901064027", "model-pricing", "Model Studio model pricing", date(2026, 9, 1))
PRICE_2026_10 = _archived("20261002155541", "model-pricing", "Model Studio model pricing", date(2026, 10, 2))
PRICE_2026_12 = _archived("20261201115108", "model-pricing", "Model Studio model pricing", date(2026, 12, 1))

MODELS_2026_H2: tuple[ModelRecord, ...] = (
    _api(
        "qwen3-7-flash-2026-07-15", "Qwen3.7-Flash (qwen3.7-flash-2026-07-15)", LITE,
        "Flash tier of the Qwen3.7 vision-language API line at release (July 2026).",
        date(2026, 7, 21), None, VISION, STUDIO_LOG,
        _with_note(
            _tiers(PRICE_2026_09, ("0-32K", 0.03, 0.13), ("32K-256K", 0.1, 0.4), ("256K-1M", 0.2, 0.8)),
            "September 2026 page (updated Aug 31), the earliest archived pricing page listing it; the August capture shows the page of Jul 15.",
        ),
        api_id="qwen3.7-flash-2026-07-15",
    ),
    _api(
        "qwen3-8-max", "Qwen3.8-Max", FRONTIER,
        "Qwen3.8 flagship (2.4T-parameter MoE) at release (August 2026); launch listing of qwen3.8-max before the 0902 snapshot.",
        date(2026, 8, 2), 1_000_000, TEXT_IMAGE, C_Q38_24T,
        _with_note(
            reported_pricing(PRICE_2026_09, 2.0, None, 6.0, condition=f"International price per 1M tokens, input up to 1M; {SAME_MODES}"),
            "September 2026 page (updated Aug 31). Context and vision input from the Qwen3.8-2.4T-A95B card (1M context by default).",
        ),
        api_id="qwen3.8-max",
    ),
    _model(
        "qwen3-8-2-4t-a95b", "Qwen3.8-2.4T-A95B", MID,
        "Largest open-weight size of Qwen's Qwen3.8 line at release (August 2026); mid-range, with the API Max tier above it. QwenLM/Qwen3.8 news dates it 2026-08-12; Qwen3.8-Max is the hosted version.",
        date(2026, 8, 12), 262_144, TEXT, C_Q38_24T,
        _with_note(
            reported_pricing(PRICE_2026_09, 2.0, None, 6.0, condition=f"International price per 1M tokens, input up to 1M; {SAME_MODES}"),
            "September 2026 page (updated Aug 31).",
        ),
        api_id="qwen3.8-2.4t-a95b",
    ),
    _api(
        "qwen3-8-max-0902", "Qwen3.8-Max-0902", FRONTIER,
        "Upgraded Qwen3.8-Max snapshot at release (September 2026); the log gives qwen3.8-max-2026-09-02 as an alias.",
        date(2026, 9, 2), None, TEXT_IMAGE, STUDIO_LOG,
        _with_note(
            reported_pricing(PRICE_2026_10, 2.0, None, 6.0, condition=f"International price per 1M tokens, input up to 1M; {SAME_MODES}"),
            "October 2026 page (updated Sep 28).",
        ),
        api_id="qwen3.8-max-0902",
    ),
    _api(
        "qwen3-8-omni-flash", "Qwen3.8-Omni-Flash", LITE,
        "Flash tier of the Qwen3.8 omni-modal API line at release (September 2026); text output only.",
        date(2026, 9, 17), None, OMNI_IN, STUDIO_LOG,
        _with_note(
            reported_pricing(PRICE_2026_10, 0.15, 0.016, 0.47, condition="International price per 1M tokens"),
            "October 2026 page (updated Sep 28); one input, cache-hit input and output price listed.",
        ),
        api_id="qwen3.8-omni-flash",
    ),
    _api(
        "qwen4-max-preview", "Qwen4-Max-Preview", FRONTIER,
        "Preview of the Qwen4 Max flagship at release (November 2026), before the qwen4-max stable release.",
        date(2026, 11, 11), None, VISION, STUDIO_LOG,
        not_reported_pricing(PRICE_2026_12, "Not listed on the archived December 2026 pricing page."),
        api_id="qwen4-max-preview",
    ),
)


# ---------------------------------------------------------------------------
# Scores (archived models only; values as printed on the cited page)
# Cards that label the row only "GPQA": kept only where another first-party card lists the same value as GPQA Diamond.
GPQA_TIE_Q35_9B = ("Label on page", "GPQA; the Qwen3.5-9B model card lists the same value for this model as GPQA Diamond")
GPQA_TIE_Q36_27B = ("Label on page", "GPQA; the Qwen3.6-27B model card lists the same value for this model as GPQA Diamond")


def _rows(model_id: str, src: SourceReference, rows, *common: tuple[str, str]) -> tuple[BenchmarkScore, ...]:
    """rows: (benchmark_id, value, *setup pairs); None values are skipped."""
    return tuple(_s(model_id, bench, value, src, *common, *setup) for bench, value, *setup in rows if value is not None)


# Qwen3 report: post-trained models, (thinking, non-thinking) pairs.
Q3_POST_BENCH = (
    ("mmlu-redux", ()),
    ("gpqa-diamond", (("Samples", "Averaged over 10 samples"),)),
    ("c-eval", ()),
    ("arena-hard", (("Label on page", "Arena-Hard"),)),
    ("ifeval", (("Metric", "Strict prompt accuracy"),)),
    ("math-500", ()),
    ("aime-2024", (("Samples", "Averaged over 64 samples"),)),
    ("aime-2025", (("Samples", "Averaged over 64 samples"),)),
    ("livecodebench", (("Version", "v5, 2024.10-2025.02"),)),
    ("codeforces", (("Metric", "CodeForces rating computed with CodeElo"),)),
)
Q3_POST = {
    "qwen3-235b-a22b": ((92.7, 89.2), (71.1, 62.9), (89.6, 86.1), (95.6, 96.1), (83.4, 83.2), (98.0, 91.2), (85.7, 40.1), (81.5, 24.7), (70.7, 35.3), (2056, 1387)),
    "qwen3-32b": ((90.9, 85.7), (68.4, 54.6), (87.3, 83.3), (93.8, 92.8), (85.0, 83.2), (97.2, 88.6), (81.4, 31.0), (72.9, 20.2), (65.7, 31.3), (1977, 1353)),
    "qwen3-14b": ((88.6, 82.0), (64.0, 54.8), (86.2, 81.0), (91.7, 86.3), (85.4, 84.8), (96.8, 90.0), (79.3, 31.7), (70.4, 23.3), (63.5, 29.0), (1766, 1200)),
    "qwen3-30b-a3b": ((89.5, 84.1), (65.8, 54.8), (86.6, 82.9), (91.0, 88.0), (86.5, 83.7), (98.0, 89.8), (80.4, 32.8), (70.9, 21.6), (62.6, 29.8), (1974, 1267)),
    "qwen3-8b": ((87.5, 79.5), (62.0, 39.3), (83.4, 77.9), (85.8, 79.6), (85.0, 83.0), (97.4, 87.4), (76.0, 29.1), (67.3, 20.9), (57.5, 22.8), (1785, 1110)),
    "qwen3-4b": ((83.7, 77.3), (55.9, 41.7), (77.5, 72.2), (76.6, 66.2), (81.9, 81.2), (97.0, 84.8), (73.8, 25.0), (65.6, 19.1), (54.2, 21.3), (1671, 842)),
    "qwen3-1-7b": ((73.9, 64.4), (40.1, 28.6), (68.1, 61.0), (43.1, 36.9), (72.5, 68.2), (93.4, 73.0), (48.3, 13.4), (36.8, 9.8), (33.2, 11.6), None),
    "qwen3-0-6b": ((55.6, 44.6), (27.9, 22.9), (50.4, 42.6), (8.5, 6.5), (59.2, 54.5), (77.6, 55.2), (10.7, 3.4), (15.1, 2.6), (12.3, 3.6), None),
}

# Qwen3 report: base models.
Q3_BASE_BENCH = (
    ("mmlu", "5-shot"), ("mmlu-redux", "5-shot"), ("mmlu-pro", "5-shot, CoT"), ("bbh", "3-shot, CoT"),
    ("gsm8k", "4-shot, CoT"), ("math", "4-shot, CoT"), ("mbpp", "3-shot"), ("mgsm", "8-shot, CoT"),
)
Q3_BASE = {
    "qwen3-30b-a3b-base": (81.38, 81.17, 61.49, 81.54, 91.81, 59.04, 74.40, 79.11),
    "qwen3-14b-base": (81.05, 79.88, 61.03, 81.07, 92.49, 62.02, 73.40, 79.20),
    "qwen3-8b-base": (76.89, 76.17, 56.73, 78.40, 89.84, 60.80, 69.80, 76.02),
    "qwen3-4b-base": (72.99, 72.79, 50.58, 72.59, 87.79, 54.10, 67.00, 67.74),
    "qwen3-1-7b-base": (62.63, 61.66, 36.76, 54.47, 75.44, 43.50, 55.40, 50.71),
    "qwen3-0-6b-base": (52.81, 51.26, 24.74, 41.47, 59.59, 32.44, 36.60, 30.99),
}


def _qwen3_scores() -> tuple[BenchmarkScore, ...]:
    scores: list[BenchmarkScore] = []
    for model_id, values in Q3_POST.items():
        for (bench, extra), pair in zip(Q3_POST_BENCH, values):
            if pair is None:
                continue
            thinking, non_thinking = pair
            scores.append(_s(
                model_id, bench, thinking, QWEN3_REPORT,
                ("Mode", "Thinking"), ("Also reported", f"{non_thinking} in non-thinking mode"), *extra,
            ))
    for model_id, values in Q3_BASE.items():
        for (bench, shots), value in zip(Q3_BASE_BENCH, values):
            scores.append(_s(model_id, bench, value, QWEN3_REPORT, ("Shots", shots), ("Evaluation", "Base-model comparison table")))
    return tuple(scores)


# Qwen2.5-1M report (Table 6 short-text tasks; Table 4 RULER).
Q25_1M = {
    "qwen2-5-7b-instruct-1m": (91.8, 54.3, 74.8, 72.9, 91.7, 86.0, 75.9, 28.0, 73.0, 48.1, 8.30),
    "qwen2-5-14b-instruct-1m": (95.7, 63.3, 80.7, 79.5, 94.8, 88.4, 80.2, 38.6, 84.3, 70.2, 8.89),
}
Q25_1M_BENCH = (
    ("ruler", (("Metric", "Average over 4K-128K lengths"), ("Inference", "DCA + YaRN"))),
    ("mmlu-pro", ()), ("mmlu-redux", ()), ("math", ()), ("gsm8k", ()), ("humaneval", ()), ("mbpp", ()),
    ("livecodebench", (("Version", "2023.05-2024.09"),)),
    ("ifeval", ()), ("arena-hard", (("Label on page", "Arena-Hard"),)), ("mt-bench", (("Label on page", "MTbench"),)),
)


def _q25_1m_scores() -> tuple[BenchmarkScore, ...]:
    return tuple(
        _s(model_id, bench, value, QWEN25_1M_REPORT, ("Evaluation", "Qwen2.5-1M Technical Report"), *extra)
        for model_id, values in Q25_1M.items()
        for (bench, extra), value in zip(Q25_1M_BENCH, values)
    )


CARD_TABLE = ("Evaluation", "Model card benchmark table")
THINK_FIRST = ("Format on page", "Thinking / non-thinking; thinking value recorded")


def _q35_open_rows(redux, pro, ceval, ifeval, hle, gpqa, swe, lcb, cf, hle_tool, bc, mmmu, mmmu_pro, mathvista, mmbench, charxiv, ai2d, vmme, vmme_nosub, osw):
    return (
        ("mmlu-pro", pro), ("mmlu-redux", redux), ("c-eval", ceval), ("ifeval", ifeval),
        ("hle", hle, ("Label on page", "HLE w/ CoT"), ("Tools", "No tools")),
        ("gpqa-diamond", gpqa), ("swe-bench-verified", swe), ("livecodebench", lcb, ("Version", "v6")),
        ("codeforces", cf), ("hle-tools", hle_tool, ("Label on page", "HLE w/ tool")), ("browsecomp", bc),
        ("mmmu", mmmu), ("mmmu-pro", mmmu_pro), ("mathvista", mathvista, ("Split", "testmini")),
        ("mmbench", mmbench, ("Version", "MMBench-EN DEV v1.1")), ("charxiv", charxiv, ("Split", "Reasoning questions")),
        ("ai2d", ai2d, ("Split", "test")),
        ("video-mme", vmme, ("Subtitles", "with subtitles"), ("Also reported", f"{vmme_nosub} without subtitles")),
        ("osworld-verified", osw),
    )


SCORES: tuple[BenchmarkScore, ...] = (
    *_qwen3_scores(),
    *_q25_1m_scores(),
    # Qwen2.5-VL cards
    *_rows("qwen2-5-vl-72b-instruct", C_VL_72B, (
        ("mmmu", 70.2, ("Split", "val")), ("mmmu-pro", 51.1, ("Label on page", "MMMU_Pro")),
        ("mathvista", 74.8, ("Split", "testmini")), ("mmbench", 88, ("Version", "MMBench DEV EN v1.1")),
        ("ai2d", 88.4, ("Split", "test")), ("chartqa", 89.5, ("Split", "test")), ("docvqa", 96.4, ("Split", "val")),
        ("video-mme", 73.3, ("Subtitles", "without subtitles"), ("Also reported", "79.1 with subtitles")),
    ), CARD_TABLE),
    *_rows("qwen2-5-vl-7b-instruct", C_VL_7B, (
        ("mmmu", 58.6, ("Split", "val")), ("mmmu-pro", 41.0, ("Split", "val")), ("docvqa", 95.7, ("Split", "test")),
        ("chartqa", 87.3, ("Split", "test")), ("textvqa", 84.9, ("Split", "val")),
        ("mmbench", 82.6, ("Version", "MMBench-V1.1-En test")), ("mathvista", 68.2, ("Split", "testmini")),
        ("video-mme", 65.1, ("Subtitles", "without subtitles"), ("Also reported", "71.6 with subtitles")),
    ), CARD_TABLE),
    *_rows("qwen2-5-vl-3b-instruct", C_VL_3B, (
        ("mmmu", 53.1, ("Split", "val")), ("mmmu-pro", 31.6, ("Split", "val")), ("ai2d", 81.5, ("Split", "test")),
        ("docvqa", 93.9, ("Split", "test")), ("textvqa", 79.3, ("Split", "val")),
        ("mmbench", 77.6, ("Version", "MMBench-V1.1 test")), ("mathvista", 62.3, ("Split", "testmini")),
    ), CARD_TABLE),
    *_rows("qwen2-5-vl-32b-instruct", C_VL_32B, (
        ("mmmu", 70, ("Label on page", "MMMU")), ("mmmu-pro", 49.5, ("Label on page", "MMMU Pro")),
        ("mathvista", 74.7, ("Label on page", "MathVista")), ("docvqa", 94.8, ("Label on page", "DocVQA")),
        ("video-mme", 70.5, ("Format on page", "70.5/77.9, first value recorded")),
        ("mmlu", 78.4, ("Table", "Text benchmarks")), ("mmlu-pro", 68.8, ("Table", "Text benchmarks")),
        ("math", 82.2, ("Table", "Text benchmarks")), ("gpqa-diamond", 46.0, ("Label on page", "GPQA-diamond")),
        ("mbpp", 84.0, ("Table", "Text benchmarks")), ("humaneval", 91.5, ("Table", "Text benchmarks")),
    ), CARD_TABLE),
)


# Qwen2.5-Omni cards: (7B, 3B).
Q25_OMNI_BENCH = (
    ("mmmu", (("Split", "val"),)), ("mmmu-pro", (("Split", "overall"),)), ("mathvista", (("Split", "testmini"),)),
    ("mmbench", (("Version", "MMBench-V1.1-EN test"),)), ("ai2d", ()), ("textvqa", (("Split", "val"),)),
    ("docvqa", (("Split", "test"),)), ("chartqa", (("Split", "test, average"),)), ("video-mme", (("Subtitles", "without subtitles"),)),
    ("mmlu-pro", ()), ("mmlu-redux", ()), ("math", ()), ("gsm8k", ()), ("humaneval", ()), ("mbpp", ()),
)
Q25_OMNI = {
    "qwen2-5-omni-7b": (C_OMNI_7B, (59.2, 36.6, 67.9, 81.8, 83.2, 84.4, 95.2, 85.3, 64.3, 47.0, 71.0, 71.5, 88.7, 78.7, 73.2), 72.4),
    "qwen2-5-omni-3b": (C_OMNI_3B, (53.1, 29.7, 59.4, 77.8, 79.5, 79.8, 93.3, 82.8, 62.0, 40.4, 60.9, 63.6, 82.6, 70.7, 70.4), 68.6),
}

# Qwen3 2507 / Next cards: mmlu-pro, mmlu-redux, gpqa, simpleqa, aime-2025, hle, livecodebench, aider-polyglot, ifeval.
# GPQA is kept only for the two models whose card value the Qwen3.5-9B card repeats as GPQA Diamond.
CARD_2507 = {
    "qwen3-235b-a22b-instruct-2507": (C_Q3_235B_I2507, (83.0, 93.1, None, 54.3, 70.3, None, 51.8, 57.3, 88.7)),
    "qwen3-235b-a22b-thinking-2507": (C_Q3_235B_T2507, (84.4, 93.8, None, None, 92.3, 18.2, 74.1, None, 87.8)),
    "qwen3-30b-a3b-instruct-2507": (C_Q3_30B_I2507, (78.4, 89.3, None, None, 61.3, None, 43.2, 35.6, 84.7)),
    "qwen3-30b-a3b-thinking-2507": (C_Q3_30B_T2507, (80.9, 91.4, 73.4, None, 85.0, None, 66.0, None, 88.9)),
    "qwen3-4b-instruct-2507": (C_Q3_4B_I2507, (69.6, 84.2, None, None, 47.4, None, 35.1, 12.9, 83.4)),
    "qwen3-4b-thinking-2507": (C_Q3_4B_T2507, (74.0, 86.1, None, None, 81.3, None, 55.2, None, 87.4)),
    "qwen3-next-80b-a3b-instruct": (C_NEXT_I, (80.6, 90.9, None, None, 69.5, None, 56.6, 49.8, 87.6)),
    "qwen3-next-80b-a3b-thinking": (C_NEXT_T, (82.7, 92.5, 77.2, None, 87.8, None, 68.7, None, 88.9)),
}
CARD_2507_BENCH = (
    ("mmlu-pro", ()), ("mmlu-redux", ()), ("gpqa-diamond", (GPQA_TIE_Q35_9B,)), ("simpleqa", ()), ("aime-2025", (("Label on page", "AIME25"),)),
    ("hle", (("Subset", "Text-only subset (card footnote)"), ("Tools", "No tools"))),
    ("livecodebench", (("Version", "v6, 2025.02-2025.05"),)), ("aider-polyglot", ()), ("ifeval", ()),
)

# Qwen3-Omni card: (Instruct, Thinking, Flash-Instruct, Flash-Thinking).
OMNI3_BENCH = (
    ("mmlu-redux", ()), ("aime-2025", (("Label on page", "AIME25"),)), ("ifeval", (("Table", "Text benchmarks"),)),
    ("mmmu", (("Split", "val"),)), ("mmmu-pro", (("Label on page", "MMMU_pro"),)), ("mathvista", (("Split", "testmini"),)),
    ("ai2d", ()), ("chartqa", (("Split", "test"),)), ("video-mme", (("Label on page", "Video-MME"),)),
)
OMNI3 = (
    (86.6, 88.8, 86.8, 89.7), (65.0, 73.7, 65.9, 74.0), (81.0, 85.1, 81.7, 85.2),
    (69.1, 75.6, 69.8, 75.0), (57.0, 60.5, 57.6, 60.8), (75.9, 80.0, 77.4, 81.2), (85.2, 86.1, 86.4, 86.8),
    (86.8, 89.5, 87.1, 89.3), (70.5, 69.7, 71.4, 69.8),
)

# Qwen3-VL report text-centric tables: mmlu-pro, mmlu-redux, aime-2025, ifeval, livecodebench v6.
# (Its "GPQA" row is not labelled Diamond anywhere in the report, so it is not recorded.)
VL_REPORT = {
    "qwen3-vl-235b-a22b-instruct": (81.8, 92.2, 74.7, 87.8, 54.3),
    "qwen3-vl-235b-a22b-thinking": (83.8, 93.7, 89.7, 88.2, 70.1),
    "qwen3-vl-32b-instruct": (78.6, 89.8, 66.2, 84.7, 43.8),
    "qwen3-vl-32b-thinking": (82.1, 91.9, 83.7, 87.8, 65.6),
    "qwen3-vl-30b-a3b-instruct": (77.8, 88.4, 69.3, 85.8, 42.6),
    "qwen3-vl-30b-a3b-thinking": (80.5, 90.9, 83.1, 81.7, 64.2),
    "qwen3-vl-8b-instruct": (71.6, 84.9, 45.9, 83.7, 39.3),
    "qwen3-vl-8b-thinking": (77.3, 88.8, 80.3, 83.2, 58.6),
    "qwen3-vl-4b-instruct": (67.1, 81.5, 46.6, 82.3, 37.9),
    "qwen3-vl-4b-thinking": (73.6, 86.0, 74.5, 82.6, 51.3),
    "qwen3-vl-2b-instruct": (49.0, 66.5, 22.2, 68.2, 20.3),
    "qwen3-vl-2b-thinking": (62.3, 76.9, 39.0, 75.1, 29.3),
}
VL_REPORT_BENCH = (
    ("mmlu-pro", ()), ("mmlu-redux", ()), ("aime-2025", (("Label on page", "AIME-25"),)),
    ("ifeval", ()), ("livecodebench", (("Version", "v6"),)),
)


def _family_scores() -> tuple[BenchmarkScore, ...]:
    scores: list[BenchmarkScore] = []
    for model_id, (card, values, with_sub) in Q25_OMNI.items():
        for (bench, extra), value in zip(Q25_OMNI_BENCH, values):
            more = (("Also reported", f"{with_sub} with subtitles"),) if bench == "video-mme" else ()
            scores.append(_s(model_id, bench, value, card, CARD_TABLE, *extra, *more))
    for model_id, (card, values) in CARD_2507.items():
        for (bench, extra), value in zip(CARD_2507_BENCH, values):
            if value is not None:
                scores.append(_s(model_id, bench, value, card, CARD_TABLE, *extra))
    omni_models = (
        ("qwen3-omni-30b-a3b-instruct", C_OMNI3_I, 0),
        ("qwen3-omni-30b-a3b-thinking", C_OMNI3_T, 1),
        ("qwen3-omni-flash-2025-09-15", C_OMNI3_I, 2),
    )
    for model_id, card, column in omni_models:
        for (bench, extra), row in zip(OMNI3_BENCH, OMNI3):
            more = (
                (("Model on page", "Qwen3-Omni-Flash-Instruct"), ("Also reported", f"{row[3]} for Qwen3-Omni-Flash-Thinking"))
                if column == 2 else ()
            )
            scores.append(_s(model_id, bench, row[column], card, CARD_TABLE, *extra, *more))
    for model_id, values in VL_REPORT.items():
        for (bench, extra), value in zip(VL_REPORT_BENCH, values):
            scores.append(_s(model_id, bench, value, QWEN3_VL_REPORT, ("Evaluation", "Text-centric benchmark table"), *extra))
    return tuple(scores)


def _q35_mid_rows(v: tuple) -> tuple:
    """Qwen3.5-9B / 4B card values, in card order."""
    return (
        ("mmlu-pro", v[0]), ("mmlu-redux", v[1]), ("c-eval", v[2]), ("gpqa-diamond", v[3]), ("ifeval", v[4]),
        ("livecodebench", v[5], ("Version", "v6")), ("mmmu", v[6]), ("mmmu-pro", v[7]), ("mathvista", v[8], ("Split", "testmini")),
        ("mmbench", v[9], ("Version", "MMBench-EN DEV v1.1")), ("charxiv", v[10], ("Split", "Reasoning questions")),
        ("ai2d", v[11], ("Split", "test")),
        ("video-mme", v[12], ("Subtitles", "with subtitles"), ("Also reported", f"{v[13]} without subtitles")),
        ("osworld-verified", v[14]),
    )


def _q35_tiny(model_id: str, card: SourceReference, text: tuple, thinking: tuple, mm: tuple, vmme_nosub: float) -> tuple[BenchmarkScore, ...]:
    """Qwen3.5-2B / 0.8B card: text table has a non-thinking block first; multimodal cells are thinking / non-thinking.
    The card's row labelled only "GPQA" is not recorded (no first-party page labels it GPQA Diamond)."""
    text_rows = tuple(
        (bench, text[i], ("Mode", "Non-thinking (first block of the card table)"), ("Also reported", f"{thinking[i]} in thinking mode"))
        for i, bench in enumerate(("mmlu-pro", "mmlu-redux", "c-eval", "ifeval"))
    )
    mm_rows = (
        ("mmmu", mm[0]), ("mmmu-pro", mm[1]), ("mathvista", mm[2], ("Split", "testmini")),
        ("mmbench", mm[3], ("Version", "MMBench-EN DEV v1.1")), ("ai2d", mm[4], ("Split", "test")),
        ("charxiv", mm[5], ("Split", "Reasoning questions")),
        ("video-mme", mm[6], ("Subtitles", "with subtitles"), ("Also reported", f"{vmme_nosub} without subtitles")),
    )
    return (
        *_rows(model_id, card, text_rows, CARD_TABLE),
        *_rows(model_id, card, mm_rows, CARD_TABLE, THINK_FIRST),
    )


SCORES_2026: tuple[BenchmarkScore, ...] = (
    *_rows("qwen3-5-397b-a17b", C_Q35_397B, (
        ("mmlu-pro", 87.8), ("mmlu-redux", 94.9), ("c-eval", 93.0), ("ifeval", 92.6), ("gpqa-diamond", 88.4, GPQA_TIE_Q36_27B),
        ("hle", 28.7, ("Tools", "No tools")), ("livecodebench", 83.6, ("Version", "v6")), ("aime-2026", 91.3, ("Label on page", "AIME26")),
        ("hle-tools", 48.3, ("Label on page", "HLE w/ tool")),
        ("browsecomp", 69.0, ("Context management", "Simple context folding"), ("Also reported", "78.6 with the discard-all strategy")),
        ("swe-bench-verified", 76.4), ("mmmu", 85.0), ("mmmu-pro", 79.0), ("mathvista", 90.3, ("Split", "testmini")),
        ("mmbench", 93.7, ("Version", "MMBench-EN DEV v1.1")), ("charxiv", 80.8, ("Split", "Reasoning questions")),
        ("ai2d", 93.9, ("Split", "test")),
        ("video-mme", 87.5, ("Subtitles", "with subtitles"), ("Also reported", "83.7 without subtitles")),
        ("osworld-verified", 62.2),
    ), CARD_TABLE),
    *_rows("qwen3-5-122b-a10b", C_Q35_122B, _q35_open_rows(
        94.0, 86.7, 91.9, 93.4, 25.3, 86.6, 72.0, 78.9, 2100, 47.5, 63.8, 83.9, 76.9, 87.4, 92.8, 77.2, 93.3, 87.3, 83.9, 58.0), CARD_TABLE),
    *_rows("qwen3-5-27b", C_Q35_27B, _q35_open_rows(
        93.2, 86.1, 90.5, 95.0, 24.3, 85.5, 72.4, 80.7, 1899, 48.5, 61.0, 82.3, 75.0, 87.8, 92.6, 79.5, 92.9, 87.0, 82.8, 56.2), CARD_TABLE),
    *_rows("qwen3-5-35b-a3b", C_Q35_35B, _q35_open_rows(
        93.3, 85.3, 90.2, 91.9, 22.4, 84.2, 69.2, 74.6, 2028, 47.4, 61.0, 81.4, 75.1, 86.2, 91.5, 77.5, 92.6, 86.6, 82.5, 54.5), CARD_TABLE),
    *_rows("qwen3-5-9b", C_Q35_9B, _q35_mid_rows(
        (82.5, 91.1, 88.2, 81.7, 91.5, 65.6, 78.4, 70.1, 85.7, 90.1, 73.0, 90.2, 84.5, 78.4, 41.8)), CARD_TABLE),
    *_rows("qwen3-5-4b", C_Q35_4B, _q35_mid_rows(
        (79.1, 88.8, 85.1, 76.2, 89.8, 55.8, 77.6, 66.3, 85.1, 89.4, 70.8, 89.6, 83.5, 76.9, 35.6)), CARD_TABLE),
    *_q35_tiny("qwen3-5-2b", C_Q35_2B, (55.3, 69.2, 65.2, 61.2), (66.5, 79.6, 73.2, 78.6),
               (64.2, 50.3, 76.7, 83.3, 83.3, 58.8, 75.6), 69.0),
    *_q35_tiny("qwen3-5-0-8b", C_Q35_08B, (29.7, 48.5, 46.4, 52.1), (42.3, 59.5, 50.5, 44.0),
               (49, 31.2, 62.2, 69.9, 69.9, 41.3, 63.8), 57.7),
    *_rows("qwen3-6-35b-a3b", C_Q36_35B, (
        ("swe-bench-verified", 73.4), ("swe-bench-pro", 49.5), ("nl2repo", 29.4), ("mmlu-pro", 85.2), ("mmlu-redux", 93.3),
        ("c-eval", 90.0), ("gpqa-diamond", 86.0, GPQA_TIE_Q36_27B), ("hle", 21.4, ("Tools", "No tools")),
        ("livecodebench", 80.4, ("Version", "v6")), ("aime-2026", 92.7, ("Label on page", "AIME26")),
        ("mmmu", 81.7), ("mmmu-pro", 75.3), ("mathvista", 86.4, ("Split", "testmini")),
        ("mmbench", 92.8, ("Version", "MMBench-EN DEV v1.1")), ("charxiv", 78.0, ("Split", "Reasoning questions")),
        ("ai2d", 92.7, ("Split", "test")),
        ("video-mme", 86.6, ("Subtitles", "with subtitles"), ("Also reported", "82.5 without subtitles")),
    ), CARD_TABLE),
    *_rows("qwen3-6-27b", C_Q36_27B, (
        ("swe-bench-verified", 77.2), ("swe-bench-pro", 53.5), ("nl2repo", 36.2), ("mmlu-pro", 86.2), ("mmlu-redux", 93.5),
        ("c-eval", 91.4), ("gpqa-diamond", 87.8), ("hle", 24.0, ("Tools", "No tools")),
        ("livecodebench", 83.9, ("Version", "v6")), ("aime-2026", 94.1, ("Label on page", "AIME26")),
        ("mmmu", 82.9), ("mmmu-pro", 75.8), ("mathvista", 87.4, ("Split", "testmini")),
        ("mmbench", 92.3, ("Version", "MMBench-EN DEV v1.1")), ("charxiv", 78.4, ("Split", "Reasoning questions")),
        ("video-mme", 87.7, ("Subtitles", "with subtitles")),
    ), CARD_TABLE),
    *_rows("qwen3-8-max", C_Q38_24T, (
        ("terminal-bench-2-1", 86.6, ("Harness", "Claude Code, avg@10, 5-hour timeout")),
        ("swe-bench-pro", 67.7, ("Harness", "Claude Code, 256K context")),
        ("deep-swe-1-1", 56.6, ("Harness", "Best of Claude Code and mini-SWE-agent")),
        ("nl2repo", 55.9, ("Harness", "Claude Code")),
        ("toolathlon-verified", 72.5, ("Metric", "Pass@1")),
        ("hle-tools", 56.2, ("Label on page", "HLE w/ tools")),
        ("gpqa-diamond", 92.6), ("hle", 43.6, ("Tools", "No tools")),
    ), CARD_TABLE, ("Model on page", "Qwen3.8-Max column of the Qwen3.8-2.4T-A95B card")),
)

MODELS: tuple[ModelRecord, ...] = MODELS_2025 + MODELS_QWEN3 + MODELS_2025_H2 + MODELS_2026 + MODELS_2026_H2
SCORES = SCORES + _family_scores() + SCORES_2026
BENCHMARKS: tuple = ()
