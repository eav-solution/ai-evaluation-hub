"""Mistral AI model history since 2022-11-30 (stage module; see history/__init__.py).

Mistral is a history-only provider: every record here is archived.
"""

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


def _src(title: str, url: str, published_at: date | None = None) -> SourceReference:
    return source(title, "Mistral AI", "mistral", url, published_at, verified_at=STAGE_DATE)


def _archived(timestamp: str, url: str, title: str) -> SourceReference:
    return _src(
        f"{title} (Wayback Machine snapshot {timestamp[:4]}-{timestamp[4:6]}-{timestamp[6:8]})",
        f"https://web.archive.org/web/{timestamp}/{url}",
    )


def _docs(slug: str, name: str) -> SourceReference:
    return _src(f"Mistral docs: {name} model card", f"https://docs.mistral.ai/models/{slug}")


def _hf(repo: str) -> SourceReference:
    return _src(f"Hugging Face model card: mistralai/{repo}", f"https://huggingface.co/mistralai/{repo}")


def _news(slug: str, title: str, published_at: date) -> SourceReference:
    return _src(title, f"https://mistral.ai/news/{slug}/", published_at)


# --- First-party sources -------------------------------------------------------------------

MISTRAL_7B_POST = _news("announcing-mistral-7b", "Mistral 7B", date(2023, 9, 27))
MISTRAL_7B_PAPER = _src("Mistral 7B (arXiv:2310.06825)", "https://arxiv.org/abs/2310.06825", date(2023, 10, 10))
MIXTRAL_POST = _news("mixtral-of-experts", "Mixtral of experts", date(2023, 12, 11))
MIXTRAL_PAPER = _src("Mixtral of Experts (arXiv:2401.04088)", "https://arxiv.org/abs/2401.04088", date(2024, 1, 8))
LA_PLATEFORME_POST = _news("la-plateforme", "La Plateforme", date(2023, 12, 11))
AU_LARGE_POST = _news("mistral-large", "Au Large", date(2024, 2, 26))
MIXTRAL_8X22B_POST = _news("mixtral-8x22b", "Cheaper, Better, Faster, Stronger", date(2024, 4, 17))
CODESTRAL_POST = _news("codestral", "Codestral", date(2024, 5, 29))
CODESTRAL_MAMBA_POST = _news("codestral-mamba", "Codestral Mamba", date(2024, 7, 16))
MATHSTRAL_POST = _news("mathstral", "MathΣtral", date(2024, 7, 16))
NEMO_POST = _news("mistral-nemo", "Mistral NeMo", date(2024, 7, 18))
LARGE_2407_POST = _news("mistral-large-2407", "Large Enough", date(2024, 7, 24))
PIXTRAL_12B_POST = _news("pixtral-12b", "Announcing Pixtral 12B", date(2024, 9, 17))
SEPTEMBER_24_POST = _news("september-24-release", "AI in abundance", date(2024, 9, 17))
MINISTRAUX_POST = _news("ministraux", "Un Ministral, des Ministraux", date(2024, 10, 16))
PIXTRAL_LARGE_POST = _news("pixtral-large", "Pixtral Large", date(2024, 11, 18))
CODESTRAL_2501_POST = _news("codestral-2501", "Codestral 25.01", date(2025, 1, 13))
SMALL_3_POST = _news("mistral-small-3", "Mistral Small 3", date(2025, 1, 30))
SABA_POST = _news("mistral-saba", "Mistral Saba", date(2025, 2, 17))
SMALL_31_POST = _news("mistral-small-3-1", "Mistral Small 3.1", date(2025, 3, 17))
MEDIUM_3_POST = _news("mistral-medium-3", "Medium is the new large", date(2025, 5, 7))
DEVSTRAL_POST = _news("devstral", "Devstral", date(2025, 5, 21))
MAGISTRAL_POST = _news("magistral", "Magistral", date(2025, 6, 10))
DEVSTRAL_2507_POST = _news("devstral-2507", "Upgrading agentic coding capabilities with the new Devstral models", date(2025, 7, 10))
VOXTRAL_POST = _news("voxtral", "Voxtral", date(2025, 7, 15))
MISTRAL_3_POST = _news("mistral-3", "Introducing Mistral 3", date(2025, 12, 2))
DEVSTRAL_2_POST = _news("devstral-2-vibe-cli", "Introducing: Devstral 2 and Mistral Vibe CLI", date(2025, 12, 9))
LEANSTRAL_POST = _news("leanstral", "Leanstral: Open-Source foundation for trustworthy vibe-coding", date(2026, 3, 16))
LEANSTRAL_15_POST = _news("leanstral-1-5", "Leanstral 1.5: Proof Abundance for All", date(2026, 7, 2))
LARGE_4_POST = _news("mistral-large-4", "Introducing Mistral Large 4", date(2026, 10, 6))
LARGE_4_OSS_POST = _news("mistral-large-4-oss", "Mistral Large 4 (Le Chonk): Built for Coders, Trusted by Defenders", date(2026, 10, 29))
RELEASE_NOTES = _src("Mistral docs: Release notes", "https://docs.mistral.ai/resources/release-notes")

DOCS_ENDPOINTS_2402 = _archived(
    "20240226233334", "https://docs.mistral.ai/platform/endpoints/", "Mistral docs: Endpoints and benchmarks"
)

# Pricing pages, archived closest after each release.
DOCS_PRICING = "https://docs.mistral.ai/platform/pricing/"
TECH = "https://mistral.ai/technology/"
PRICING = "https://mistral.ai/pricing"
P_DOCS_2312 = _archived("20231214050807", DOCS_PRICING, "Mistral docs: Pricing")
P_DOCS_2403 = _archived("20240307184040", DOCS_PRICING, "Mistral docs: Pricing and rate limits")
P_TECH_2404 = _archived("20240417182952", TECH, "Mistral AI technology and pricing")
P_TECH_2405 = _archived("20240529184205", TECH, "Mistral AI technology and pricing")
P_TECH_2407A = _archived("20240720185440", TECH, "Mistral AI technology and pricing")
P_TECH_2407B = _archived("20240729101144", TECH, "Mistral AI technology and pricing")
P_TECH_2409 = _archived("20240917195151", TECH, "Mistral AI technology and pricing")
P_TECH_2411A = _archived("20241102123835", TECH, "Mistral AI technology and pricing")
P_TECH_2411B = _archived("20241119081521", TECH, "Mistral AI technology and pricing")
P_TECH_2501A = _archived("20250115124410", TECH, "Mistral AI technology and pricing")
P_TECH_2501B = _archived("20250130171538", TECH, "Mistral AI technology and pricing")
P_2505 = _archived("20250525061708", PRICING, "Mistral AI pricing")
P_2506 = _archived("20250610212655", PRICING, "Mistral AI pricing")
P_2507A = _archived("20250702051936", PRICING, "Mistral AI pricing")
P_2507B = _archived("20250715073055", PRICING, "Mistral AI pricing")
P_2507C = _archived("20250717002656", PRICING, "Mistral AI pricing")
P_2507D = _archived("20250725232501", PRICING, "Mistral AI pricing")
P_2507E = _archived("20250731223344", PRICING, "Mistral AI pricing")
P_2508 = _archived("20250827170951", PRICING, "Mistral AI pricing")
P_2509 = _archived("20250920150858", PRICING, "Mistral AI pricing")
P_2512A = _archived("20251203114738", PRICING, "Mistral AI pricing")
P_2512B = _archived("20251215151904", PRICING, "Mistral AI pricing")
P_2512C = _archived("20251230115055", PRICING, "Mistral AI pricing")
P_2603 = _archived("20260323180541", PRICING, "Mistral AI pricing")
P_2605 = _archived("20260509063839", PRICING, "Mistral AI pricing")

# Model cards used for specs and scores.
HF_MISTRAL_7B_V01 = _hf("Mistral-7B-v0.1")
HF_MISTRAL_7B_INSTRUCT_V01 = _hf("Mistral-7B-Instruct-v0.1")
HF_MISTRAL_7B_INSTRUCT_V02 = _hf("Mistral-7B-Instruct-v0.2")
HF_MISTRAL_7B_V03 = _hf("Mistral-7B-v0.3")
HF_MIXTRAL_8X7B = _hf("Mixtral-8x7B-v0.1")
HF_MIXTRAL_8X22B = _hf("Mixtral-8x22B-v0.1")
HF_MAMBA = _hf("Mamba-Codestral-7B-v0.1")
HF_MATHSTRAL = _hf("Mathstral-7B-v0.1")
HF_NEMO_BASE = _hf("Mistral-Nemo-Base-2407")
HF_LARGE_2407 = _hf("Mistral-Large-Instruct-2407")
HF_PIXTRAL_12B = _hf("Pixtral-12B-2409")
HF_PIXTRAL_12B_BASE = _hf("Pixtral-12B-Base-2409")
HF_MINISTRAL_8B = _hf("Ministral-8B-Instruct-2410")
HF_PIXTRAL_LARGE = _hf("Pixtral-Large-Instruct-2411")
HF_SMALL_3_BASE = _hf("Mistral-Small-24B-Base-2501")
HF_SMALL_3 = _hf("Mistral-Small-24B-Instruct-2501")
HF_SMALL_31_BASE = _hf("Mistral-Small-3.1-24B-Base-2503")
HF_SMALL_31 = _hf("Mistral-Small-3.1-24B-Instruct-2503")
HF_SMALL_32 = _hf("Mistral-Small-3.2-24B-Instruct-2506")
HF_DEVSTRAL_2505 = _hf("Devstral-Small-2505")
HF_DEVSTRAL_2507 = _hf("Devstral-Small-2507")
HF_MAGISTRAL_2506 = _hf("Magistral-Small-2506")
HF_MAGISTRAL_2507 = _hf("Magistral-Small-2507")
HF_MAGISTRAL_2509 = _hf("Magistral-Small-2509")
HF_LARGE_3_BASE = _hf("Mistral-Large-3-675B-Base-2512")
HF_MINISTRAL_3_14B = _hf("Ministral-3-14B-Instruct-2512")
HF_DEVSTRAL_2 = _hf("Devstral-2-123B-Instruct-2512")
HF_MEDIUM_35 = _hf("Mistral-Medium-3.5-128B")

T = (Modality.TEXT,)
TI = (Modality.TEXT, Modality.IMAGE)
TA = (Modality.TEXT, Modality.AUDIO)
OPEN = WeightsStatus.OPEN_WEIGHT
CLOSED = WeightsStatus.CLOSED
API = Availability.OFFICIAL_API
WEIGHTS = Availability.OFFICIAL_WEIGHTS
BOTH = Availability.OFFICIAL_API_AND_WEIGHTS
FRONTIER = ModelTier.FRONTIER
MID = ModelTier.MID_RANGE
LITE = ModelTier.LITE


def _usd(
    pricing_source: SourceReference,
    input_price: float,
    output_price: float,
    note: str | None = None,
    *,
    cached_input_price: float | None = None,
    condition: str = "Standard direct API price per 1 million tokens",
) -> ModelPricing:
    pricing = reported_pricing(pricing_source, input_price, cached_input_price, output_price, condition)
    return pricing.model_copy(update={"note": note}) if note else pricing


def _weights_only(card: SourceReference, licence: str) -> ModelPricing:
    return not_applicable_pricing(card, f"Weights-only release ({licence}); no Mistral API endpoint of its own.")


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
        provider_id="mistral",
        tier=tier,
        tier_reason=tier_reason,
        release_date=release_date,
        context_window_tokens=context_window_tokens,
        input_modalities=input_modalities,
        output_modalities=T,
        weights_status=weights_status,
        availability=availability,
        pricing=pricing,
        specification_source=specification_source,
        verified_at=STAGE_DATE,
        archived_at=STAGE_DATE,
    )


MODELS: tuple[ModelRecord, ...] = (
    # --- 2023 ---------------------------------------------------------------------------------
    _model(
        "mistral-7b-v0-1", "Mistral 7B v0.1", None, FRONTIER,
        "Mistral AI's first and only model family at release (September 2023), so its flagship; pretrained base, Apache 2.0.",
        date(2023, 9, 27), 8192, T, OPEN, WEIGHTS,
        _weights_only(HF_MISTRAL_7B_V01, "Apache 2.0"), MISTRAL_7B_PAPER,
    ),
    _model(
        "mistral-7b-instruct-v0-1", "Mistral 7B Instruct v0.1", None, FRONTIER,
        "Chat fine-tune of Mistral's only model family at release (September 2023), so its flagship; Apache 2.0.",
        date(2023, 9, 27), 8192, T, OPEN, WEIGHTS,
        _weights_only(HF_MISTRAL_7B_INSTRUCT_V01, "Apache 2.0"), MISTRAL_7B_PAPER,
    ),
    _model(
        "mixtral-8x7b-v0-1", "Mixtral 8x7B v0.1", None, MID,
        "Open sparse-MoE base model (46.7B total, 12.9B active), below the mistral-medium prototype at release (December 2023).",
        date(2023, 12, 11), 32768, T, OPEN, WEIGHTS,
        _weights_only(HF_MIXTRAL_8X7B, "Apache 2.0"), MIXTRAL_PAPER,
    ),
    _model(
        "mixtral-8x7b-instruct-v0-1", "Mixtral 8x7B Instruct v0.1", "open-mixtral-8x7b", MID,
        "Middle endpoint at release (December 2023): served as mistral-small, between mistral-tiny and mistral-medium; "
        "renamed open-mixtral-8x7b (aka mistral-small-2312) on 2024-02-26.",
        date(2023, 12, 11), 32_000, T, OPEN, BOTH,
        not_reported_pricing(
            P_DOCS_2312,
            "Launch price was published in EUR only: mistral-small 0.6€ input / 1.8€ output per 1M tokens (excl. VAT). "
            "First USD price, as open-mixtral-8x7b from March 2024: $0.7 / $0.7.",
        ),
        _docs("mixtral-8x7b-0-1", "Mixtral 8x7B"),
    ),
    _model(
        "mistral-7b-instruct-v0-2", "Mistral 7B Instruct v0.2", "mistral-tiny-2312", LITE,
        "Cheapest endpoint at release (December 2023): served as mistral-tiny; renamed open-mistral-7b on 2024-02-26.",
        date(2023, 12, 11), 32_000, T, OPEN, BOTH,
        not_reported_pricing(
            P_DOCS_2312,
            "Launch price was published in EUR only: mistral-tiny 0.14€ input / 0.42€ output per 1M tokens (excl. VAT). "
            "First USD price, as open-mistral-7b from March 2024: $0.25 / $0.25.",
        ),
        _docs("mistral-7b-0-2", "Mistral 7B 0.2"),
    ),
    _model(
        "mistral-medium-2312", "Mistral Medium 1.0 (23.12)", "mistral-medium-2312", FRONTIER,
        "Highest-quality endpoint at release (December 2023), served as mistral-medium (prototype model).",
        date(2023, 12, 11), 32_000, T, CLOSED, API,
        not_reported_pricing(
            P_DOCS_2312,
            "Launch price was published in EUR only: 2.5€ input / 7.5€ output per 1M tokens (excl. VAT). "
            "First USD price, from March 2024: $2.7 / $8.1.",
        ),
        _docs("mistral-medium-1-0-23-12", "Mistral Medium 1.0"),
    ),
    # --- 2024 ---------------------------------------------------------------------------------
    _model(
        "mistral-small-2402", "Mistral Small 1.0 (24.02)", "mistral-small-2402", LITE,
        "Low-latency, low-cost commercial model at release (February 2024), below Mistral Medium and Mistral Large.",
        date(2024, 2, 26), 32_000, T, CLOSED, API,
        _usd(P_DOCS_2403, 2.0, 6.0, "Cut to $1 / $3 by May 2024."),
        _docs("mistral-small-1-0-24-02", "Mistral Small 1.0"),
    ),
    _model(
        "mistral-large-2402", "Mistral Large 1.0 (24.02)", "mistral-large-2402", FRONTIER,
        "New flagship at release (February 2024).",
        date(2024, 2, 26), 32_000, T, CLOSED, API,
        _usd(P_DOCS_2403, 8.0, 24.0, "Cut to $4 / $12 by May 2024."),
        _docs("mistral-large-1-0-24-02", "Mistral Large 1.0"),
    ),
    _model(
        "mixtral-8x22b-v0-1", "Mixtral 8x22B v0.1", None, MID,
        "Open sparse-MoE base model (141B total, 39B active) below Mistral Large at release (April 2024).",
        date(2024, 4, 17), 64_000, T, OPEN, WEIGHTS,
        _weights_only(HF_MIXTRAL_8X22B, "Apache 2.0"), _docs("mixtral-8x22b-0-1-0-3", "Mixtral 8x22B"),
    ),
    _model(
        "mixtral-8x22b-instruct-v0-1", "Mixtral 8x22B Instruct v0.1", "open-mixtral-8x22b-2404", MID,
        "Most performant open model, below Mistral Large at release (April 2024); alias open-mixtral-8x22b.",
        date(2024, 4, 17), 64_000, T, OPEN, BOTH,
        _usd(P_TECH_2404, 2.0, 6.0),
        _docs("mixtral-8x22b-0-1-0-3", "Mixtral 8x22B"),
    ),
    _model(
        "mistral-7b-v0-3", "Mistral 7B v0.3", None, LITE,
        "Smallest open base model at release (May 2024; Hugging Face repository date 2024-05-22); v0.2 with a 32768-token vocabulary.",
        date(2024, 5, 22), 32_000, T, OPEN, WEIGHTS,
        _weights_only(HF_MISTRAL_7B_V03, "Apache 2.0"), _docs("mistral-7b-0-3", "Mistral 7B 0.3"),
    ),
    _model(
        "mistral-7b-instruct-v0-3", "Mistral 7B Instruct v0.3", "open-mistral-7b", LITE,
        "Cheapest endpoint at release (May 2024; Hugging Face repository date 2024-05-22); adds function calling.",
        date(2024, 5, 22), 32_000, T, OPEN, BOTH,
        _usd(P_TECH_2405, 0.25, 0.25, "Price listed for the open-mistral-7b endpoint, which the docs map to v0.3."),
        _docs("mistral-7b-0-3", "Mistral 7B 0.3"),
    ),
    _model(
        "codestral-2405", "Codestral 24.05", "codestral-2405", MID,
        "First dedicated 22B code model at release (May 2024), below Mistral Large; weights under the Mistral "
        "Non-Production License (MNPL).",
        date(2024, 5, 29), 32_000, T, OPEN, BOTH,
        _usd(P_TECH_2405, 1.0, 3.0, "Cut to $0.2 / $0.6 on 2024-09-17."),
        _docs("codestral-24-05", "Codestral 24.05"),
    ),
    _model(
        "codestral-mamba-7b-v0-1", "Codestral Mamba 7B v0.1", "open-codestral-mamba", LITE,
        "Small Mamba 2 research code model at release (July 2024); launched on la Plateforme as codestral-mamba-2407.",
        date(2024, 7, 16), 256_000, T, OPEN, BOTH,
        _usd(P_TECH_2407A, 0.25, 0.25, "Listed as codestral-mamba-latest."),
        _docs("codestral-mamba-7b-0-1", "Codestral Mamba 7B"),
    ),
    _model(
        "mathstral-7b-v0-1", "Mathstral 7B v0.1", None, LITE,
        "Small 7B STEM/math research model at release (July 2024).",
        date(2024, 7, 16), 32_000, T, OPEN, WEIGHTS,
        _weights_only(HF_MATHSTRAL, "Apache 2.0"), _docs("mathstral-7b-0-1", "Mathstral 7B"),
    ),
    _model(
        "mistral-nemo-base-2407", "Mistral NeMo Base 2407", None, LITE,
        "12B base model built with NVIDIA, the small end of the lineup at release (July 2024).",
        date(2024, 7, 18), 128_000, T, OPEN, WEIGHTS,
        _weights_only(HF_NEMO_BASE, "Apache 2.0"), HF_NEMO_BASE,
    ),
    _model(
        "mistral-nemo-instruct-2407", "Mistral NeMo Instruct 2407", "open-mistral-nemo-2407", LITE,
        "12B drop-in replacement for Mistral 7B, the small end of the lineup at release (July 2024).",
        date(2024, 7, 18), 128_000, T, OPEN, BOTH,
        _usd(P_TECH_2407A, 0.3, 0.3, "Cut to $0.15 / $0.15 on 2024-09-17."),
        _docs("mistral-nemo-12b-24-07", "Mistral NeMo"),
    ),
    _model(
        "mistral-large-2407", "Mistral Large 2.0 (24.07)", "mistral-large-2407", FRONTIER,
        "Flagship at release (July 2024); 123B weights under the Mistral Research License (MRL).",
        date(2024, 7, 24), 128_000, T, OPEN, BOTH,
        _usd(P_TECH_2407B, 3.0, 9.0, "Cut to $2 / $6 on 2024-09-17."),
        _docs("mistral-large-2-0-24-07", "Mistral Large 2.0"),
    ),
    _model(
        "pixtral-12b-2409", "Pixtral 12B (24.09)", "pixtral-12b-2409", LITE,
        "Small 12B vision model at release (September 2024), below Mistral Small and Large.",
        date(2024, 9, 17), 128_000, TI, OPEN, BOTH,
        _usd(P_TECH_2409, 0.15, 0.15),
        _docs("pixtral-12b-24-09", "Pixtral 12B"),
    ),
    _model(
        "pixtral-12b-base-2409", "Pixtral 12B Base (24.09)", None, LITE,
        "Pretrained base of the small 12B vision model, released after it (Hugging Face repository date 2024-10-17); "
        "lite tier at release.",
        date(2024, 10, 17), 128_000, TI, OPEN, WEIGHTS,
        _weights_only(HF_PIXTRAL_12B_BASE, "Apache 2.0"), _docs("pixtral-12b-24-09", "Pixtral 12B"),
    ),
    _model(
        "mistral-small-2409", "Mistral Small 2.0 (24.09)", "mistral-small-2409", MID,
        "22B mid-point between Mistral NeMo 12B and Mistral Large 2 at release (September 2024); weights under the MRL.",
        date(2024, 9, 17), 32_000, T, OPEN, BOTH,
        _usd(P_TECH_2409, 0.2, 0.6),
        _docs("mistral-small-2-0-24-09", "Mistral Small 2.0"),
    ),
    _model(
        "ministral-8b-2410", "Ministral 8B (24.10)", "ministral-8b-2410", LITE,
        "Edge model at release (October 2024); weights under the Mistral Research License.",
        date(2024, 10, 16), 128_000, T, OPEN, BOTH,
        _usd(P_TECH_2411A, 0.1, 0.1, "Listed as ministral-8b-latest."),
        _docs("ministral-8b-24-1", "Ministral 8B"),
    ),
    _model(
        "ministral-3b-2410", "Ministral 3B (24.10)", "ministral-3b-2410", LITE,
        "Smallest edge model at release (October 2024); API only.",
        date(2024, 10, 16), 128_000, T, CLOSED, API,
        _usd(P_TECH_2411A, 0.04, 0.04, "Listed as ministral-3b-latest."),
        _docs("ministral-3b-24-1", "Ministral 3B"),
    ),
    _model(
        "mistral-large-2411", "Mistral Large 2.1 (24.11)", "mistral-large-2411", FRONTIER,
        "Flagship text model at release (November 2024); weights under the MRL.",
        date(2024, 11, 18), 128_000, T, OPEN, BOTH,
        _usd(P_TECH_2411B, 2.0, 6.0, "Listed as Mistral Large 24.11 (mistral-large-latest)."),
        _docs("mistral-large-2-1-24-11", "Mistral Large 2.1"),
    ),
    _model(
        "pixtral-large-2411", "Pixtral Large (24.11)", "pixtral-large-2411", FRONTIER,
        "Frontier-class 124B multimodal flagship at release (November 2024); weights under the MRL.",
        date(2024, 11, 18), 128_000, TI, OPEN, BOTH,
        _usd(P_TECH_2411B, 2.0, 6.0, "Listed as pixtral-large-latest."),
        _docs("pixtral-large-24-11", "Pixtral Large"),
    ),
    # --- 2025 ---------------------------------------------------------------------------------
    _model(
        "codestral-2501", "Codestral 25.01", "codestral-2501", MID,
        "Dedicated code model below Mistral Large at release (January 2025); API only. The release notes give 128k "
        "context; the announcement table gives 256k (used here).",
        date(2025, 1, 13), 256_000, T, CLOSED, API,
        _usd(P_TECH_2501A, 0.3, 0.9, "Listed as Codestral (codestral-latest) two days after launch."),
        CODESTRAL_2501_POST,
    ),
    _model(
        "mistral-small-24b-base-2501", "Mistral Small 3 Base (25.01)", None, MID,
        "Pretrained 24B base released with Mistral Small 3, the middle of the lineup at release (January 2025).",
        date(2025, 1, 30), 32_000, T, OPEN, WEIGHTS,
        _weights_only(HF_SMALL_3_BASE, "Apache 2.0"), HF_SMALL_3_BASE,
    ),
    _model(
        "mistral-small-2501", "Mistral Small 3.0 (25.01)", "mistral-small-2501", MID,
        "24B latency-optimised model, the middle of the lineup at release (January 2025).",
        date(2025, 1, 30), 32_000, T, OPEN, BOTH,
        _usd(P_TECH_2501B, 0.1, 0.3, "Listed as Mistral Small 25.01 (mistral-small-latest)."),
        _docs("mistral-small-3-0-25-01", "Mistral Small 3.0"),
    ),
    _model(
        "mistral-saba-2502", "Mistral Saba (25.02)", "mistral-saba-2502", MID,
        "24B regional model for the Middle East and South Asia at release (February 2025); alias mistral-saba-latest.",
        date(2025, 2, 17), 32_000, T, CLOSED, API,
        _usd(P_2505, 0.2, 0.6, "Earliest archived pricing page after launch with API prices (May 2025)."),
        _docs("mistral-saba-25-02", "Mistral Saba"),
    ),
    _model(
        "mistral-small-3-1-24b-base-2503", "Mistral Small 3.1 Base (25.03)", None, MID,
        "Pretrained base released with Mistral Small 3.1, the middle of the lineup at release (March 2025).",
        date(2025, 3, 17), 128_000, TI, OPEN, WEIGHTS,
        _weights_only(HF_SMALL_31_BASE, "Apache 2.0"), HF_SMALL_31_BASE,
    ),
    _model(
        "mistral-small-2503", "Mistral Small 3.1 (25.03)", "mistral-small-2503", MID,
        "24B multimodal small model, the middle of the lineup at release (March 2025).",
        date(2025, 3, 17), 128_000, TI, OPEN, BOTH,
        _usd(P_2505, 0.1, 0.3, "Earliest archived pricing page after launch with API prices (May 2025)."),
        _docs("mistral-small-3-1-25-03", "Mistral Small 3.1"),
    ),
    _model(
        "mistral-medium-2505", "Mistral Medium 3 (25.05)", "mistral-medium-2505", FRONTIER,
        "Described as Mistral's frontier-class multimodal model at release (May 2025).",
        date(2025, 5, 7), 128_000, TI, CLOSED, API,
        _usd(P_2505, 0.4, 2.0, "Listed as Mistral Medium 3 (mistral-medium-latest)."),
        _docs("mistral-medium-3-25-05", "Mistral Medium 3"),
    ),
    _model(
        "devstral-small-2505", "Devstral Small 1.0 (25.05)", "devstral-small-2505", MID,
        "24B open agentic coding model, mid-range at release (May 2025).",
        date(2025, 5, 21), 128_000, T, OPEN, BOTH,
        _usd(P_2505, 0.1, 0.3, "Listed as Devstral."),
        _docs("devstral-small-1-0-25-05", "Devstral Small 1.0"),
    ),
    _model(
        "magistral-medium-2506", "Magistral Medium 1.0 (25.06)", "magistral-medium-2506", FRONTIER,
        "First frontier-class reasoning model at release (June 2025).",
        date(2025, 6, 10), 40_000, T, CLOSED, API,
        _usd(P_2506, 2.0, 5.0, "Listed as Magistral Medium (Preview)."),
        _docs("magistral-medium-1-0-25-06", "Magistral Medium 1.0"),
    ),
    _model(
        "magistral-small-2506", "Magistral Small 1.0 (25.06)", "magistral-small-2506", MID,
        "24B open reasoning model below Magistral Medium at release (June 2025).",
        date(2025, 6, 10), 40_000, T, OPEN, BOTH,
        _usd(P_2506, 0.5, 1.5, "Listed as Magistral Small."),
        _docs("magistral-small-1-0-25-06", "Magistral Small 1.0"),
    ),
    _model(
        "mistral-small-2506", "Mistral Small 3.2 (25.06)", "mistral-small-2506", MID,
        "24B multimodal small model, the middle of the lineup at release (June 2025); on the API from 2025-06-23.",
        date(2025, 6, 20), 128_000, TI, OPEN, BOTH,
        _usd(P_2507A, 0.1, 0.3),
        _docs("mistral-small-3-2-25-06", "Mistral Small 3.2"),
    ),
    _model(
        "devstral-small-2507", "Devstral Small 1.1 (25.07)", "devstral-small-2507", MID,
        "24B open agentic coding model below Devstral Medium at release (July 2025).",
        date(2025, 7, 10), 128_000, T, OPEN, BOTH,
        _usd(P_2507B, 0.1, 0.3, "Listed as Devstral Small."),
        _docs("devstral-small-1-1-25-07", "Devstral Small 1.1"),
    ),
    _model(
        "devstral-medium-2507", "Devstral Medium 1.0 (25.07)", "devstral-medium-2507", FRONTIER,
        "Mistral's top agentic coding model at release (July 2025); API only.",
        date(2025, 7, 10), 128_000, T, CLOSED, API,
        _usd(P_2507B, 0.4, 2.0, "Listed as Devstral Medium."),
        _docs("devstral-medium-1-0-25-07", "Devstral Medium 1.0"),
    ),
    _model(
        "voxtral-small-2507", "Voxtral Small (25.07)", "voxtral-small-2507", MID,
        "24B speech-understanding chat model, the larger Voxtral at release (July 2025).",
        date(2025, 7, 15), 32_000, TA, OPEN, BOTH,
        _usd(
            P_2507C, 0.1, 0.3, "Audio input is billed separately at $0.004 per minute.",
            condition="Text input and output price per 1 million tokens",
        ),
        _docs("voxtral-small-25-07", "Voxtral Small"),
    ),
    _model(
        "voxtral-mini-2507", "Voxtral Mini (25.07)", "voxtral-mini-2507", LITE,
        "3B speech-understanding model for local and edge use at release (July 2025).",
        date(2025, 7, 15), 32_000, TA, OPEN, BOTH,
        _usd(
            P_2507C, 0.04, 0.04, "Audio input is billed separately at $0.001 per minute.",
            condition="Text input and output price per 1 million tokens",
        ),
        _docs("voxtral-mini-25-07", "Voxtral Mini"),
    ),
    _model(
        "magistral-medium-2507", "Magistral Medium 1.1 (25.07)", "magistral-medium-2507", FRONTIER,
        "Frontier-class reasoning model at release (July 2025).",
        date(2025, 7, 24), 40_000, T, CLOSED, API,
        _usd(P_2507D, 2.0, 5.0, "Listed as Magistral Medium (magistral-medium-latest)."),
        _docs("magistral-medium-1-1-25-07", "Magistral Medium 1.1"),
    ),
    _model(
        "magistral-small-2507", "Magistral Small 1.1 (25.07)", "magistral-small-2507", MID,
        "24B open reasoning model below Magistral Medium at release (July 2025).",
        date(2025, 7, 24), 40_000, T, OPEN, BOTH,
        _usd(P_2507D, 0.5, 1.5, "Listed as Magistral Small (magistral-small-latest)."),
        _docs("magistral-small-1-1-25-07", "Magistral Small 1.1"),
    ),
    _model(
        "codestral-2508", "Codestral 25.08", "codestral-2508", MID,
        "Low-latency code-completion model below the Medium line at release (July 2025); API only.",
        date(2025, 7, 30), 128_000, T, CLOSED, API,
        _usd(P_2507E, 0.3, 0.9, "Listed as Codestral (codestral-latest)."),
        _docs("codestral-25-08", "Codestral"),
    ),
    _model(
        "mistral-medium-2508", "Mistral Medium 3.1 (25.08)", "mistral-medium-2508", FRONTIER,
        "Frontier-class multimodal model at release (August 2025).",
        date(2025, 8, 12), 128_000, TI, CLOSED, API,
        not_reported_pricing(
            P_2508,
            "The pricing page after launch still lists only 'Mistral Medium 3' (mistral-medium-latest) at $0.4 / $2; "
            "no price is shown for Medium 3.1 by name.",
        ),
        _docs("mistral-medium-3-1-25-08", "Mistral Medium 3.1"),
    ),
    _model(
        "magistral-medium-2509", "Magistral Medium 1.2 (25.09)", "magistral-medium-2509", FRONTIER,
        "Frontier-class multimodal reasoning model at release (September 2025).",
        date(2025, 9, 17), 128_000, TI, CLOSED, API,
        _usd(P_2509, 2.0, 5.0, "Listed as Magistral Medium (magistral-medium-latest)."),
        _docs("magistral-medium-1-2-25-09", "Magistral Medium 1.2"),
    ),
    _model(
        "magistral-small-2509", "Magistral Small 1.2 (25.09)", "magistral-small-2509", MID,
        "24B open multimodal reasoning model below Magistral Medium at release (September 2025).",
        date(2025, 9, 17), 128_000, TI, OPEN, BOTH,
        _usd(P_2509, 0.5, 1.5, "Listed as Magistral Small (magistral-small-latest)."),
        _docs("magistral-small-1-2-25-09", "Magistral Small 1.2"),
    ),
    _model(
        "mistral-large-3-675b-base-2512", "Mistral Large 3 Base (25.12)", None, FRONTIER,
        "Pretrained base of Mistral's most capable model at release (December 2025); 675B total, 41B active.",
        date(2025, 12, 2), 256_000, TI, OPEN, WEIGHTS,
        _weights_only(HF_LARGE_3_BASE, "Apache 2.0"), HF_LARGE_3_BASE,
    ),
    _model(
        "mistral-large-2512", "Mistral Large 3 (25.12)", "mistral-large-2512", FRONTIER,
        "Mistral's most capable model at release (December 2025); open-weight multimodal MoE, Apache 2.0.",
        date(2025, 12, 2), 256_000, TI, OPEN, BOTH,
        _usd(P_2512A, 0.5, 1.5, "Listed as Mistral Large 3 (mistral-large-latest)."),
        _docs("mistral-large-3-25-12", "Mistral Large 3"),
    ),
    *(
        _model(
            f"ministral-3-{size}b-base-2512", f"Ministral 3 {size}B Base (25.12)", None, LITE,
            f"Pretrained {size}B base of the Ministral 3 edge lineup at release (December 2025).",
            date(2025, 12, 2), 256_000, TI, OPEN, WEIGHTS,
            _weights_only(_hf(f"Ministral-3-{size}B-Base-2512"), "Apache 2.0"), _hf(f"Ministral-3-{size}B-Base-2512"),
        )
        for size in (3, 8, 14)
    ),
    *(
        _model(
            f"ministral-3-{size}b-reasoning-2512", f"Ministral 3 {size}B Reasoning (25.12)", None, LITE,
            f"Reasoning variant of the {size}B Ministral 3 edge model at release (December 2025).",
            date(2025, 12, 2), 256_000, TI, OPEN, WEIGHTS,
            _weights_only(_hf(f"Ministral-3-{size}B-Reasoning-2512"), "Apache 2.0"),
            _hf(f"Ministral-3-{size}B-Reasoning-2512"),
        )
        for size in (3, 8, 14)
    ),
    *(
        _model(
            f"ministral-{size}b-2512", f"Ministral 3 {size}B Instruct (25.12)", f"ministral-{size}b-2512", LITE,
            f"{size}B instruct model of the Ministral 3 edge lineup at release (December 2025).",
            date(2025, 12, 2), 256_000, TI, OPEN, BOTH,
            _usd(P_2512A, price, price, f"Listed as Ministral 3 - {size}B (ministral-{size}b-latest)."),
            _docs(f"ministral-3-{size}b-25-12", f"Ministral 3 ({size}B)"),
        )
        for size, price in ((3, 0.1), (8, 0.15), (14, 0.2))
    ),
    _model(
        "devstral-2512", "Devstral 2 (25.12)", "devstral-2512", FRONTIER,
        "123B frontier open-weight coding agent model at release (December 2025); modified MIT license.",
        date(2025, 12, 9), 256_000, T, OPEN, BOTH,
        not_reported_pricing(
            P_2512B,
            "Free on the API at launch; the announcement gives $0.40 / $2.00 per 1M tokens after the free period, "
            "which ended on 2026-01-27 (release notes).",
        ),
        _docs("devstral-2-25-12", "Devstral 2"),
    ),
    _model(
        "devstral-small-2512", "Devstral Small 2 (25.12)", "labs-devstral-small-2512", MID,
        "24B open coding agent model below Devstral 2 at release (December 2025); Labs API id.",
        date(2025, 12, 9), 256_000, T, OPEN, BOTH,
        not_reported_pricing(
            P_2512B, "Free on the API at launch; the announcement gives $0.10 / $0.30 per 1M tokens after the free period."
        ),
        _docs("devstral-small-2-25-12", "Devstral Small 2"),
    ),
    _model(
        "mistral-small-creative-2512", "Mistral Small Creative (25.12)", "labs-mistral-small-creative", MID,
        "Small-line creative-writing fine-tune at release (December 2025); experimental Labs model, API only.",
        date(2025, 12, 16), 32_000, T, CLOSED, API,
        _usd(P_2512C, 0.1, 0.3),
        _docs("mistral-small-creative-25-12", "Mistral Small Creative"),
    ),
    # --- 2026 ---------------------------------------------------------------------------------
    _model(
        "mistral-small-2603", "Mistral Small 4 (26.03)", "mistral-small-2603", MID,
        "Small line at release (March 2026): 119B-total / 6B-active hybrid reasoning MoE below Medium and Large.",
        date(2026, 3, 16), 256_000, TI, OPEN, BOTH,
        _usd(P_2603, 0.15, 0.6, "Listed as Mistral Small 4 (mistral-small-latest)."),
        _docs("mistral-small-4-0-26-03", "Mistral Small 4"),
    ),
    _model(
        "leanstral-2603", "Leanstral (26.03)", "labs-leanstral-2603", MID,
        "Specialist Lean 4 proof-engineering agent (119B total, 6.5B active) at release (March 2026); Labs API id.",
        date(2026, 3, 16), 256_000, T, OPEN, BOTH,
        not_reported_pricing(P_2603, "Free API endpoint at launch (listed as 'Free'); weights under Apache 2.0."),
        _docs("leanstral-26-03", "Leanstral"),
    ),
    _model(
        "mistral-medium-3-5", "Mistral Medium 3.5 (26.04)", "mistral-medium-3-5", FRONTIER,
        "Described as a new flagship, frontier-class 128B dense model at release (April 2026); weights under a "
        "modified MIT license.",
        date(2026, 4, 28), 256_000, TI, OPEN, BOTH,
        _usd(P_2605, 1.5, 7.5, "Listed as Mistral Medium 3.5 (mistral-medium-latest)."),
        _docs("mistral-medium-3-5-26-04", "Mistral Medium 3.5"),
    ),
    _model(
        "leanstral-1-5", "Leanstral 1.5", "labs-leanstral-1-5", MID,
        "Specialist Lean 4 proof-engineering model (119B total, 6B active) at release (July 2026); Labs API id.",
        date(2026, 7, 2), 256_000, T, OPEN, BOTH,
        not_reported_pricing(LEANSTRAL_15_POST, "Released with a free API; weights under Apache 2.0."),
        _docs("leanstral-1-5", "Leanstral 1.5"),
    ),
    _model(
        "mistral-large-4-0", "Mistral Large 4 (26.10)", "mistral-large-4-0", FRONTIER,
        "Largest and most capable Mistral model at release (October 2026): 1T-total / 52B-active multimodal MoE; "
        "public preview 2026-10-06, weights 2026-10-29.",
        date(2026, 10, 6), 1_000_000, TI, OPEN, BOTH,
        _usd(
            LARGE_4_OSS_POST, 0.7, 2.1,
            "Price stated at the weights release (2026-10-29). The preview launch on 2026-10-06 carried 50% off for "
            "two weeks (release notes), with no figure given.",
            cached_input_price=0.07,
        ),
        _docs("mistral-large-4-0", "Mistral Large 4"),
    ),
)


def _s(model_id: str, benchmark_id: str, value: float, score_source: SourceReference, *setup: tuple[str, str]) -> BenchmarkScore:
    return BenchmarkScore(
        model_id=model_id,
        benchmark_id=benchmark_id,
        value=value,
        setup=tuple(SetupDetail(label=label, value=detail) for label, detail in setup),
        source=score_source,
    )


ZERO = ("Shots", "0-shot")
FIVE = ("Shots", "5-shot")
NOT_STATED = ("Setup", "Not stated on the page")
GPT4O_JUDGE = ("Judge", "GPT-4o")


def _paper_base(model_id: str, paper: SourceReference, values: dict[str, float], extra: dict[str, tuple[str, str]]) -> tuple[BenchmarkScore, ...]:
    setups = {
        "mmlu": (FIVE,),
        "hellaswag": (ZERO,),
        "winogrande": (ZERO,),
        "piqa": (ZERO,),
        "arc-challenge": (ZERO,),
        "natural-questions": (FIVE,),
        "triviaqa": (FIVE, ("Context", "No Wikipedia context")),
        "humaneval": (ZERO, ("Metric", "pass@1")),
        "mbpp": (("Shots", "3-shot"), ("Subset", "Hand-verified")),
        "math": (("Shots", "4-shot"), ("Voting", "maj@4")),
        "gsm8k": (("Shots", "8-shot"), ("Voting", "maj@8")),
    }
    return tuple(
        _s(model_id, bench, value, paper, *setups[bench], *((extra[bench],) if bench in extra else ()))
        for bench, value in values.items()
    )


def _docs_2402(model_id: str, values: tuple[float, ...]) -> tuple[BenchmarkScore, ...]:
    benches = (
        ("mmlu", NOT_STATED),
        ("hellaswag", ("Shots", "10-shot")),
        ("winogrande", FIVE),
        ("arc-challenge", ("Shots", "25-shot")),
        ("triviaqa", FIVE),
        ("humaneval", ("Metric", "pass@1")),
        ("mbpp", ("Metric", "pass@1")),
    )
    return tuple(_s(model_id, b, v, DOCS_ENDPOINTS_2402, setup) for (b, setup), v in zip(benches, values, strict=True))


def _magistral(model_id: str, card: SourceReference, values: tuple[float, float, float, float]) -> tuple[BenchmarkScore, ...]:
    benches = (
        ("aime-2024", ("Metric", "pass@1")),
        ("aime-2025", ("Metric", "pass@1")),
        ("gpqa-diamond", NOT_STATED),
        ("livecodebench", ("Version", "v5")),
    )
    return tuple(_s(model_id, b, v, card, setup) for (b, setup), v in zip(benches, values, strict=True))


def _ministral_3(size: int, reasoning: tuple[float, ...], instruct: tuple[float, ...], base: tuple[float, ...]) -> tuple[BenchmarkScore, ...]:
    card = HF_MINISTRAL_3_14B
    r_id, i_id, b_id = f"ministral-3-{size}b-reasoning-2512", f"ministral-{size}b-2512", f"ministral-3-{size}b-base-2512"
    return (
        _s(r_id, "aime-2025", reasoning[0], card, NOT_STATED),
        _s(r_id, "aime-2024", reasoning[1], card, NOT_STATED),
        _s(r_id, "gpqa-diamond", reasoning[2], card, NOT_STATED),
        _s(r_id, "livecodebench", reasoning[3], card, NOT_STATED),
        _s(i_id, "arena-hard", instruct[0], card, ("Version", "Not stated; reported as a 0-1 fraction")),
        _s(i_id, "math", instruct[1], card, ("Voting", "maj@1")),
        _s(b_id, "math", base[0], card, ("Shots", "2-shot"), ("Prompting", "CoT")),
        _s(b_id, "agieval", base[1], card, FIVE),
        _s(b_id, "mmlu-redux", base[2], card, FIVE),
        _s(b_id, "mmlu", base[3], card, FIVE),
        _s(b_id, "triviaqa", base[4], card, FIVE),
    )


SCORES: tuple[BenchmarkScore, ...] = (
    # Mistral 7B paper, Table 2 (pretrained) and Table 3 (chat).
    *_paper_base(
        "mistral-7b-v0-1", MISTRAL_7B_PAPER,
        {"mmlu": 60.1, "hellaswag": 81.3, "winogrande": 75.3, "piqa": 83.0, "arc-challenge": 55.5,
         "natural-questions": 28.8, "triviaqa": 69.9, "humaneval": 30.5, "mbpp": 47.5, "math": 13.1, "gsm8k": 52.2},
        {},
    ),
    _s("mistral-7b-instruct-v0-1", "mt-bench", 6.84, MISTRAL_7B_PAPER, ("Reported", "6.84 +/- 0.07")),
    # Mixtral paper, Table 2 (pretrained), Table 3 and section 4 (instruct).
    *_paper_base(
        "mixtral-8x7b-v0-1", MIXTRAL_PAPER,
        {"mmlu": 70.6, "hellaswag": 84.4, "winogrande": 77.2, "piqa": 83.6, "arc-challenge": 59.7,
         "natural-questions": 30.6, "triviaqa": 71.5, "humaneval": 40.2, "mbpp": 60.7, "math": 28.4, "gsm8k": 74.4},
        {
            "hellaswag": ("Also reported", "86.7 (10-shot, Table 3)"),
            "winogrande": ("Also reported", "81.2 (5-shot, Table 3)"),
            "arc-challenge": ("Also reported", "85.8 (25-shot, Table 3)"),
            "gsm8k": ("Also reported", "58.4 (5-shot, Table 3)"),
        },
    ),
    _s("mixtral-8x7b-instruct-v0-1", "mt-bench", 8.30, MIXTRAL_PAPER, ("Benchmark", "MT-Bench, instruct model (Table 3)"),
       ("Also reported", "8.3 (La Plateforme announcement)")),
    _s("mistral-7b-instruct-v0-2", "mt-bench", 7.6, LA_PLATEFORME_POST, ("Endpoint", "mistral-tiny")),
    _s("mistral-medium-2312", "mt-bench", 8.6, LA_PLATEFORME_POST, ("Endpoint", "mistral-medium")),
    # Docs benchmark tables, February 2024.
    *_docs_2402("mistral-small-2402", (72.2, 86.9, 84.7, 86.9, 79.5, 44.5, 61.5)),
    *_docs_2402("mistral-medium-2312", (75.3, 88.0, 88.0, 89.9, 81.1, 38.4, 62.3)),
    *_docs_2402("mistral-large-2402", (81.2, 89.2, 86.7, 94.0, 82.7, 45.1, 73.2)),
    # Mixtral 8x22B release post (instruct).
    _s("mixtral-8x22b-instruct-v0-1", "gsm8k", 90.8, MIXTRAL_8X22B_POST, ("Voting", "maj@8")),
    _s("mixtral-8x22b-instruct-v0-1", "math", 44.6, MIXTRAL_8X22B_POST, ("Voting", "maj@4")),
    # Codestral 24.05 and 25.01 (Codestral 25.01 announcement table).
    _s("codestral-2405", "humaneval", 81.1, CODESTRAL_2501_POST, ("Metric", "pass@1"), ("Language", "Python")),
    _s("codestral-2405", "mbpp", 78.2, CODESTRAL_2501_POST, NOT_STATED),
    _s("codestral-2405", "livecodebench", 31.5, CODESTRAL_2501_POST, NOT_STATED),
    _s("codestral-2501", "humaneval", 86.6, CODESTRAL_2501_POST, ("Metric", "pass@1"), ("Language", "Python")),
    _s("codestral-2501", "mbpp", 80.2, CODESTRAL_2501_POST, NOT_STATED),
    _s("codestral-2501", "livecodebench", 37.9, CODESTRAL_2501_POST, NOT_STATED),
    # Codestral Mamba model card.
    _s("codestral-mamba-7b-v0-1", "humaneval", 75.0, HF_MAMBA, NOT_STATED),
    _s("codestral-mamba-7b-v0-1", "mbpp", 68.5, HF_MAMBA, NOT_STATED),
    # Mathstral model card and release post.
    _s("mathstral-7b-v0-1", "math", 56.6, HF_MATHSTRAL, ("Voting", "Single answer"),
       ("Also reported", "68.37 (majority voting); 74.59 (reward model over 64 candidates), release post")),
    _s("mathstral-7b-v0-1", "gsm8k", 77.1, HF_MATHSTRAL, ("Shots", "8-shot")),
    _s("mathstral-7b-v0-1", "mmlu", 63.47, MATHSTRAL_POST, NOT_STATED),
    # Mistral NeMo base model card.
    _s("mistral-nemo-base-2407", "hellaswag", 83.5, HF_NEMO_BASE, ZERO),
    _s("mistral-nemo-base-2407", "winogrande", 76.8, HF_NEMO_BASE, ZERO),
    _s("mistral-nemo-base-2407", "mmlu", 68.0, HF_NEMO_BASE, FIVE),
    _s("mistral-nemo-base-2407", "triviaqa", 73.8, HF_NEMO_BASE, FIVE),
    _s("mistral-nemo-base-2407", "natural-questions", 31.2, HF_NEMO_BASE, FIVE),
    # Mistral Large 2 model card.
    _s("mistral-large-2407", "mt-bench", 8.63, HF_LARGE_2407, ("Benchmark", "MT Bench (instruction benchmarks)")),
    _s("mistral-large-2407", "arena-hard", 73.2, HF_LARGE_2407, ("Benchmark", "Arena Hard (instruction benchmarks)")),
    _s("mistral-large-2407", "humaneval", 92.0, HF_LARGE_2407, ("Benchmark", "Human Eval")),
    _s("mistral-large-2407", "humaneval-plus", 87.0, HF_LARGE_2407, ("Benchmark", "Human Eval Plus")),
    _s("mistral-large-2407", "mbpp", 80.0, HF_LARGE_2407, ("Benchmark", "MBPP Base")),
    _s("mistral-large-2407", "mbpp-plus", 69.0, HF_LARGE_2407, ("Benchmark", "MBPP Plus")),
    _s("mistral-large-2407", "gsm8k", 93.0, HF_LARGE_2407, NOT_STATED),
    _s("mistral-large-2407", "math", 70.0, HF_LARGE_2407, ("Shots", "0-shot, no CoT"),
       ("Also reported", "71.5 (0-shot, CoT)")),
    # Pixtral 12B model card.
    _s("pixtral-12b-2409", "mmmu", 52.5, HF_PIXTRAL_12B, ("Prompting", "CoT")),
    _s("pixtral-12b-2409", "mathvista", 58.0, HF_PIXTRAL_12B, ("Prompting", "CoT")),
    _s("pixtral-12b-2409", "chartqa", 81.8, HF_PIXTRAL_12B, ("Prompting", "CoT")),
    _s("pixtral-12b-2409", "docvqa", 90.7, HF_PIXTRAL_12B, ("Metric", "ANLS")),
    _s("pixtral-12b-2409", "mt-bench", 7.68, HF_PIXTRAL_12B, ("Benchmark", "Text MT-Bench")),
    _s("pixtral-12b-2409", "ifeval", 61.3, HF_PIXTRAL_12B, ("Benchmark", "Text IF-Eval")),
    _s("pixtral-12b-2409", "mmlu", 69.2, HF_PIXTRAL_12B, FIVE),
    _s("pixtral-12b-2409", "math", 48.1, HF_PIXTRAL_12B, ("Metric", "pass@1")),
    _s("pixtral-12b-2409", "humaneval", 72.0, HF_PIXTRAL_12B, ("Metric", "pass@1")),
    # Ministral 8B model card: instruct tables (Ministral 8B, Ministral 3B, Mistral 7B Instruct v0.3).
    *(
        score
        for model_id, mt, arena, mbpp, humaneval, math in (
            ("ministral-8b-2410", 8.3, 70.9, 70.0, 76.8, 54.5),
            ("ministral-3b-2410", 8.1, 64.3, 67.7, 77.4, 51.7),
            ("mistral-7b-instruct-v0-3", 6.7, 44.3, 50.2, 38.4, 13.2),
        )
        for score in (
            _s(model_id, "mt-bench", mt, HF_MINISTRAL_8B, GPT4O_JUDGE),
            _s(model_id, "arena-hard", arena, HF_MINISTRAL_8B, GPT4O_JUDGE),
            _s(model_id, "mbpp", mbpp, HF_MINISTRAL_8B, ("Metric", "pass@1")),
            _s(model_id, "humaneval", humaneval, HF_MINISTRAL_8B, ("Metric", "pass@1")),
            _s(model_id, "math", math, HF_MINISTRAL_8B, ("Voting", "maj@1")),
        )
    ),
    # Pixtral Large model card.
    _s("pixtral-large-2411", "mathvista", 69.4, HF_PIXTRAL_LARGE, ("Prompting", "CoT")),
    _s("pixtral-large-2411", "mmmu", 64.0, HF_PIXTRAL_LARGE, ("Prompting", "CoT")),
    _s("pixtral-large-2411", "chartqa", 88.1, HF_PIXTRAL_LARGE, ("Prompting", "CoT")),
    _s("pixtral-large-2411", "docvqa", 93.3, HF_PIXTRAL_LARGE, ("Metric", "ANLS")),
    _s("pixtral-large-2411", "ai2d", 93.8, HF_PIXTRAL_LARGE, ("Variant", "BBox")),
    # Mistral Small 3 model cards.
    _s("mistral-small-24b-base-2501", "mmlu", 80.73, HF_SMALL_3_BASE, FIVE),
    _s("mistral-small-24b-base-2501", "mmlu-pro", 54.37, HF_SMALL_3_BASE, FIVE, ("Prompting", "CoT")),
    _s("mistral-small-24b-base-2501", "triviaqa", 80.32, HF_SMALL_3_BASE, FIVE, ("Also reported", "76.6 (5-shot, second TriviaQA row)")),
    _s("mistral-small-24b-base-2501", "arc-challenge", 91.29, HF_SMALL_3_BASE, ZERO),
    _s("mistral-small-24b-base-2501", "mbpp", 69.64, HF_SMALL_3_BASE, ("Metric", "pass@1")),
    _s("mistral-small-24b-base-2501", "gsm8k", 80.73, HF_SMALL_3_BASE, FIVE, ("Voting", "maj@1")),
    _s("mistral-small-24b-base-2501", "math", 45.98, HF_SMALL_3_BASE, ("Shots", "4-shot"), ("Voting", "Majority")),
    _s("mistral-small-24b-base-2501", "agieval", 65.80, HF_SMALL_3_BASE, NOT_STATED),
    _s("mistral-small-2501", "mmlu-pro", 66.3, HF_SMALL_3, FIVE, ("Prompting", "CoT")),
    _s("mistral-small-2501", "humaneval", 84.8, HF_SMALL_3, ("Metric", "pass@1")),
    _s("mistral-small-2501", "math", 70.6, HF_SMALL_3, ("Benchmark", "math_instruct")),
    _s("mistral-small-2501", "mt-bench", 8.35, HF_SMALL_3, ("Benchmark", "mtbench_dev")),
    _s("mistral-small-2501", "arena-hard", 87.3, HF_SMALL_3, ("Reported", "0.873")),
    _s("mistral-small-2501", "ifeval", 82.9, HF_SMALL_3, ("Reported", "0.829")),
    # Mistral Small 3.1 model cards.
    _s("mistral-small-3-1-24b-base-2503", "mmlu", 81.01, HF_SMALL_31_BASE, FIVE),
    _s("mistral-small-3-1-24b-base-2503", "mmlu-pro", 56.03, HF_SMALL_31_BASE, FIVE, ("Prompting", "CoT")),
    _s("mistral-small-3-1-24b-base-2503", "triviaqa", 80.50, HF_SMALL_31_BASE, NOT_STATED),
    _s("mistral-small-3-1-24b-base-2503", "mmmu", 59.27, HF_SMALL_31_BASE, NOT_STATED),
    _s("mistral-small-2503", "mmlu", 80.62, HF_SMALL_31, NOT_STATED),
    _s("mistral-small-2503", "mmlu-pro", 66.76, HF_SMALL_31, FIVE, ("Prompting", "CoT")),
    _s("mistral-small-2503", "math", 69.30, HF_SMALL_31, NOT_STATED),
    _s("mistral-small-2503", "gpqa-diamond", 45.96, HF_SMALL_31, FIVE, ("Prompting", "CoT")),
    _s("mistral-small-2503", "mbpp", 74.71, HF_SMALL_31, NOT_STATED),
    _s("mistral-small-2503", "humaneval", 88.41, HF_SMALL_31, NOT_STATED),
    _s("mistral-small-2503", "simpleqa", 10.43, HF_SMALL_31, ("Metric", "TotalAcc")),
    _s("mistral-small-2503", "mmmu", 64.00, HF_SMALL_31, NOT_STATED),
    _s("mistral-small-2503", "mmmu-pro", 49.25, HF_SMALL_31, NOT_STATED),
    _s("mistral-small-2503", "mathvista", 68.91, HF_SMALL_31, NOT_STATED),
    _s("mistral-small-2503", "chartqa", 86.24, HF_SMALL_31, NOT_STATED),
    _s("mistral-small-2503", "docvqa", 94.08, HF_SMALL_31, NOT_STATED),
    _s("mistral-small-2503", "ai2d", 93.72, HF_SMALL_31, NOT_STATED),
    _s("mistral-small-2503", "ruler", 93.96, HF_SMALL_31, ("Context length", "32K"), ("Also reported", "81.20 (RULER 128K)")),
    # Mistral Small 3.2 model card.
    _s("mistral-small-2506", "mmlu", 80.50, HF_SMALL_32, NOT_STATED),
    _s("mistral-small-2506", "mmlu-pro", 69.06, HF_SMALL_32, FIVE, ("Prompting", "CoT")),
    _s("mistral-small-2506", "math", 69.42, HF_SMALL_32, NOT_STATED),
    _s("mistral-small-2506", "gpqa-diamond", 46.13, HF_SMALL_32, FIVE, ("Prompting", "CoT")),
    _s("mistral-small-2506", "simpleqa", 12.10, HF_SMALL_32, ("Metric", "TotalAcc")),
    _s("mistral-small-2506", "mmmu", 62.50, HF_SMALL_32, NOT_STATED),
    _s("mistral-small-2506", "mathvista", 67.09, HF_SMALL_32, NOT_STATED),
    _s("mistral-small-2506", "chartqa", 87.4, HF_SMALL_32, NOT_STATED),
    _s("mistral-small-2506", "docvqa", 94.86, HF_SMALL_32, NOT_STATED),
    _s("mistral-small-2506", "ai2d", 92.91, HF_SMALL_32, NOT_STATED),
    # Devstral (SWE-bench Verified).
    _s("devstral-small-2505", "swe-bench-verified", 46.8, HF_DEVSTRAL_2505, ("Scaffold", "OpenHands")),
    _s("devstral-small-2507", "swe-bench-verified", 53.6, HF_DEVSTRAL_2507, ("Scaffold", "OpenHands")),
    _s("devstral-medium-2507", "swe-bench-verified", 61.6, DEVSTRAL_2507_POST, NOT_STATED),
    _s("devstral-2512", "swe-bench-verified", 72.2, HF_DEVSTRAL_2, NOT_STATED),
    _s("devstral-small-2512", "swe-bench-verified", 68.0, HF_DEVSTRAL_2, NOT_STATED),
    # Magistral model cards.
    *_magistral("magistral-medium-2506", HF_MAGISTRAL_2506, (73.59, 64.95, 70.83, 59.36)),
    *_magistral("magistral-small-2506", HF_MAGISTRAL_2506, (70.68, 62.76, 68.18, 55.84)),
    *_magistral("magistral-medium-2507", HF_MAGISTRAL_2507, (72.03, 60.99, 71.46, 59.35)),
    *_magistral("magistral-small-2507", HF_MAGISTRAL_2507, (70.52, 62.03, 65.78, 59.17)),
    *_magistral("magistral-medium-2509", HF_MAGISTRAL_2509, (91.82, 83.48, 76.26, 75.00)),
    *_magistral("magistral-small-2509", HF_MAGISTRAL_2509, (86.14, 77.34, 70.07, 70.88)),
    # Ministral 3 family table (reported as 0-1 fractions on the card, shown here in percent).
    *_ministral_3(14, (85.0, 89.8, 71.2, 64.6), (55.1, 90.4), (67.6, 64.8, 82.0, 79.4, 74.9)),
    *_ministral_3(8, (78.7, 86.0, 66.8, 61.6), (50.9, 87.6), (62.6, 59.1, 79.3, 76.1, 68.1)),
    *_ministral_3(3, (72.1, 77.5, 53.4, 54.8), (30.5, 83.0), (60.1, 51.1, 73.5, 70.7, 59.2)),
    # Mistral Medium 3.5 and Mistral Large 4.
    _s("mistral-medium-3-5", "swe-bench-verified", 77.6, HF_MEDIUM_35, NOT_STATED),
    _s("mistral-large-4-0", "deep-swe-1-1", 61.7, LARGE_4_POST, ("Model", "Public preview")),
    _s("mistral-large-4-0", "terminal-bench-4-0", 28.3, LARGE_4_POST, ("Model", "Public preview"),
       ("Also reported", "41 (weights release, 2026-10-29)")),
    _s("mistral-large-4-0", "frontiercode-2-0", 19.7, LARGE_4_OSS_POST, ("Model", "Weights release (2026-10-29)")),
)

BENCHMARKS = ()
