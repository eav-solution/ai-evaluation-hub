"""DeepSeek model history since 2022-11-30 (stage module; see history/__init__.py)."""

from datetime import date

from app.model_benchmarks.builders import (
    not_applicable_pricing,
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
WEIGHTS = Availability.OFFICIAL_WEIGHTS
API_AND_WEIGHTS = Availability.OFFICIAL_API_AND_WEIGHTS

HF = "https://huggingface.co/deepseek-ai/"
GH = "https://github.com/deepseek-ai/"
ARCHIVE = "https://web.archive.org/web/"
PLATFORM_PRICING = "https://platform.deepseek.com/api-docs/pricing/"
API_DOCS_PRICING = "https://api-docs.deepseek.com/quick_start/pricing"


def _src(title: str, url: str, published_at: date | None) -> SourceReference:
    return source(title, "DeepSeek", "deepseek", url, published_at, verified_at=STAGE_DATE)


def _hf(repo: str, published_at: date | None) -> SourceReference:
    return _src(f"{repo} model card", HF + repo, published_at)


def _gh(repo: str, published_at: date | None) -> SourceReference:
    return _src(f"{repo} repository README", GH + repo, published_at)


def _archived(timestamp: str, url: str) -> SourceReference:
    return _src(
        f"DeepSeek API pricing (archived {timestamp[:4]}-{timestamp[4:6]}-{timestamp[6:8]})",
        f"{ARCHIVE}{timestamp}/{url}",
        None,
    )


# Technical reports (arXiv, written by DeepSeek-AI)
CODER_PAPER = _src(
    "DeepSeek-Coder: When the Large Language Model Meets Programming -- The Rise of Code Intelligence",
    "https://arxiv.org/abs/2401.14196",
    date(2024, 1, 25),
)
MOE_PAPER = _src(
    "DeepSeekMoE: Towards Ultimate Expert Specialization in Mixture-of-Experts Language Models",
    "https://arxiv.org/abs/2401.06066",
    date(2024, 1, 11),
)
MATH_PAPER = _src(
    "DeepSeekMath: Pushing the Limits of Mathematical Reasoning in Open Language Models",
    "https://arxiv.org/abs/2402.03300",
    date(2024, 2, 5),
)
VL_PAPER = _src(
    "DeepSeek-VL: Towards Real-World Vision-Language Understanding",
    "https://arxiv.org/abs/2403.05525",
    date(2024, 3, 8),
)
JANUS_PAPER = _src(
    "Janus: Decoupling Visual Encoding for Unified Multimodal Understanding and Generation",
    "https://arxiv.org/abs/2410.13848",
    date(2024, 10, 17),
)
JANUSFLOW_PAPER = _src(
    "JanusFlow: Harmonizing Autoregression and Rectified Flow for Unified Multimodal Understanding and Generation",
    "https://arxiv.org/abs/2411.07975",
    date(2024, 11, 12),
)
VL2_PAPER = _src(
    "DeepSeek-VL2: Mixture-of-Experts Vision-Language Models for Advanced Multimodal Understanding",
    "https://arxiv.org/abs/2412.10302",
    date(2024, 12, 13),
)
JANUS_PRO_PAPER = _src(
    "Janus-Pro: Unified Multimodal Understanding and Generation with Data and Model Scaling",
    "https://arxiv.org/abs/2501.17811",
    date(2025, 1, 29),
)
V32_PAPER = _src(
    "DeepSeek-V3.2: Pushing the Frontier of Open Large Language Models",
    "https://arxiv.org/abs/2512.02556",
    date(2025, 12, 2),
)

# Repository READMEs and model cards
LLM_REPO = _gh("DeepSeek-LLM", date(2023, 11, 29))
MOE_REPO = _gh("DeepSeek-MoE", date(2024, 1, 9))
MATH_REPO = _gh("DeepSeek-Math", date(2024, 2, 5))
VL_REPO = _gh("DeepSeek-VL", date(2024, 3, 11))
CODER_V2_REPO = _gh("DeepSeek-Coder-V2", date(2024, 6, 14))
JANUS_REPO = _gh("Janus", date(2024, 10, 18))
VL2_REPO = _gh("DeepSeek-VL2", date(2024, 12, 13))
OCR_REPO = _gh("DeepSeek-OCR", date(2025, 10, 20))

CODER_1_3B_BASE_CARD = _hf("deepseek-coder-1.3b-base", date(2023, 10, 28))
CODER_1_3B_INSTRUCT_CARD = _hf("deepseek-coder-1.3b-instruct", date(2023, 10, 29))
CODER_5_7B_MQA_CARD = _hf("deepseek-coder-5.7bmqa-base", date(2023, 10, 31))
CODER_6_7B_BASE_CARD = _hf("deepseek-coder-6.7b-base", date(2023, 10, 23))
CODER_6_7B_INSTRUCT_CARD = _hf("deepseek-coder-6.7b-instruct", date(2023, 10, 29))
CODER_33B_BASE_CARD = _hf("deepseek-coder-33b-base", date(2023, 10, 28))
CODER_33B_INSTRUCT_CARD = _hf("deepseek-coder-33b-instruct", date(2023, 11, 1))
CODER_V15_BASE_CARD = _hf("deepseek-coder-7b-base-v1.5", date(2024, 1, 25))
CODER_V15_INSTRUCT_CARD = _hf("deepseek-coder-7b-instruct-v1.5", date(2024, 1, 25))
V2_CARD = _hf("DeepSeek-V2", date(2024, 5, 6))
V2_CHAT_CARD = _hf("DeepSeek-V2-Chat", date(2024, 5, 6))
V2_LITE_CARD = _hf("DeepSeek-V2-Lite", date(2024, 5, 16))
V2_0628_CARD = _hf("DeepSeek-V2-Chat-0628", date(2024, 7, 18))
CODER_V2_0724_CARD = _hf("DeepSeek-Coder-V2-Instruct-0724", date(2024, 9, 5))
V25_CARD = _hf("DeepSeek-V2.5", date(2024, 9, 5))
V25_1210_CARD = _hf("DeepSeek-V2.5-1210", date(2024, 12, 10))
PROVER_V1_CARD = _hf("DeepSeek-Prover-V1", date(2024, 8, 16))
PROVER_V15_CARD = _hf("DeepSeek-Prover-V1.5-Base", date(2024, 8, 15))
PROVER_V2_671B_CARD = _hf("DeepSeek-Prover-V2-671B", date(2025, 4, 30))
PROVER_V2_7B_CARD = _hf("DeepSeek-Prover-V2-7B", date(2025, 4, 30))
V3_CARD = _hf("DeepSeek-V3", date(2024, 12, 26))
R1_CARD = _hf("DeepSeek-R1", date(2025, 1, 20))
V3_0324_CARD = _hf("DeepSeek-V3-0324", date(2025, 3, 24))
R1_0528_CARD = _hf("DeepSeek-R1-0528", date(2025, 5, 28))
R1_0528_QWEN3_8B_CARD = _hf("DeepSeek-R1-0528-Qwen3-8B", date(2025, 5, 29))
V31_CARD = _hf("DeepSeek-V3.1", date(2025, 8, 21))
V31_TERMINUS_CARD = _hf("DeepSeek-V3.1-Terminus", date(2025, 9, 22))
V32_EXP_CARD = _hf("DeepSeek-V3.2-Exp", date(2025, 9, 29))
OCR_2_CARD = _hf("DeepSeek-OCR-2", date(2026, 1, 27))
V4_FLASH_CARD = _hf("DeepSeek-V4-Flash", date(2026, 4, 24))
V4_FLASH_0731_CARD = _hf("DeepSeek-V4-Flash-0731", date(2026, 7, 31))
V4_FLASH_VISION_EXP_CARD = _hf("DeepSeek-V4-Flash-Vision-Exp", date(2026, 8, 31))

# Archived pricing pages (web.archive.org snapshots of DeepSeek's own pricing page)
PRICING_2024_05_25 = _archived("20240525232726", PLATFORM_PRICING)
PRICING_2024_06_18 = _archived("20240618004546", PLATFORM_PRICING)
PRICING_2024_07_21 = _archived("20240721105935", PLATFORM_PRICING)
PRICING_2024_08_06 = _archived("20240806021813", PLATFORM_PRICING)
PRICING_2024_09_10 = _archived("20240910213919", PLATFORM_PRICING)
PRICING_2024_12_11 = _archived("20241211203835", API_DOCS_PRICING)
PRICING_2025_01_03 = _archived("20250103234807", API_DOCS_PRICING)
PRICING_2025_02_07 = _archived("20250207125601", API_DOCS_PRICING)
PRICING_2025_04_01 = _archived("20250401093024", API_DOCS_PRICING)
PRICING_2025_06_03 = _archived("20250603053730", API_DOCS_PRICING)
PRICING_2025_09_01 = _archived("20250901020532", API_DOCS_PRICING)
PRICING_2025_09_22 = _archived("20250922205322", API_DOCS_PRICING + "/")
PRICING_2025_09_29 = _archived("20250929101628", API_DOCS_PRICING)
PRICING_2025_12_01 = _archived("20251201114852", API_DOCS_PRICING)
PRICING_2026_08_01 = _archived("20260801170952", API_DOCS_PRICING)
PRICING_2026_08_21 = _archived("20260821151358", API_DOCS_PRICING + "/")

STANDARD_UTC = "Standard price, UTC 00:30-16:30, per 1 million tokens"
OFF_PEAK_UTC = "Off-peak discount price, UTC 16:30-00:30, per 1 million tokens"
PEAK_2026 = "Peak hours 01:00-04:00 and 06:00-10:00 UTC, per 1 million tokens"
OFF_PEAK_2026 = "All other hours, at half the peak price, per 1 million tokens"


def _weights_only(spec: SourceReference) -> ModelPricing:
    return not_applicable_pricing(
        spec, "Weights-only release on DeepSeek's Hugging Face organisation; no DeepSeek API price."
    )


def _model(
    model_id: str,
    name: str,
    tier: ModelTier,
    reason: str,
    released: date,
    context: int | None,
    spec: SourceReference,
    pricing: ModelPricing | None = None,
    *,
    api_model_id: str | None = None,
    inputs: tuple[Modality, ...] = TEXT,
    outputs: tuple[Modality, ...] = TEXT,
    availability: Availability = WEIGHTS,
) -> ModelRecord:
    return ModelRecord(
        id=model_id,
        display_name=name,
        api_model_id=api_model_id,
        provider_id="deepseek",
        tier=tier,
        tier_reason=reason,
        release_date=released,
        context_window_tokens=context,
        input_modalities=inputs,
        output_modalities=outputs,
        weights_status=WeightsStatus.OPEN_WEIGHT,
        availability=availability,
        pricing=pricing if pricing is not None else _weights_only(spec),
        specification_source=spec,
        verified_at=STAGE_DATE,
        archived_at=STAGE_DATE,
    )


MODELS: tuple[ModelRecord, ...] = (
    # DeepSeek Coder (October 2023)
    _model(
        "deepseek-coder-1-3b-base", "DeepSeek-Coder-1.3B-Base", LITE,
        "Smallest DeepSeek Coder base model at release (dated by the DeepSeek-Coder report, January 2024).",
        date(2024, 1, 25), 16_000, CODER_1_3B_BASE_CARD,
    ),
    _model(
        "deepseek-coder-1-3b-instruct", "DeepSeek-Coder-1.3B-Instruct", LITE,
        "Smallest DeepSeek Coder instruct model at release (dated by the DeepSeek-Coder report, January 2024).",
        date(2024, 1, 25), 16_000, CODER_1_3B_INSTRUCT_CARD,
    ),
    _model(
        "deepseek-coder-5-7b-mqa-base", "DeepSeek-Coder-5.7B-MQA-Base", MID,
        "Mid-size DeepSeek Coder base model (multi-query attention) at release (dated by the DeepSeek-Coder report, January 2024).",
        date(2024, 1, 25), 16_000, CODER_5_7B_MQA_CARD,
    ),
    _model(
        "deepseek-coder-6-7b-base", "DeepSeek-Coder-6.7B-Base", MID,
        "Mid-size DeepSeek Coder base model at release (dated by the DeepSeek-Coder report, January 2024).",
        date(2024, 1, 25), 16_000, CODER_6_7B_BASE_CARD,
    ),
    _model(
        "deepseek-coder-6-7b-instruct", "DeepSeek-Coder-6.7B-Instruct", MID,
        "Mid-size DeepSeek Coder instruct model at release (dated by the DeepSeek-Coder report, January 2024).",
        date(2024, 1, 25), 16_000, CODER_6_7B_INSTRUCT_CARD,
    ),
    _model(
        "deepseek-coder-33b-base", "DeepSeek-Coder-33B-Base", FRONTIER,
        "DeepSeek's largest code base model (33B) at release (dated by the DeepSeek-Coder report, January 2024).",
        date(2024, 1, 25), 16_000, CODER_33B_BASE_CARD,
    ),
    _model(
        "deepseek-coder-33b-instruct", "DeepSeek-Coder-33B-Instruct", FRONTIER,
        "DeepSeek's largest code instruct model (33B) at release (dated by the DeepSeek-Coder report, January 2024).",
        date(2024, 1, 25), 16_000, CODER_33B_INSTRUCT_CARD,
    ),
    # DeepSeek LLM (November 2023)
    _model(
        "deepseek-llm-7b-base", "DeepSeek LLM 7B Base", MID,
        "Smaller of the two DeepSeek LLM sizes at release (November 29, 2023, the date of the DeepSeek-LLM repository release).",
        date(2023, 11, 29), 4_096, LLM_REPO,
    ),
    _model(
        "deepseek-llm-7b-chat", "DeepSeek LLM 7B Chat", MID,
        "Smaller of the two DeepSeek LLM chat models at release (November 29, 2023, the date of the DeepSeek-LLM repository release).",
        date(2023, 11, 29), 4_096, LLM_REPO,
    ),
    _model(
        "deepseek-llm-67b-base", "DeepSeek LLM 67B Base", FRONTIER,
        "DeepSeek's flagship general base model at release (November 29, 2023, the date of the DeepSeek-LLM repository release).",
        date(2023, 11, 29), 4_096, LLM_REPO,
    ),
    _model(
        "deepseek-llm-67b-chat", "DeepSeek LLM 67B Chat", FRONTIER,
        "DeepSeek's flagship chat model at release (November 29, 2023, the date of the DeepSeek-LLM repository release).",
        date(2023, 11, 29), 4_096, LLM_REPO,
    ),
    # DeepSeekMoE, Coder v1.5, Math, VL (early 2024)
    _model(
        "deepseek-moe-16b-base", "DeepSeekMoE 16B Base", MID,
        "Efficient MoE base model (2.8B activated) below the 67B flagship at release (January 2024).",
        date(2024, 1, 11), 4_096, MOE_REPO,
    ),
    _model(
        "deepseek-moe-16b-chat", "DeepSeekMoE 16B Chat", MID,
        "Efficient MoE chat model (2.8B activated) below the 67B flagship at release (January 2024).",
        date(2024, 1, 11), 4_096, MOE_REPO,
    ),
    _model(
        "deepseek-coder-7b-base-v1-5", "DeepSeek-Coder-7B-Base-v1.5", MID,
        "Mid-size code base model, continued from DeepSeek LLM 7B, at release (January 2024).",
        date(2024, 1, 25), 4_000, CODER_V15_BASE_CARD,
    ),
    _model(
        "deepseek-coder-7b-instruct-v1-5", "DeepSeek-Coder-7B-Instruct-v1.5", MID,
        "Mid-size code instruct model, continued from DeepSeek LLM 7B, at release (January 2024).",
        date(2024, 1, 25), 4_000, CODER_V15_INSTRUCT_CARD,
    ),
    _model(
        "deepseek-math-7b-base", "DeepSeekMath-Base 7B", MID,
        "7B math-specialist base model below the 67B flagship at release (February 2024).",
        date(2024, 2, 5), 4_096, MATH_REPO,
    ),
    _model(
        "deepseek-math-7b-instruct", "DeepSeekMath-Instruct 7B", MID,
        "7B math-specialist instruct model below the 67B flagship at release (February 2024).",
        date(2024, 2, 5), 4_096, MATH_REPO,
    ),
    _model(
        "deepseek-math-7b-rl", "DeepSeekMath-RL 7B", MID,
        "7B math-specialist RL model below the 67B flagship at release (February 2024).",
        date(2024, 2, 5), 4_096, MATH_REPO,
    ),
    _model(
        "deepseek-vl-1-3b-base", "DeepSeek-VL-1.3B-base", LITE,
        "Smaller DeepSeek-VL vision-language base model at release (March 2024).",
        date(2024, 3, 11), 4_096, VL_REPO, inputs=TEXT_IMAGE,
    ),
    _model(
        "deepseek-vl-1-3b-chat", "DeepSeek-VL-1.3B-chat", LITE,
        "Smaller DeepSeek-VL vision-language chat model at release (March 2024).",
        date(2024, 3, 11), 4_096, VL_REPO, inputs=TEXT_IMAGE,
    ),
    _model(
        "deepseek-vl-7b-base", "DeepSeek-VL-7B-base", MID,
        "Larger DeepSeek-VL vision-language base model at release (March 2024).",
        date(2024, 3, 11), 4_096, VL_REPO, inputs=TEXT_IMAGE,
    ),
    _model(
        "deepseek-vl-7b-chat", "DeepSeek-VL-7B-chat", MID,
        "Larger DeepSeek-VL vision-language chat model at release (March 2024).",
        date(2024, 3, 11), 4_096, VL_REPO, inputs=TEXT_IMAGE,
    ),
    # DeepSeek-V2 generation (May-December 2024)
    _model(
        "deepseek-v2", "DeepSeek-V2", FRONTIER,
        "DeepSeek's flagship base model (236B MoE) at release (May 2024).",
        date(2024, 5, 6), 128_000, V2_CARD,
    ),
    _model(
        "deepseek-v2-chat", "DeepSeek-V2-Chat", FRONTIER,
        "DeepSeek's flagship chat model at release (May 2024); served on the API as deepseek-chat, "
        "upgraded in place to DeepSeek-V2-0517 on 2024-05-17 per the API change log.",
        date(2024, 5, 6), 128_000, V2_CHAT_CARD,
        reported_pricing(
            PRICING_2024_05_25, 0.14, None, 0.28,
            "deepseek-chat price per 1 million tokens; the API served DeepSeek-V2 with a 32K context",
        ),
        availability=API_AND_WEIGHTS,
    ),
    _model(
        "deepseek-v2-lite", "DeepSeek-V2-Lite", LITE,
        "Lite 16B MoE base model of the DeepSeek-V2 generation at release (May 2024).",
        date(2024, 5, 16), 32_000, V2_LITE_CARD,
    ),
    _model(
        "deepseek-v2-lite-chat", "DeepSeek-V2-Lite-Chat", LITE,
        "Lite 16B MoE chat model of the DeepSeek-V2 generation at release (May 2024).",
        date(2024, 5, 16), 32_000, V2_LITE_CARD,
    ),
    _model(
        "deepseek-coder-v2-lite-base", "DeepSeek-Coder-V2-Lite-Base", LITE,
        "Lite 16B MoE code base model of DeepSeek-Coder-V2 at release (June 2024).",
        date(2024, 6, 17), 128_000, CODER_V2_REPO,
    ),
    _model(
        "deepseek-coder-v2-lite-instruct", "DeepSeek-Coder-V2-Lite-Instruct", LITE,
        "Lite 16B MoE code instruct model of DeepSeek-Coder-V2 at release (June 2024).",
        date(2024, 6, 17), 128_000, CODER_V2_REPO,
    ),
    _model(
        "deepseek-coder-v2-base", "DeepSeek-Coder-V2-Base", FRONTIER,
        "DeepSeek's flagship 236B code base model at release (June 2024).",
        date(2024, 6, 17), 128_000, CODER_V2_REPO,
    ),
    _model(
        "deepseek-coder-v2-instruct", "DeepSeek-Coder-V2-Instruct", FRONTIER,
        "DeepSeek's flagship code model at release (June 2024); served on the API as deepseek-coder "
        "(DeepSeek-Coder-V2-0614 in the API change log).",
        date(2024, 6, 14), 128_000, CODER_V2_REPO,
        reported_pricing(
            PRICING_2024_06_18, 0.14, None, 0.28,
            "deepseek-coder price per 1 million tokens; the API served it with a 32K context",
        ),
        availability=API_AND_WEIGHTS,
    ),
    _model(
        "deepseek-v2-chat-0628", "DeepSeek-V2-Chat-0628", FRONTIER,
        "DeepSeek's flagship chat model at release (June 2024); served on the API as deepseek-chat "
        "from 2024-06-28, weights published later.",
        date(2024, 6, 28), 128_000, PRICING_2024_07_21,
        reported_pricing(PRICING_2024_07_21, 0.14, None, 0.28, "deepseek-chat price per 1 million tokens"),
        availability=API_AND_WEIGHTS,
    ),
    _model(
        "deepseek-coder-v2-instruct-0724", "DeepSeek-Coder-V2-Instruct-0724", FRONTIER,
        "DeepSeek's flagship code model at release (July 2024); served on the API as deepseek-coder "
        "from 2024-07-24, weights published later.",
        date(2024, 7, 24), 128_000, CODER_V2_0724_CARD,
        reported_pricing(
            PRICING_2024_08_06, 0.14, None, 0.28, "deepseek-coder cache-miss price per 1 million tokens"
        ).model_copy(update={"note": (
            "Earliest archived page after release (2024-08-06). It also lists a $0.014 cache-hit input price, "
            "which came with context caching on 2024-08-02 (API change log), after this model's API launch."
        )}),
        availability=API_AND_WEIGHTS,
    ),
    _model(
        "deepseek-prover-v1", "DeepSeek-Prover-V1", MID,
        "7B Lean theorem-proving specialist, below DeepSeek's flagship, at release (dated by the "
        "DeepSeek-Prover report, May 2024).",
        date(2024, 5, 23), None, PROVER_V1_CARD,
    ),
    _model(
        "deepseek-prover-v1-5-base", "DeepSeek-Prover-V1.5-Base", MID,
        "7B Lean theorem-proving base model, below DeepSeek's flagship, at release (August 2024).",
        date(2024, 8, 15), None, PROVER_V15_CARD,
    ),
    _model(
        "deepseek-prover-v1-5-sft", "DeepSeek-Prover-V1.5-SFT", MID,
        "7B Lean theorem-proving SFT model, below DeepSeek's flagship, at release (August 2024).",
        date(2024, 8, 15), None, PROVER_V15_CARD,
    ),
    _model(
        "deepseek-prover-v1-5-rl", "DeepSeek-Prover-V1.5-RL", MID,
        "7B Lean theorem-proving RL model, below DeepSeek's flagship, at release (August 2024).",
        date(2024, 8, 15), None, PROVER_V15_CARD,
    ),
    _model(
        "deepseek-v2-5", "DeepSeek-V2.5", FRONTIER,
        "DeepSeek's flagship model at release (September 2024), merging V2-Chat and Coder-V2; served on "
        "the API as both deepseek-chat and deepseek-coder.",
        date(2024, 9, 5), 128_000, PRICING_2024_09_10,
        reported_pricing(
            PRICING_2024_09_10, 0.14, 0.014, 0.28, "deepseek-chat / deepseek-coder price per 1 million tokens"
        ),
        availability=API_AND_WEIGHTS,
    ),
    _model(
        "janus-1-3b", "Janus-1.3B", LITE,
        "Small unified multimodal understanding-and-generation research model at release (October 2024).",
        date(2024, 10, 17), 4_096, JANUS_REPO,
        inputs=TEXT_IMAGE, outputs=TEXT_IMAGE,
    ),
    _model(
        "janusflow-1-3b", "JanusFlow-1.3B", LITE,
        "Small unified multimodal model with rectified-flow image generation at release (November 2024).",
        date(2024, 11, 13), 4_096, JANUS_REPO,
        inputs=TEXT_IMAGE, outputs=TEXT_IMAGE,
    ),
    _model(
        "deepseek-v2-5-1210", "DeepSeek-V2.5-1210", FRONTIER,
        "DeepSeek's flagship model at release (December 2024), the last V2.5 update; served on the API "
        "as deepseek-chat.",
        date(2024, 12, 10), 64_000, PRICING_2024_12_11,
        reported_pricing(
            PRICING_2024_12_11, 0.14, 0.014, 0.28,
            "deepseek-chat price per 1 million tokens; the API listed a 64K context",
        ),
        availability=API_AND_WEIGHTS,
    ),
    _model(
        "deepseek-vl2-tiny", "DeepSeek-VL2-Tiny", LITE,
        "Smallest DeepSeek-VL2 MoE vision-language model (1.0B activated) at release (December 2024).",
        date(2024, 12, 13), 4_096, VL2_REPO, inputs=TEXT_IMAGE,
    ),
    _model(
        "deepseek-vl2-small", "DeepSeek-VL2-Small", MID,
        "Middle DeepSeek-VL2 MoE vision-language model (2.8B activated) at release (December 2024).",
        date(2024, 12, 13), 4_096, VL2_REPO, inputs=TEXT_IMAGE,
    ),
    _model(
        "deepseek-vl2", "DeepSeek-VL2", MID,
        "Largest DeepSeek-VL2 vision-language model (4.5B activated), below DeepSeek's text flagship, "
        "at release (December 2024).",
        date(2024, 12, 13), 4_096, VL2_REPO, inputs=TEXT_IMAGE,
    ),
    # DeepSeek-V3 and R1 generation (December 2024 - May 2025)
    _model(
        "deepseek-v3-base", "DeepSeek-V3-Base", FRONTIER,
        "DeepSeek's flagship 671B MoE base model at release (December 2024).",
        date(2024, 12, 26), 128_000, V3_CARD,
    ),
    _model(
        "deepseek-v3", "DeepSeek-V3", FRONTIER,
        "DeepSeek's flagship chat model at release (December 2024); served on the API as deepseek-chat.",
        date(2024, 12, 26), 128_000, V3_CARD,
        reported_pricing(
            PRICING_2025_01_03, 0.27, 0.07, 1.10,
            "deepseek-chat list price per 1 million tokens; the API listed a 64K context",
        ).model_copy(update={"note": (
            "Until 2025-02-08 16:00 UTC the page showed discounted prices of $0.14 input, $0.014 cached "
            "input and $0.28 output per 1M tokens."
        )}),
        availability=API_AND_WEIGHTS,
    ),
    _model(
        "deepseek-r1-zero", "DeepSeek-R1-Zero", FRONTIER,
        "DeepSeek's RL-only 671B reasoning research model, released with R1, at release (January 2025).",
        date(2025, 1, 20), 128_000, R1_CARD,
    ),
    _model(
        "deepseek-r1", "DeepSeek-R1", FRONTIER,
        "DeepSeek's flagship reasoning model at release (January 2025); served on the API as deepseek-reasoner.",
        date(2025, 1, 20), 128_000, R1_CARD,
        reported_pricing(
            PRICING_2025_02_07, 0.55, 0.14, 2.19,
            "deepseek-reasoner price per 1 million tokens; the API listed a 64K context",
        ),
        availability=API_AND_WEIGHTS,
    ),
    _model(
        "deepseek-r1-distill-qwen-1-5b", "DeepSeek-R1-Distill-Qwen-1.5B", LITE,
        "Smallest R1-distilled model (Qwen2.5-Math-1.5B base) at release (January 2025).",
        date(2025, 1, 20), None, R1_CARD,
    ),
    _model(
        "deepseek-r1-distill-qwen-7b", "DeepSeek-R1-Distill-Qwen-7B", MID,
        "R1-distilled 7B model (Qwen2.5-Math-7B base) below the R1 flagship at release (January 2025).",
        date(2025, 1, 20), None, R1_CARD,
    ),
    _model(
        "deepseek-r1-distill-llama-8b", "DeepSeek-R1-Distill-Llama-8B", MID,
        "R1-distilled 8B model (Llama-3.1-8B base) below the R1 flagship at release (January 2025).",
        date(2025, 1, 20), None, R1_CARD,
    ),
    _model(
        "deepseek-r1-distill-qwen-14b", "DeepSeek-R1-Distill-Qwen-14B", MID,
        "R1-distilled 14B model (Qwen2.5-14B base) below the R1 flagship at release (January 2025).",
        date(2025, 1, 20), None, R1_CARD,
    ),
    _model(
        "deepseek-r1-distill-qwen-32b", "DeepSeek-R1-Distill-Qwen-32B", MID,
        "R1-distilled 32B model (Qwen2.5-32B base) below the R1 flagship at release (January 2025).",
        date(2025, 1, 20), None, R1_CARD,
    ),
    _model(
        "deepseek-r1-distill-llama-70b", "DeepSeek-R1-Distill-Llama-70B", MID,
        "Largest R1-distilled model (Llama-3.3-70B-Instruct base), below the R1 flagship, at release "
        "(January 2025).",
        date(2025, 1, 20), None, R1_CARD,
    ),
    _model(
        "janus-pro-1b", "Janus-Pro-1B", LITE,
        "Smaller Janus-Pro unified multimodal model at release (January 2025).",
        date(2025, 1, 27), 4_096, JANUS_REPO,
        inputs=TEXT_IMAGE, outputs=TEXT_IMAGE,
    ),
    _model(
        "janus-pro-7b", "Janus-Pro-7B", MID,
        "Larger Janus-Pro unified multimodal model, below DeepSeek's text flagship, at release (January 2025).",
        date(2025, 1, 27), 4_096, JANUS_REPO,
        inputs=TEXT_IMAGE, outputs=TEXT_IMAGE,
    ),
    _model(
        "deepseek-v3-0324", "DeepSeek-V3-0324", FRONTIER,
        "DeepSeek's flagship non-reasoning model at release (March 2025); served on the API as deepseek-chat.",
        date(2025, 3, 24), 64_000, PRICING_2025_06_03,
        reported_pricing_bands(PRICING_2025_04_01, (
            reported_band("standard", "Standard", STANDARD_UTC, 0.27, 0.07, 1.10, is_base=True),
            reported_band("off-peak", "Off-peak", OFF_PEAK_UTC, 0.135, 0.035, 0.55),
        )),
        availability=API_AND_WEIGHTS,
    ),
    _model(
        "deepseek-prover-v2-7b", "DeepSeek-Prover-V2-7B", MID,
        "Smaller Lean theorem-proving model of DeepSeek-Prover-V2 at release (April 2025).",
        date(2025, 4, 30), 32_000, PROVER_V2_7B_CARD,
    ),
    _model(
        "deepseek-prover-v2-671b", "DeepSeek-Prover-V2-671B", FRONTIER,
        "DeepSeek's largest theorem-proving model (built on DeepSeek-V3-Base) at release (April 2025).",
        date(2025, 4, 30), None, PROVER_V2_671B_CARD,
    ),
    _model(
        "deepseek-r1-0528", "DeepSeek-R1-0528", FRONTIER,
        "DeepSeek's flagship reasoning model at release (May 2025); served on the API as deepseek-reasoner.",
        date(2025, 5, 28), 64_000, PRICING_2025_06_03,
        reported_pricing_bands(PRICING_2025_06_03, (
            reported_band("standard", "Standard", STANDARD_UTC, 0.55, 0.14, 2.19, is_base=True),
            reported_band("off-peak", "Off-peak", OFF_PEAK_UTC, 0.135, 0.035, 0.55),
        )),
        availability=API_AND_WEIGHTS,
    ),
    _model(
        "deepseek-r1-0528-qwen3-8b", "DeepSeek-R1-0528-Qwen3-8B", MID,
        "R1-0528 distilled into Qwen3-8B, below the R1 flagship, at release (May 2025).",
        date(2025, 5, 28), None, R1_0528_QWEN3_8B_CARD,
    ),
    # DeepSeek-V3.1 / V3.2 generation (August - December 2025)
    _model(
        "deepseek-v3-1-base", "DeepSeek-V3.1-Base", FRONTIER,
        "DeepSeek's flagship long-context base model at release (August 2025).",
        date(2025, 8, 21), 128_000, V31_CARD,
    ),
    _model(
        "deepseek-v3-1", "DeepSeek-V3.1", FRONTIER,
        "DeepSeek's flagship hybrid thinking model at release (August 2025); served on the API as "
        "deepseek-chat (non-thinking) and deepseek-reasoner (thinking).",
        date(2025, 8, 21), 128_000, V31_CARD,
        reported_pricing_bands(PRICING_2025_09_01, (
            reported_band(
                "non-thinking", "Non-thinking", "deepseek-chat standard price (UTC 00:30-16:30) per 1 million tokens",
                0.27, 0.07, 1.10, is_base=True,
            ),
            reported_band(
                "thinking", "Thinking", "deepseek-reasoner standard price (UTC 00:30-16:30) per 1 million tokens",
                0.55, 0.14, 2.19,
            ),
        )).model_copy(update={"note": (
            "Off-peak prices of $0.135 input, $0.035 cached input and $0.55 output applied UTC 16:30-00:30. "
            "From 2025-09-05 16:00 UTC both modes moved to $0.56 input, $0.07 cached input and $1.68 output."
        )}),
        availability=API_AND_WEIGHTS,
    ),
    _model(
        "deepseek-v3-1-terminus", "DeepSeek-V3.1-Terminus", FRONTIER,
        "DeepSeek's flagship hybrid thinking model at release (September 2025); served on the API as "
        "deepseek-chat and deepseek-reasoner.",
        date(2025, 9, 22), 128_000, PRICING_2025_09_22,
        reported_pricing(PRICING_2025_09_22, 0.56, 0.07, 1.68),
        availability=API_AND_WEIGHTS,
    ),
    _model(
        "deepseek-v3-2-exp", "DeepSeek-V3.2-Exp", FRONTIER,
        "DeepSeek's experimental flagship (sparse attention) at release (September 2025); served on the "
        "API as deepseek-chat and deepseek-reasoner.",
        date(2025, 9, 29), 128_000, PRICING_2025_09_29,
        reported_pricing(PRICING_2025_09_29, 0.28, 0.028, 0.42),
        availability=API_AND_WEIGHTS,
    ),
    _model(
        "deepseek-ocr", "DeepSeek-OCR", LITE,
        "Small vision-to-text OCR research model at release (October 2025).",
        date(2025, 10, 20), None, OCR_REPO, inputs=TEXT_IMAGE,
    ),
    _model(
        "deepseek-v3-2-speciale", "DeepSeek-V3.2-Speciale", FRONTIER,
        "DeepSeek's maximum-reasoning variant at release (December 2025); served through a temporary "
        "deepseek-reasoner endpoint until 2025-12-15.",
        date(2025, 12, 1), 128_000, PRICING_2025_12_01,
        reported_pricing(PRICING_2025_12_01, 0.28, 0.028, 0.42),
        availability=API_AND_WEIGHTS,
    ),
    _model(
        "deepseek-ocr-2", "DeepSeek-OCR-2", LITE,
        "Small vision-to-text OCR research model at release (January 2026).",
        date(2026, 1, 27), None, OCR_2_CARD, inputs=TEXT_IMAGE,
    ),
    # DeepSeek-V4 generation (2026)
    _model(
        "deepseek-v4-flash-base", "DeepSeek-V4-Flash-Base", MID,
        "Base checkpoint of the smaller V4 model (284B, 13B activated) at release (April 2026).",
        date(2026, 4, 24), 1_000_000, V4_FLASH_CARD,
    ),
    _model(
        "deepseek-v4-pro-base", "DeepSeek-V4-Pro-Base", FRONTIER,
        "Base checkpoint of DeepSeek's flagship V4-Pro (1.6T, 49B activated) at release (April 2026).",
        date(2026, 4, 24), 1_000_000, V4_FLASH_CARD,
    ),
    _model(
        "deepseek-v4-flash-0731", "DeepSeek-V4-Flash-0731", MID,
        "Official release of DeepSeek's efficient V4-Flash at release (July 2026), below V4-Pro; served "
        "on the API as deepseek-v4-flash.",
        date(2026, 7, 31), 1_000_000, PRICING_2026_08_01,
        reported_pricing(PRICING_2026_08_01, 0.14, 0.0028, 0.28).model_copy(update={"note": (
            "Peak/off-peak pricing took effect on 2026-08-16 ($0.44 input, $0.014 cached input, $1.32 output "
            "per 1M tokens at peak)."
        )}),
        availability=API_AND_WEIGHTS,
    ),
    _model(
        "deepseek-v4-flash-vision-exp", "DeepSeek-V4-Flash-Vision-Exp", MID,
        "Experimental multimodal V4-Flash variant, below V4-Pro, at release (August 2026).",
        date(2026, 8, 21), 1_000_000, PRICING_2026_08_21,
        reported_pricing_bands(PRICING_2026_08_21, (
            reported_band("peak", "Peak", PEAK_2026, 0.44, 0.014, 1.32, is_base=True),
            reported_band("off-peak", "Off-peak", OFF_PEAK_2026, 0.22, 0.007, 0.66),
        )),
        api_model_id="deepseek-v4-flash-vision-exp",
        inputs=TEXT_IMAGE,
        availability=API_AND_WEIGHTS,
    ),
)


def _s(
    model_id: str,
    benchmark_id: str,
    value: float,
    src: SourceReference,
    *setup: tuple[str, str],
) -> BenchmarkScore:
    return BenchmarkScore(
        model_id=model_id,
        benchmark_id=benchmark_id,
        value=value,
        setup=tuple(SetupDetail(label=label, value=detail) for label, detail in setup),
        source=src,
    )


def _shots(n: str) -> tuple[str, str]:
    return ("Shots", n)


def _row(text: str) -> tuple[str, str]:
    return ("Evaluation", text)


LLM_BASE = _row("DeepSeek LLM README base-model table")
LLM_CHAT = _row("DeepSeek LLM README standard-benchmark table, chat row")
CODER_T3 = _row("DeepSeek-Coder report Table 3, Python column")
CODER_T10 = _row("DeepSeek-Coder report Table 10 (v1.5 comparison); math tasks solved through programming")
MOE_T3 = _row("DeepSeekMoE report Table 3 (DeepSeekMoE 16B)")
MOE_T5 = _row("DeepSeekMoE report Table 5 (DeepSeekMoE Chat 16B)")
MATH_T2 = _row("DeepSeekMath report Table 2, few-shot chain-of-thought")
MATH_T4 = _row("DeepSeekMath report Table 4")
MATH_T5 = _row("DeepSeekMath report Table 5, chain-of-thought reasoning, top-1")
V2_BASE = _row("DeepSeek-V2 model card base-model standard benchmark (shots per the paper)")
V2_CHAT = _row("DeepSeek-V2 model card chat standard benchmark, DeepSeek-V2 Chat (RL) column")
V2_LITE_BASE = _row("DeepSeek-V2-Lite model card base-model standard benchmark")
V2_LITE_CHAT = _row("DeepSeek-V2-Lite model card chat standard benchmark (SFT)")
CODER_V2 = _row("DeepSeek-Coder-V2 README evaluation tables")
V25_TABLE = _row("DeepSeek-V2.5 model card comparison table")
V3_BASE = _row("DeepSeek-V3 model card base-model standard benchmarks")
V3_CHAT_V25 = _row("DeepSeek-V3 model card chat standard benchmarks, DeepSeek V2.5-0905 column")
V3_CHAT = _row("DeepSeek-V3 model card chat standard benchmarks")
R1_TABLE = _row("DeepSeek-R1 model card evaluation table; temperature 0.6, top-p 0.95, 64 samples for pass@1")
R1_DISTILL = _row("DeepSeek-R1 model card distilled-model evaluation table")
R1_0528 = _row("DeepSeek-R1-0528 model card evaluation table")
V31 = _row("DeepSeek-V3.1 model card evaluation table")
TERMINUS = _row("DeepSeek-V3.1-Terminus model card, reasoning mode without tool use")
TERMINUS_AGENT = _row("DeepSeek-V3.1-Terminus model card, agentic tool use")
V32_EXP = _row("DeepSeek-V3.2-Exp model card, reasoning mode without tool use")
V32_EXP_AGENT = _row("DeepSeek-V3.2-Exp model card, agentic tool use")
V4_BASE = _row("DeepSeek-V4 model card base-model table")
V4_MODES = _row("DeepSeek-V4 model card comparison across modes")
V4_0731 = _row(
    "DeepSeek-V4-Flash-0731 model card; code-agent tasks run with DeepSeek Harness minimal mode, max effort"
)
V4_VISION = _row(
    "DeepSeek-V4-Flash-Vision-Exp model card; text agent tasks run with DeepSeek Harness minimal mode, max effort"
)
NON_THINKING = ("Mode", "Non-thinking")
THINKING = ("Mode", "Thinking")


def _llm_base(model_id: str, values: dict[str, float]) -> tuple[BenchmarkScore, ...]:
    shots = {
        "hellaswag": "0-shot", "triviaqa": "5-shot", "mmlu": "5-shot", "gsm8k": "8-shot",
        "humaneval": "0-shot", "bbh": "3-shot", "c-eval": "5-shot", "cmmlu": "5-shot",
    }
    return tuple(_s(model_id, b, v, LLM_REPO, LLM_BASE, _shots(shots[b])) for b, v in values.items())


def _llm_chat(model_id: str, values: dict[str, float]) -> tuple[BenchmarkScore, ...]:
    zero_shot = {"mmlu", "gsm8k", "c-eval", "cmmlu"}
    return tuple(
        _s(model_id, b, v, LLM_REPO, LLM_CHAT, *((_shots("0-shot"),) if b in zero_shot else ()))
        for b, v in values.items()
    )


MOE_SHOTS_BASE = {
    "hellaswag": "0-shot", "piqa": "0-shot", "arc-challenge": "0-shot", "drop": "1-shot",
    "gsm8k": "8-shot", "math": "4-shot", "humaneval": "0-shot", "mbpp": "3-shot", "triviaqa": "5-shot",
    "natural-questions": "5-shot", "mmlu": "5-shot", "winogrande": "0-shot", "c-eval": "5-shot",
    "cmmlu": "5-shot",
}
MOE_SHOTS_CHAT = {
    **MOE_SHOTS_BASE, "bbh": "3-shot", "gsm8k": "0-shot", "natural-questions": "0-shot",
    "mmlu": "0-shot", "c-eval": "0-shot", "cmmlu": "0-shot",
}


def _table(
    model_id: str,
    src: SourceReference,
    row: tuple[str, str],
    values: dict[str, float],
    shots: dict[str, str] | None = None,
) -> tuple[BenchmarkScore, ...]:
    return tuple(
        _s(model_id, b, v, src, row, *((_shots(shots[b]),) if shots and b in shots else ()))
        for b, v in values.items()
    )


V3_BASE_SHOTS = {
    "bbh": "3-shot", "mmlu": "5-shot", "mmlu-redux": "5-shot", "mmlu-pro": "5-shot", "drop": "3-shot",
    "arc-challenge": "25-shot", "hellaswag": "10-shot", "piqa": "0-shot", "winogrande": "5-shot",
    "triviaqa": "5-shot", "natural-questions": "5-shot", "agieval": "0-shot", "humaneval": "0-shot",
    "mbpp": "3-shot", "gsm8k": "8-shot", "math": "4-shot", "mgsm": "8-shot", "c-eval": "5-shot",
    "cmmlu": "5-shot",
}
V4_BASE_SHOTS = {
    "agieval": "0-shot", "mmlu": "5-shot", "mmlu-redux": "5-shot", "mmlu-pro": "5-shot",
    "c-eval": "5-shot", "cmmlu": "5-shot", "triviaqa": "5-shot", "bbh": "3-shot", "drop": "1-shot",
    "hellaswag": "0-shot", "winogrande": "0-shot", "humaneval": "0-shot", "gsm8k": "8-shot",
    "math": "4-shot", "mgsm": "8-shot",
}


SCORES: tuple[BenchmarkScore, ...] = (
    # DeepSeek LLM (README)
    *_llm_base("deepseek-llm-7b-base", {
        "hellaswag": 75.4, "triviaqa": 59.7, "mmlu": 48.2, "gsm8k": 17.4, "humaneval": 26.2,
        "bbh": 39.5, "c-eval": 45.0, "cmmlu": 47.2,
    }),
    *_llm_base("deepseek-llm-67b-base", {
        "hellaswag": 84.0, "triviaqa": 78.9, "mmlu": 71.3, "gsm8k": 63.4, "humaneval": 42.7,
        "bbh": 68.7, "c-eval": 66.1, "cmmlu": 70.8,
    }),
    *_llm_chat("deepseek-llm-7b-chat", {
        "triviaqa": 57.9, "mmlu": 49.4, "gsm8k": 62.6, "humaneval": 48.2, "bbh": 42.3,
        "c-eval": 47.0, "cmmlu": 49.7,
    }),
    *_llm_chat("deepseek-llm-67b-chat", {
        "triviaqa": 81.5, "mmlu": 71.1, "gsm8k": 84.1, "humaneval": 73.8, "bbh": 71.7,
        "c-eval": 65.2, "cmmlu": 67.8,
    }),
    # DeepSeek Coder (technical report Table 3, pass@1)
    *(
        _s(m, b, v, CODER_PAPER, CODER_T3 if b == "humaneval" else _row("DeepSeek-Coder report Table 3, MBPP column"),
           ("Metric", "pass@1"))
        for m, b, v in (
            ("deepseek-coder-1-3b-base", "humaneval", 34.8), ("deepseek-coder-1-3b-base", "mbpp", 46.2),
            ("deepseek-coder-6-7b-base", "humaneval", 49.4), ("deepseek-coder-6-7b-base", "mbpp", 60.6),
            ("deepseek-coder-33b-base", "humaneval", 56.1), ("deepseek-coder-33b-base", "mbpp", 66.0),
            ("deepseek-coder-1-3b-instruct", "humaneval", 65.2), ("deepseek-coder-1-3b-instruct", "mbpp", 49.4),
            ("deepseek-coder-6-7b-instruct", "humaneval", 78.6), ("deepseek-coder-6-7b-instruct", "mbpp", 65.4),
            ("deepseek-coder-33b-instruct", "humaneval", 79.3), ("deepseek-coder-33b-instruct", "mbpp", 70.0),
        )
    ),
    # DeepSeek-Coder v1.5 (technical report Table 10)
    *_table("deepseek-coder-7b-base-v1-5", CODER_PAPER, CODER_T10, {
        "mbpp": 60.4, "gsm8k": 62.4, "math": 24.7, "mmlu": 49.1, "bbh": 55.2, "hellaswag": 69.9,
        "winogrande": 63.8, "arc-challenge": 47.2,
    }),
    *_table("deepseek-coder-7b-instruct-v1-5", CODER_PAPER, CODER_T10, {
        "mbpp": 64.6, "gsm8k": 72.6, "math": 34.1, "mmlu": 49.5, "bbh": 53.3, "hellaswag": 72.2,
        "winogrande": 63.4, "arc-challenge": 48.1,
    }),
    # DeepSeekMoE 16B (technical report Tables 3 and 5)
    *_table("deepseek-moe-16b-base", MOE_PAPER, MOE_T3, {
        "hellaswag": 77.1, "piqa": 80.2, "arc-challenge": 49.8, "drop": 32.9, "gsm8k": 18.8, "math": 4.3,
        "humaneval": 26.8, "mbpp": 39.2, "triviaqa": 64.8, "natural-questions": 25.5, "mmlu": 45.0,
        "winogrande": 70.2, "c-eval": 40.6, "cmmlu": 42.5,
    }, MOE_SHOTS_BASE),
    *_table("deepseek-moe-16b-chat", MOE_PAPER, MOE_T5, {
        "hellaswag": 72.2, "piqa": 79.7, "arc-challenge": 50.0, "bbh": 42.2, "drop": 33.8, "gsm8k": 62.2,
        "math": 15.2, "humaneval": 45.7, "mbpp": 46.2, "triviaqa": 63.3, "natural-questions": 35.1,
        "mmlu": 47.2, "winogrande": 69.0, "c-eval": 40.0, "cmmlu": 49.3,
    }, MOE_SHOTS_CHAT),
    # DeepSeekMath 7B (technical report Tables 2, 4, 5)
    *_table("deepseek-math-7b-base", MATH_PAPER, MATH_T2, {"gsm8k": 64.2, "math": 36.2}),
    _s("deepseek-math-7b-base", "mmlu", 54.9, MATH_PAPER, MATH_T4, ("Prompting", "Few-shot chain-of-thought")),
    _s("deepseek-math-7b-base", "bbh", 59.5, MATH_PAPER, MATH_T4, ("Prompting", "Few-shot chain-of-thought")),
    _s("deepseek-math-7b-base", "humaneval", 40.9, MATH_PAPER, MATH_T4, ("Shots", "0-shot")),
    _s("deepseek-math-7b-base", "mbpp", 52.6, MATH_PAPER, MATH_T4, ("Shots", "Few-shot")),
    *_table("deepseek-math-7b-instruct", MATH_PAPER, MATH_T5, {"gsm8k": 82.9, "math": 46.8}),
    *_table("deepseek-math-7b-rl", MATH_PAPER, MATH_T5, {"gsm8k": 88.2, "math": 51.7}),
    # DeepSeek-VL chat models (technical report Tables 5 and 6)
    *_table("deepseek-vl-7b-chat", VL_PAPER, _row("DeepSeek-VL report Table 5, DeepSeek-VL 7B"), {
        "mmmu": 36.6, "mmbench": 73.2, "mathvista": 36.1,
    }),
    *_table("deepseek-vl-1-3b-chat", VL_PAPER, _row("DeepSeek-VL report Table 6, DeepSeek-VL 1.3B"), {
        "mmmu": 32.2, "mmbench": 64.6, "mathvista": 31.1,
    }),
    # DeepSeek-V2 (model card)
    *_table("deepseek-v2", V2_CARD, V2_BASE, {
        "mmlu": 78.5, "bbh": 78.9, "c-eval": 81.7, "cmmlu": 84.0, "humaneval": 48.8, "mbpp": 66.6,
        "gsm8k": 79.2, "math": 43.6,
    }),
    *_table("deepseek-v2-chat", V2_CARD, V2_CHAT, {
        "mmlu": 77.8, "bbh": 79.7, "c-eval": 78.0, "cmmlu": 81.6, "humaneval": 81.1, "mbpp": 72.0,
        "gsm8k": 92.2, "math": 53.9,
    }),
    _s("deepseek-v2-chat", "livecodebench", 32.5, V2_CARD, V2_CHAT, ("Window", "0901-0401")),
    *_table("deepseek-v2-lite", V2_LITE_CARD, V2_LITE_BASE, {
        "mmlu": 58.3, "bbh": 44.1, "c-eval": 60.3, "cmmlu": 64.3, "humaneval": 29.9, "mbpp": 43.2,
        "gsm8k": 41.1, "math": 17.1,
    }),
    *_table("deepseek-v2-lite-chat", V2_LITE_CARD, V2_LITE_CHAT, {
        "mmlu": 55.7, "bbh": 48.1, "c-eval": 60.1, "cmmlu": 62.5, "humaneval": 57.3, "mbpp": 45.8,
        "gsm8k": 72.0, "math": 27.9,
    }),
    # DeepSeek-Coder-V2 (README)
    *_table("deepseek-coder-v2-instruct", CODER_V2_REPO, CODER_V2, {
        "humaneval": 90.2, "mbpp-plus": 76.2, "livecodebench": 43.4, "gsm8k": 94.9, "math": 75.7,
        "bbh": 83.9, "mmlu": 79.2, "arc-challenge": 92.8, "triviaqa": 82.3, "natural-questions": 47.5,
        "agieval": 60.0,
    }),
    *_table("deepseek-coder-v2-lite-instruct", CODER_V2_REPO, CODER_V2, {
        "humaneval": 81.1, "mbpp-plus": 68.8, "livecodebench": 24.3, "gsm8k": 86.4, "math": 61.8,
        "bbh": 61.2, "mmlu": 60.1, "arc-challenge": 77.4, "triviaqa": 59.5, "natural-questions": 30.8,
        "agieval": 28.7,
    }),
    # DeepSeek-V2-Chat-0628 (own card, then the V2.5 card comparison column)
    _s("deepseek-v2-chat-0628", "humaneval", 84.8, V2_0628_CARD, _row("DeepSeek-V2-Chat-0628 model card"),
       ("Also reported", "84.5 (HumanEval python, DeepSeek-V2.5 model card)")),
    _s("deepseek-v2-chat-0628", "math", 71.0, V2_0628_CARD, _row("DeepSeek-V2-Chat-0628 model card")),
    _s("deepseek-v2-chat-0628", "bbh", 83.4, V2_0628_CARD, _row("DeepSeek-V2-Chat-0628 model card")),
    _s("deepseek-v2-chat-0628", "ifeval", 77.6, V2_0628_CARD, _row("DeepSeek-V2-Chat-0628 model card")),
    _s("deepseek-v2-chat-0628", "arena-hard", 68.3, V2_0628_CARD, _row("DeepSeek-V2-Chat-0628 model card")),
    _s("deepseek-v2-chat-0628", "alpacaeval-2", 46.6, V25_CARD, V25_TABLE),
    _s("deepseek-v2-chat-0628", "mt-bench", 8.85, V25_CARD, V25_TABLE),
    _s("deepseek-v2-chat-0628", "livecodebench", 36.6, V25_CARD, V25_TABLE, ("Window", "01-09")),
    # DeepSeek-Coder-V2-Instruct-0724 (V2.5 card comparison column)
    _s("deepseek-coder-v2-instruct-0724", "alpacaeval-2", 44.5, V25_CARD, V25_TABLE),
    _s("deepseek-coder-v2-instruct-0724", "arena-hard", 66.3, V25_CARD, V25_TABLE),
    _s("deepseek-coder-v2-instruct-0724", "mt-bench", 8.91, V25_CARD, V25_TABLE),
    _s("deepseek-coder-v2-instruct-0724", "humaneval", 87.2, V25_CARD, V25_TABLE, ("Variant", "HumanEval python")),
    _s("deepseek-coder-v2-instruct-0724", "livecodebench", 39.7, V25_CARD, V25_TABLE, ("Window", "01-09")),
    _s("deepseek-coder-v2-instruct-0724", "swe-bench-verified", 19.0, V25_CARD, V25_TABLE),
    # DeepSeek-V2.5 (own card, then the V3 card comparison column)
    _s("deepseek-v2-5", "alpacaeval-2", 50.5, V25_CARD, V25_TABLE),
    _s("deepseek-v2-5", "arena-hard", 76.2, V25_CARD, V25_TABLE),
    _s("deepseek-v2-5", "mt-bench", 9.02, V25_CARD, V25_TABLE),
    _s("deepseek-v2-5", "humaneval", 89.0, V25_CARD, V25_TABLE, ("Variant", "HumanEval python")),
    _s("deepseek-v2-5", "livecodebench", 41.8, V25_CARD, V25_TABLE, ("Window", "01-09"),
       ("Also reported", "29.2 (Pass@1-COT, DeepSeek-V3 model card)")),
    _s("deepseek-v2-5", "swe-bench-verified", 16.8, V25_CARD, V25_TABLE,
       ("Also reported", "22.6 (DeepSeek-V3 model card)")),
    *_table("deepseek-v2-5", V3_CARD, V3_CHAT_V25, {
        "mmlu": 80.6, "mmlu-redux": 80.3, "mmlu-pro": 66.2, "gpqa-diamond": 41.3, "simpleqa": 10.2,
        "aider-polyglot": 18.2, "aime-2024": 16.7, "math-500": 74.7, "c-eval": 79.5,
    }),
    _s("deepseek-v2-5", "drop", 87.8, V3_CARD, V3_CHAT_V25, ("Shots", "3-shot")),
    _s("deepseek-v2-5", "ifeval", 80.6, V3_CARD, V3_CHAT_V25, ("Metric", "Prompt strict")),
    # DeepSeek-V2.5-1210 (model card)
    _s("deepseek-v2-5-1210", "math-500", 82.8, V25_1210_CARD, _row("DeepSeek-V2.5-1210 model card introduction")),
    _s("deepseek-v2-5-1210", "livecodebench", 34.38, V25_1210_CARD,
       _row("DeepSeek-V2.5-1210 model card introduction"), ("Window", "08.01-12.01")),
    # Janus family (technical reports)
    *_table("janus-1-3b", JANUS_PAPER, _row("Janus report Table 2, multimodal understanding"), {
        "mmbench": 69.4, "mmmu": 30.5,
    }),
    *_table("janusflow-1-3b", JANUSFLOW_PAPER, _row("JanusFlow report Table 5, multimodal understanding"), {
        "mmmu": 29.3, "chartqa": 64.6, "textvqa": 55.5,
    }),
    _s("janusflow-1-3b", "mmbench", 74.9, JANUSFLOW_PAPER,
       _row("JanusFlow report Table 5, multimodal understanding"), ("Split", "MMBench dev")),
    *_table("janus-pro-1b", JANUS_PRO_PAPER, _row("Janus-Pro report Table 3, multimodal understanding"), {
        "mmbench": 75.5, "mmmu": 36.3,
    }),
    *_table("janus-pro-7b", JANUS_PRO_PAPER, _row("Janus-Pro report Table 3, multimodal understanding"), {
        "mmbench": 79.2, "mmmu": 41.0,
    }),
    # DeepSeek-VL2 (technical report Tables 3 and 4)
    *(
        _s(m, b, v, VL2_PAPER, _row(f"DeepSeek-VL2 report Table {t}"), ("Split", split))
        for m, vals in (
            ("deepseek-vl2-tiny", (88.9, 81.0, 80.7, 71.6, 40.7, 73.3, 53.6)),
            ("deepseek-vl2-small", (92.3, 84.5, 83.4, 80.0, 48.0, 82.3, 60.7)),
            ("deepseek-vl2", (93.3, 86.0, 84.2, 81.4, 51.1, 83.1, 62.8)),
        )
        for (b, t, split), v in zip(
            (
                ("docvqa", 3, "test"), ("chartqa", 3, "test"), ("textvqa", 3, "val"), ("ai2d", 4, "test"),
                ("mmmu", 4, "val"), ("mmbench", 4, "en test"), ("mathvista", 4, "testmini"),
            ),
            vals,
        )
    ),
    # DeepSeek-V3-Base and DeepSeek-V3 (model card; Codeforces rating from the R1 card)
    *_table("deepseek-v3-base", V3_CARD, V3_BASE, {
        "bbh": 87.5, "mmlu": 87.1, "mmlu-redux": 86.2, "mmlu-pro": 64.4, "drop": 89.0, "arc-challenge": 95.3,
        "hellaswag": 88.9, "piqa": 84.7, "winogrande": 84.9, "triviaqa": 82.9, "natural-questions": 40.0,
        "agieval": 79.6, "humaneval": 65.2, "mbpp": 75.4, "gsm8k": 89.3, "math": 61.6, "mgsm": 79.8,
        "c-eval": 90.1, "cmmlu": 88.8,
    }, V3_BASE_SHOTS),
    _s("deepseek-v3-base", "livecodebench", 19.4, V3_CARD, V3_BASE, ("Variant", "LiveCodeBench-Base, Pass@1"),
       _shots("3-shot")),
    *_table("deepseek-v3", V3_CARD, V3_CHAT, {
        "mmlu": 88.5, "mmlu-redux": 89.1, "mmlu-pro": 75.9, "gpqa-diamond": 59.1, "simpleqa": 24.9,
        "swe-bench-verified": 42.0, "aider-polyglot": 49.6, "aime-2024": 39.2, "math-500": 90.2,
        "c-eval": 86.5, "arena-hard": 85.5, "alpacaeval-2": 70.0,
    }),
    _s("deepseek-v3", "drop", 91.6, V3_CARD, V3_CHAT, ("Shots", "3-shot")),
    _s("deepseek-v3", "ifeval", 86.1, V3_CARD, V3_CHAT, ("Metric", "Prompt strict")),
    _s("deepseek-v3", "livecodebench", 40.5, V3_CARD, V3_CHAT, ("Metric", "Pass@1-COT"),
       ("Also reported", "37.6 (Pass@1)")),
    _s("deepseek-v3", "codeforces", 1134, R1_CARD, _row("DeepSeek-R1 model card evaluation table, DeepSeek V3 column"),
       ("Also reported", "58.7 percentile")),
    # DeepSeek-R1 and distilled models (model card)
    *_table("deepseek-r1", R1_CARD, R1_TABLE, {
        "mmlu": 90.8, "mmlu-redux": 92.9, "mmlu-pro": 84.0, "gpqa-diamond": 71.5, "simpleqa": 30.1,
        "alpacaeval-2": 87.6, "arena-hard": 92.3, "swe-bench-verified": 49.2, "aider-polyglot": 53.3,
        "aime-2024": 79.8, "math-500": 97.3, "c-eval": 91.8,
    }),
    _s("deepseek-r1", "drop", 92.2, R1_CARD, R1_TABLE, ("Shots", "3-shot")),
    _s("deepseek-r1", "ifeval", 83.3, R1_CARD, R1_TABLE, ("Metric", "Prompt strict")),
    _s("deepseek-r1", "livecodebench", 65.9, R1_CARD, R1_TABLE, ("Metric", "Pass@1-COT")),
    _s("deepseek-r1", "codeforces", 2029, R1_CARD, R1_TABLE, ("Also reported", "96.3 percentile")),
    *(
        item
        for m, aime, aime_cons, math500, gpqa, lcb, cf in (
            ("deepseek-r1-distill-qwen-1-5b", 28.9, "52.7", 83.9, 33.8, 16.9, 954),
            ("deepseek-r1-distill-qwen-7b", 55.5, "83.3", 92.8, 49.1, 37.6, 1189),
            ("deepseek-r1-distill-qwen-14b", 69.7, "80.0", 93.9, 59.1, 53.1, 1481),
            ("deepseek-r1-distill-qwen-32b", 72.6, "83.3", 94.3, 62.1, 57.2, 1691),
            ("deepseek-r1-distill-llama-8b", 50.4, "80.0", 89.1, 49.0, 39.6, 1205),
            ("deepseek-r1-distill-llama-70b", 70.0, "86.7", 94.5, 65.2, 57.5, 1633),
        )
        for item in (
            _s(m, "aime-2024", aime, R1_CARD, R1_DISTILL, ("Metric", "pass@1"),
               ("Also reported", f"{aime_cons} (cons@64)")),
            _s(m, "math-500", math500, R1_CARD, R1_DISTILL, ("Metric", "pass@1")),
            _s(m, "gpqa-diamond", gpqa, R1_CARD, R1_DISTILL, ("Metric", "pass@1")),
            _s(m, "livecodebench", lcb, R1_CARD, R1_DISTILL, ("Metric", "pass@1")),
            _s(m, "codeforces", cf, R1_CARD, R1_DISTILL, ("Metric", "CodeForces rating")),
        )
    ),
    # DeepSeek-V3-0324 (own card, then the V3.1 card comparison column)
    _s("deepseek-v3-0324", "mmlu-pro", 81.2, V3_0324_CARD, _row("DeepSeek-V3-0324 model card reasoning list")),
    _s("deepseek-v3-0324", "gpqa-diamond", 68.4, V3_0324_CARD, _row("DeepSeek-V3-0324 model card reasoning list")),
    _s("deepseek-v3-0324", "livecodebench", 49.2, V3_0324_CARD, _row("DeepSeek-V3-0324 model card reasoning list"),
       ("Also reported", "43.0 (2408-2505, DeepSeek-V3.1 model card)")),
    *_table("deepseek-v3-0324", V31_CARD, _row("DeepSeek-V3.1 model card evaluation table, DeepSeek V3 0324 column"), {
        "mmlu-redux": 90.5, "aider-polyglot": 55.1, "swe-bench-verified": 45.4, "aime-2024": 59.4,
        "aime-2025": 51.3,
    }),
    # DeepSeek-R1-0528 (model card)
    *_table("deepseek-r1-0528", R1_0528_CARD, R1_0528, {
        "mmlu-redux": 93.4, "mmlu-pro": 85.0, "gpqa-diamond": 81.0, "simpleqa": 27.8, "hle": 17.7,
        "swe-bench-verified": 57.6, "aider-polyglot": 71.6, "aime-2024": 91.4, "aime-2025": 87.5,
    }),
    _s("deepseek-r1-0528", "livecodebench", 73.3, R1_0528_CARD, R1_0528, ("Window", "2408-2505")),
    _s("deepseek-r1-0528", "codeforces", 1930, R1_0528_CARD, R1_0528, ("Variant", "Codeforces-Div1 rating")),
    _s("deepseek-r1-0528", "browsecomp", 8.9, V31_CARD,
       _row("DeepSeek-V3.1 model card evaluation table, DeepSeek R1 0528 column"),
       ("Harness", "Pre-defined search workflow")),
    *_table("deepseek-r1-0528-qwen3-8b", R1_0528_CARD, _row("DeepSeek-R1-0528 model card, DeepSeek-R1-0528-Qwen3-8B row"), {
        "aime-2024": 86.0, "aime-2025": 76.3, "gpqa-diamond": 61.1,
    }),
    _s("deepseek-r1-0528-qwen3-8b", "livecodebench", 60.5, R1_0528_CARD,
       _row("DeepSeek-R1-0528 model card, DeepSeek-R1-0528-Qwen3-8B row"), ("Window", "2408-2505")),
    # DeepSeek-V3.1 (model card; first listed column is non-thinking)
    _s("deepseek-v3-1", "mmlu-redux", 91.8, V31_CARD, V31, NON_THINKING, ("Also reported", "93.7 (thinking)")),
    _s("deepseek-v3-1", "mmlu-pro", 83.7, V31_CARD, V31, NON_THINKING, ("Also reported", "84.8 (thinking)")),
    _s("deepseek-v3-1", "gpqa-diamond", 74.9, V31_CARD, V31, NON_THINKING, ("Also reported", "80.1 (thinking)")),
    _s("deepseek-v3-1", "hle", 15.9, V31_CARD, V31, THINKING),
    _s("deepseek-v3-1", "browsecomp", 30.0, V31_CARD, V31, THINKING, ("Harness", "Internal search agent framework")),
    _s("deepseek-v3-1", "livecodebench", 56.4, V31_CARD, V31, NON_THINKING, ("Window", "2408-2505"),
       ("Also reported", "74.8 (thinking)")),
    _s("deepseek-v3-1", "codeforces", 2091, V31_CARD, V31, THINKING, ("Variant", "Codeforces-Div1 rating")),
    _s("deepseek-v3-1", "aider-polyglot", 68.4, V31_CARD, V31, NON_THINKING, ("Also reported", "76.3 (thinking)")),
    _s("deepseek-v3-1", "swe-bench-verified", 66.0, V31_CARD, V31, NON_THINKING, ("Harness", "Agent mode")),
    _s("deepseek-v3-1", "aime-2024", 66.3, V31_CARD, V31, NON_THINKING, ("Also reported", "93.1 (thinking)")),
    _s("deepseek-v3-1", "aime-2025", 49.8, V31_CARD, V31, NON_THINKING, ("Also reported", "88.4 (thinking)")),
    # DeepSeek-V3.1-Terminus and V3.2-Exp (model cards)
    *_table("deepseek-v3-1-terminus", V31_TERMINUS_CARD, TERMINUS, {
        "mmlu-pro": 85.0, "gpqa-diamond": 80.7, "hle": 21.7, "livecodebench": 74.9, "codeforces": 2046,
        "aider-polyglot": 76.1,
    }),
    *_table("deepseek-v3-1-terminus", V31_TERMINUS_CARD, TERMINUS_AGENT, {
        "browsecomp": 38.5, "swe-bench-verified": 68.4,
    }),
    *_table("deepseek-v3-2-exp", V32_EXP_CARD, V32_EXP, {
        "mmlu-pro": 85.0, "gpqa-diamond": 79.9, "hle": 19.8, "livecodebench": 74.1, "aime-2025": 89.3,
        "codeforces": 2121, "aider-polyglot": 74.5,
    }),
    *_table("deepseek-v3-2-exp", V32_EXP_CARD, V32_EXP_AGENT, {
        "browsecomp": 40.1, "swe-bench-verified": 67.8,
    }),
    # DeepSeek-V3.2-Speciale (technical report Table 3)
    *_table("deepseek-v3-2-speciale", V32_PAPER, _row("DeepSeek-V3.2 report Table 3, reasoning models"), {
        "aime-2025": 96.0, "gpqa-diamond": 85.7, "hle": 30.6,
    }),
    _s("deepseek-v3-2-speciale", "livecodebench", 88.7, V32_PAPER,
       _row("DeepSeek-V3.2 report Table 3, reasoning models"), ("Metric", "Pass@1-COT")),
    _s("deepseek-v3-2-speciale", "codeforces", 2701, V32_PAPER,
       _row("DeepSeek-V3.2 report Table 3, reasoning models"), ("Metric", "CodeForces rating")),
    # DeepSeek-V4 base checkpoints (V4 model card)
    *_table("deepseek-v4-flash-base", V4_FLASH_CARD, V4_BASE, {
        "agieval": 82.6, "mmlu": 88.7, "mmlu-redux": 89.4, "mmlu-pro": 68.3, "c-eval": 92.1, "cmmlu": 90.4,
        "triviaqa": 82.8, "bbh": 86.9, "drop": 88.6, "hellaswag": 85.7, "winogrande": 79.5,
        "humaneval": 69.5, "gsm8k": 90.8, "math": 57.4, "mgsm": 85.7,
    }, V4_BASE_SHOTS),
    *_table("deepseek-v4-pro-base", V4_FLASH_CARD, V4_BASE, {
        "agieval": 83.1, "mmlu": 90.1, "mmlu-redux": 90.8, "mmlu-pro": 73.5, "c-eval": 93.1, "cmmlu": 90.8,
        "triviaqa": 85.6, "bbh": 87.5, "drop": 88.7, "hellaswag": 88.0, "winogrande": 81.5,
        "humaneval": 76.8, "gsm8k": 92.6, "math": 64.5, "mgsm": 84.4,
    }, V4_BASE_SHOTS),
    # Archived catalog model deepseek-v4-flash (preview): V4 card modes table and the 0731 card column
    _s("deepseek-v4-flash", "mmlu-pro", 83.0, V4_FLASH_CARD, V4_MODES, NON_THINKING,
       ("Also reported", "86.4 (High), 86.2 (Max)")),
    _s("deepseek-v4-flash", "gpqa-diamond", 71.2, V4_FLASH_CARD, V4_MODES, NON_THINKING,
       ("Also reported", "87.4 (High), 88.1 (Max)")),
    _s("deepseek-v4-flash", "hle", 8.1, V4_FLASH_CARD, V4_MODES, NON_THINKING,
       ("Also reported", "29.4 (High), 34.8 (Max)")),
    _s("deepseek-v4-flash", "livecodebench", 55.2, V4_FLASH_CARD, V4_MODES, NON_THINKING,
       ("Also reported", "88.4 (High), 91.6 (Max)")),
    _s("deepseek-v4-flash", "codeforces", 2816, V4_FLASH_CARD, V4_MODES, ("Mode", "Think High"),
       ("Also reported", "3052 (Max)")),
    _s("deepseek-v4-flash", "swe-bench-verified", 73.7, V4_FLASH_CARD, V4_MODES, NON_THINKING,
       ("Also reported", "78.6 (High), 79.0 (Max)")),
    _s("deepseek-v4-flash", "swe-bench-pro", 49.1, V4_FLASH_CARD, V4_MODES, NON_THINKING,
       ("Also reported", "52.3 (High), 52.6 (Max)")),
    _s("deepseek-v4-flash", "browsecomp", 53.5, V4_FLASH_CARD, V4_MODES, ("Mode", "Think High"),
       ("Also reported", "73.2 (Max)")),
    _s("deepseek-v4-flash", "hle-tools", 40.3, V4_FLASH_CARD, V4_MODES, ("Mode", "Think High"),
       ("Also reported", "45.1 (Max)")),
    *_table("deepseek-v4-flash", V4_FLASH_0731_CARD,
            _row("DeepSeek-V4-Flash-0731 model card, DeepSeek-V4-Flash (Preview) column"), {
                "terminal-bench-2-1": 61.8, "nl2repo": 39.4, "cybergym": 38.7, "toolathlon-verified": 49.7,
            }),
    # DeepSeek-V4-Flash-0731 and V4-Flash-Vision-Exp (model cards)
    *_table("deepseek-v4-flash-0731", V4_FLASH_0731_CARD, V4_0731, {
        "terminal-bench-2-1": 82.7, "nl2repo": 54.2, "cybergym": 76.7, "toolathlon-verified": 70.3,
    }),
    *_table("deepseek-v4-flash-vision-exp", V4_FLASH_VISION_EXP_CARD, V4_VISION, {
        "terminal-bench-2-1": 83.9, "nl2repo": 57.7, "cybergym": 75.3, "toolathlon-verified": 75.9,
    }),
)

BENCHMARKS = ()
