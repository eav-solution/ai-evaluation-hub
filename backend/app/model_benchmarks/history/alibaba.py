"""Alibaba (Qwen) model history, 2022-11-30 to 2024-12-31 (stage module; see history/__init__.py)."""

from datetime import date

from app.model_benchmarks.builders import not_applicable_pricing, not_reported_pricing, source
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
QWEN = "Qwen, Alibaba Cloud"


def _src(title: str, url: str, published_at: date | None, publisher: str = QWEN) -> SourceReference:
    return source(title, publisher, "alibaba", url, published_at, verified_at=STAGE_DATE)


def _hf(repo: str) -> SourceReference:
    return _src(f"{repo} model card", f"https://huggingface.co/Qwen/{repo}", None)


def _blog(title: str, slug: str, published_at: date) -> SourceReference:
    return _src(title, f"https://qwenlm.github.io/blog/{slug}/", published_at)


# Release posts, repositories and reports
QWEN_GH = _src("Qwen (QwenLM/Qwen) README", "https://github.com/QwenLM/Qwen", None)
QWENVL_GH = _src("Qwen-VL (QwenLM/Qwen-VL) README", "https://github.com/QwenLM/Qwen-VL", None)
QWENAUDIO_GH = _src("Qwen-Audio (QwenLM/Qwen-Audio) README", "https://github.com/QwenLM/Qwen-Audio", None)
QWEN_1_8B_CHAT_CARD = _src(
    "Qwen-1.8B-Chat model card (archived)",
    "https://web.archive.org/web/20250101020742/https://huggingface.co/Qwen/Qwen-1_8B-Chat",
    None,
)
QWEN_VL_BLOG = _blog("Introducing Qwen-VL", "qwen-vl", date(2024, 1, 25))
QWEN15_BLOG = _blog("Introducing Qwen1.5", "qwen1.5", date(2024, 2, 4))
QWEN15_MOE_BLOG = _blog(
    "Qwen1.5-MoE: Matching 7B Model Performance with 1/3 Activated Parameters", "qwen-moe", date(2024, 3, 28)
)
QWEN15_32B_BLOG = _blog(
    "Qwen1.5-32B: Fitting the Capstone of the Qwen1.5 Language Model Series", "qwen1.5-32b", date(2024, 4, 2)
)
CODEQWEN_BLOG = _blog("Code with CodeQwen1.5", "codeqwen1.5", date(2024, 4, 16))
QWEN15_110B_BLOG = _blog(
    "Qwen1.5-110B: The First 100B+ Model of the Qwen1.5 Series", "qwen1.5-110b", date(2024, 4, 25)
)
QWEN_MAX_0428_BLOG = _blog("Notes on Qwen-Max-0428", "qwen-max-0428", date(2024, 5, 11))
QWEN2_BLOG = _blog("Hello Qwen2", "qwen2", date(2024, 6, 7))
QWEN2_REPORT = _src("Qwen2 Technical Report", "https://arxiv.org/abs/2407.10671", date(2024, 7, 15))
QWEN2_MATH_BLOG = _blog("Introducing Qwen2-Math", "qwen2-math", date(2024, 8, 8))
QWEN2_AUDIO_BLOG = _blog("Qwen2-Audio: Chat with Your Voice!", "qwen2-audio", date(2024, 8, 9))
QWEN2_VL_BLOG = _blog("Qwen2-VL: To See the World More Clearly", "qwen2-vl", date(2024, 8, 29))
QWEN25_BLOG = _blog("Qwen2.5: A Party of Foundation Models!", "qwen2.5", date(2024, 9, 19))
QWEN25_LLM_BLOG = _blog("Qwen2.5-LLM: Extending the boundary of LLMs", "qwen2.5-llm", date(2024, 9, 19))
QWEN25_CODER_BLOG = _blog("Qwen2.5-Coder: Code More, Learn More!", "qwen2.5-coder", date(2024, 9, 19))
QWEN25_MATH_BLOG = _blog(
    "Qwen2.5-Math: The world's leading open-sourced mathematical LLMs", "qwen2.5-math", date(2024, 9, 19)
)
QWEN25_CODER_REPORT = _src("Qwen2.5-Coder Technical Report", "https://arxiv.org/abs/2409.12186", date(2024, 9, 18))
QWEN25_MATH_REPORT = _src("Qwen2.5-Math Technical Report", "https://arxiv.org/abs/2409.12122", date(2024, 9, 18))
QWEN25_CODER_FAMILY_BLOG = _blog(
    "Qwen2.5-Coder Series: Powerful, Diverse, Practical.", "qwen2.5-coder-family", date(2024, 11, 12)
)
QWEN25_TURBO_BLOG = _blog("Extending the Context Length to 1M Tokens!", "qwen2.5-turbo", date(2024, 11, 15))
QWQ_BLOG = _blog("QwQ: Reflect Deeply on the Boundaries of the Unknown", "qwq-32b-preview", date(2024, 11, 28))
QVQ_BLOG = _blog("QVQ: To See the World with Wisdom", "qvq-72b-preview", date(2024, 12, 25))

# Alibaba Cloud DashScope / Model Studio (China site) pages, archived
DASHSCOPE_BILLING_2023_12 = _src(
    "DashScope Tongyi Qianwen metering and billing (archived 2023-12-28)",
    "https://web.archive.org/web/20231228121058/https://help.aliyun.com/zh/dashscope/developer-reference/"
    "tongyi-thousand-questions-metering-and-billing",
    None,
    "Alibaba Cloud",
)
MODELS_2024_09 = _src(
    "Model Studio model list (archived 2024-09-30)",
    "https://web.archive.org/web/20240930220855/https://help.aliyun.com/zh/model-studio/getting-started/models",
    None,
    "Alibaba Cloud",
)
MODELS_2024_12 = _src(
    "Model Studio model list (archived 2024-12-09)",
    "https://web.archive.org/web/20241209161155/https://help.aliyun.com/zh/model-studio/getting-started/models",
    None,
    "Alibaba Cloud",
)
MODELS_2025_01 = _src(
    "Model Studio model list (archived 2025-01-05)",
    "https://web.archive.org/web/20250105132852/https://help.aliyun.com/zh/model-studio/getting-started/models",
    None,
    "Alibaba Cloud",
)

TEXT = (Modality.TEXT,)
TEXT_IMAGE = (Modality.TEXT, Modality.IMAGE)
TEXT_IMAGE_VIDEO = (Modality.TEXT, Modality.IMAGE, Modality.VIDEO)
TEXT_AUDIO = (Modality.TEXT, Modality.AUDIO)
FRONTIER, MID, LITE = ModelTier.FRONTIER, ModelTier.MID_RANGE, ModelTier.LITE

CNY_RULE = "CNY price with no first-party CNY-to-USD rate, so not converted; per-1K prices x1000 = per 1M."
SNAPSHOT_RULE = "Alibaba Cloud names snapshots by date (qwen-plus-0624 is the 2024-06-24 snapshot)."
OPEN_LITE = "Small open-weight size at release ({when}); Alibaba's API Max and Plus tiers sat above it."
OPEN_TOP = "Largest open-weight size of its line at release ({when}); Alibaba's API flagship Qwen-Max sat above it."


def _cny(page: str, inp: str, out: str | None = None) -> str:
    price = f"{inp} CNY input / {out} CNY output per 1K tokens" if out else f"{inp} CNY per 1K tokens"
    return f"Listed at {price} on the {page} archived Model Studio (China) page, not verified as launch price. {CNY_RULE}"


def _free(page: str, text: str) -> str:
    return f"The {page} archived Model Studio (China) page lists no token price: {text}; not verified as launch status."


def _open(
    model_id: str,
    name: str,
    tier: ModelTier,
    tier_reason: str,
    released: date,
    context: int | None,
    spec: SourceReference,
    release_source: SourceReference,
    *,
    api: tuple[str, SourceReference, str] | None = None,
    inputs: tuple[Modality, ...] = TEXT,
) -> ModelRecord:
    """Open-weight release; `api` = (API model id, archived page, price note) when Alibaba also served it."""
    if api is None:
        availability = Availability.OFFICIAL_WEIGHTS
        api_id = None
        pricing: ModelPricing = not_applicable_pricing(
            release_source, "Weights-only release on Hugging Face and ModelScope; no Alibaba API price."
        )
    else:
        availability = Availability.OFFICIAL_API_AND_WEIGHTS
        api_id, page, note = api
        pricing = not_reported_pricing(page, note)
    return ModelRecord(
        id=model_id,
        display_name=name,
        api_model_id=api_id,
        provider_id="alibaba",
        tier=tier,
        tier_reason=tier_reason,
        release_date=released,
        context_window_tokens=context,
        input_modalities=inputs,
        output_modalities=TEXT,
        weights_status=WeightsStatus.OPEN_WEIGHT,
        availability=availability,
        pricing=pricing,
        specification_source=spec,
        verified_at=STAGE_DATE,
        archived_at=STAGE_DATE,
    )


def _api(
    model_id: str,
    name: str,
    api_id: str,
    tier: ModelTier,
    tier_reason: str,
    released: date,
    context: int | None,
    page: SourceReference,
    price_note: str,
    inputs: tuple[Modality, ...] = TEXT,
) -> ModelRecord:
    return ModelRecord(
        id=model_id,
        display_name=name,
        api_model_id=api_id,
        provider_id="alibaba",
        tier=tier,
        tier_reason=tier_reason,
        release_date=released,
        context_window_tokens=context,
        input_modalities=inputs,
        output_modalities=TEXT,
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=not_reported_pricing(page, price_note),
        specification_source=page,
        verified_at=STAGE_DATE,
        archived_at=STAGE_DATE,
    )


S23, D24, J25 = "2024-09-30", "2024-12-09", "2025-01-05"
FREE_TRIAL = "free trial only, unavailable once the free quota is used"
LIMITED_FREE = "free for a limited time"

MODELS: tuple[ModelRecord, ...] = (
    # Qwen (first generation), August-November 2023
    _open("qwen-7b", "Qwen-7B", LITE, OPEN_LITE.format(when="August 2023") + " Base model.",
          date(2023, 8, 3), 8192, _hf("Qwen-7B"), QWEN_GH),
    _open("qwen-7b-chat", "Qwen-7B-Chat", LITE, OPEN_LITE.format(when="August 2023") + " Chat model.",
          date(2023, 8, 3), 8192, _hf("Qwen-7B-Chat"), QWEN_GH,
          api=("qwen-7b-chat", MODELS_2024_09, _cny(S23, "0.006", "0.006"))),
    _open("qwen-14b", "Qwen-14B", LITE, OPEN_LITE.format(when="September 2023") + " Base model.",
          date(2023, 9, 25), 2048, _hf("Qwen-14B"), QWEN_GH),
    _open("qwen-14b-chat", "Qwen-14B-Chat", LITE, OPEN_LITE.format(when="September 2023") + " Chat model.",
          date(2023, 9, 25), 2048, _hf("Qwen-14B-Chat"), QWEN_GH,
          api=("qwen-14b-chat", MODELS_2024_09, _cny(S23, "0.008", "0.008"))),
    _open("qwen-1-8b", "Qwen-1.8B", LITE, OPEN_LITE.format(when="November 2023") + " Base model.",
          date(2023, 11, 30), 8192, _hf("Qwen-1_8B"), QWEN_GH),
    _open("qwen-1-8b-chat", "Qwen-1.8B-Chat", LITE, OPEN_LITE.format(when="November 2023") + " Chat model.",
          date(2023, 11, 30), 8192, QWEN_1_8B_CHAT_CARD, QWEN_GH,
          api=("qwen-1.8b-chat", MODELS_2024_09, _free(S23, LIMITED_FREE))),
    _open("qwen-72b", "Qwen-72B", MID, OPEN_TOP.format(when="November 2023") + " Base model.",
          date(2023, 11, 30), 32768, _hf("Qwen-72B"), QWEN_GH),
    _open("qwen-72b-chat", "Qwen-72B-Chat", MID, OPEN_TOP.format(when="November 2023") + " Chat model.",
          date(2023, 11, 30), 32768, _hf("Qwen-72B-Chat"), QWEN_GH,
          api=("qwen-72b-chat", MODELS_2024_09, _cny(S23, "0.02", "0.02"))),
    _open("qwen-vl", "Qwen-VL", LITE,
          "First Qwen vision-language model at release (August 2023), a 7B-based open model; base checkpoint.",
          date(2023, 8, 22), None, QWENVL_GH, QWENVL_GH, inputs=TEXT_IMAGE,
          api=("qwen-vl-v1", MODELS_2024_09, _free(S23, FREE_TRIAL))),
    _open("qwen-vl-chat", "Qwen-VL-Chat", LITE,
          "Chat version of the first open Qwen vision-language model at release (August 2023).",
          date(2023, 8, 22), None, QWENVL_GH, QWENVL_GH, inputs=TEXT_IMAGE,
          api=("qwen-vl-chat-v1", MODELS_2024_09, _free(S23, FREE_TRIAL))),
    _open("qwen-audio", "Qwen-Audio", LITE,
          "First Qwen audio-language model at release (November 2023); audio and text in, text out. Base checkpoint.",
          date(2023, 11, 30), None, QWENAUDIO_GH, QWENAUDIO_GH, inputs=TEXT_AUDIO),
    _open("qwen-audio-chat", "Qwen-Audio-Chat", LITE,
          "Chat version of the first Qwen audio-language model at release (November 2023).",
          date(2023, 11, 30), None, QWENAUDIO_GH, QWENAUDIO_GH, inputs=TEXT_AUDIO,
          api=("qwen-audio-chat", MODELS_2024_09, _free(S23, FREE_TRIAL))),
    # Qwen1.5, February-April 2024
    *(
        _open(f"qwen1-5-{size.lower().replace('.', '-')}", f"Qwen1.5-{size}", LITE,
              OPEN_LITE.format(when="February 2024") + " Base model.", date(2024, 2, 4), 32768,
              QWEN15_BLOG, QWEN15_BLOG)
        for size in ("0.5B", "1.8B", "4B", "7B", "14B")
    ),
    _open("qwen1-5-0-5b-chat", "Qwen1.5-0.5B-Chat", LITE, OPEN_LITE.format(when="February 2024") + " Chat model.",
          date(2024, 2, 4), 32768, QWEN15_BLOG, QWEN15_BLOG,
          api=("qwen1.5-0.5b-chat", MODELS_2024_09, _free(S23, LIMITED_FREE))),
    _open("qwen1-5-1-8b-chat", "Qwen1.5-1.8B-Chat", LITE, OPEN_LITE.format(when="February 2024") + " Chat model.",
          date(2024, 2, 4), 32768, QWEN15_BLOG, QWEN15_BLOG,
          api=("qwen1.5-1.8b-chat", MODELS_2024_09, _free(S23, LIMITED_FREE))),
    _open("qwen1-5-4b-chat", "Qwen1.5-4B-Chat", LITE, OPEN_LITE.format(when="February 2024") + " Chat model.",
          date(2024, 2, 4), 32768, QWEN15_BLOG, QWEN15_BLOG),
    _open("qwen1-5-7b-chat", "Qwen1.5-7B-Chat", LITE, OPEN_LITE.format(when="February 2024") + " Chat model.",
          date(2024, 2, 4), 32768, QWEN15_BLOG, QWEN15_BLOG,
          api=("qwen1.5-7b-chat", MODELS_2024_09, _cny(S23, "0.001", "0.002"))),
    _open("qwen1-5-14b-chat", "Qwen1.5-14B-Chat", LITE, OPEN_LITE.format(when="February 2024") + " Chat model.",
          date(2024, 2, 4), 32768, QWEN15_BLOG, QWEN15_BLOG,
          api=("qwen1.5-14b-chat", MODELS_2024_09, _cny(S23, "0.002", "0.004"))),
    _open("qwen1-5-72b", "Qwen1.5-72B", MID, OPEN_TOP.format(when="February 2024") + " Base model.",
          date(2024, 2, 4), 32768, QWEN15_BLOG, QWEN15_BLOG),
    _open("qwen1-5-72b-chat", "Qwen1.5-72B-Chat", MID, OPEN_TOP.format(when="February 2024") + " Chat model.",
          date(2024, 2, 4), 32768, QWEN15_BLOG, QWEN15_BLOG,
          api=("qwen1.5-72b-chat", MODELS_2024_09, _cny(S23, "0.005", "0.01"))),
    _open("qwen1-5-moe-a2-7b", "Qwen1.5-MoE-A2.7B", LITE,
          "Small MoE open-weight model (2.7B activated) at release (March 2024). Base model.",
          date(2024, 3, 28), None, QWEN15_MOE_BLOG, QWEN15_MOE_BLOG),
    _open("qwen1-5-moe-a2-7b-chat", "Qwen1.5-MoE-A2.7B-Chat", LITE,
          "Small MoE open-weight model (2.7B activated) at release (March 2024). Chat model.",
          date(2024, 3, 28), None, QWEN15_MOE_BLOG, QWEN15_MOE_BLOG),
    _open("qwen1-5-32b", "Qwen1.5-32B", LITE, OPEN_LITE.format(when="April 2024") + " Base model.",
          date(2024, 4, 2), 32768, _hf("Qwen1.5-32B"), QWEN15_32B_BLOG),
    _open("qwen1-5-32b-chat", "Qwen1.5-32B-Chat", LITE, OPEN_LITE.format(when="April 2024") + " Chat model.",
          date(2024, 4, 2), 32768, _hf("Qwen1.5-32B-Chat"), QWEN15_32B_BLOG,
          api=("qwen1.5-32b-chat", MODELS_2024_09, _cny(S23, "0.0035", "0.007"))),
    _open("codeqwen1-5-7b", "CodeQwen1.5-7B", LITE,
          "7B open-weight code model at release (April 2024), below Alibaba's API tiers. Base model.",
          date(2024, 4, 16), 65536, CODEQWEN_BLOG, CODEQWEN_BLOG),
    _open("codeqwen1-5-7b-chat", "CodeQwen1.5-7B-Chat", LITE,
          "7B open-weight code model at release (April 2024), below Alibaba's API tiers. Chat model.",
          date(2024, 4, 16), 65536, CODEQWEN_BLOG, CODEQWEN_BLOG),
    _open("qwen1-5-110b", "Qwen1.5-110B", MID,
          OPEN_TOP.format(when="April 2024") + " Base model; first 100B+ Qwen1.5 model.",
          date(2024, 4, 25), 32768, QWEN15_110B_BLOG, QWEN15_110B_BLOG),
    _open("qwen1-5-110b-chat", "Qwen1.5-110B-Chat", MID,
          OPEN_TOP.format(when="April 2024") + " Chat model; first 100B+ Qwen1.5 model.",
          date(2024, 4, 25), 32768, QWEN15_110B_BLOG, QWEN15_110B_BLOG,
          api=("qwen1.5-110b-chat", MODELS_2024_09, _cny(S23, "0.007", "0.014"))),
    # Qwen2, June 2024 (instruct context lengths from the Qwen2 post's model table, which lists instruction-tuned
    # models; the post says all base models were pretrained on 32K-token contexts)
    _open("qwen2-0-5b", "Qwen2-0.5B", LITE, OPEN_LITE.format(when="June 2024") + " Base model.",
          date(2024, 6, 7), 32768, QWEN2_BLOG, QWEN2_BLOG),
    _open("qwen2-0-5b-instruct", "Qwen2-0.5B-Instruct", LITE, OPEN_LITE.format(when="June 2024") + " Instruct model.",
          date(2024, 6, 7), 32768, QWEN2_BLOG, QWEN2_BLOG,
          api=("qwen2-0.5b-instruct", MODELS_2024_09, _free(S23, LIMITED_FREE))),
    _open("qwen2-1-5b", "Qwen2-1.5B", LITE, OPEN_LITE.format(when="June 2024") + " Base model.",
          date(2024, 6, 7), 32768, QWEN2_BLOG, QWEN2_BLOG),
    _open("qwen2-1-5b-instruct", "Qwen2-1.5B-Instruct", LITE, OPEN_LITE.format(when="June 2024") + " Instruct model.",
          date(2024, 6, 7), 32768, QWEN2_BLOG, QWEN2_BLOG,
          api=("qwen2-1.5b-instruct", MODELS_2024_09, _free(S23, LIMITED_FREE))),
    _open("qwen2-7b", "Qwen2-7B", LITE, OPEN_LITE.format(when="June 2024") + " Base model.",
          date(2024, 6, 7), 32768, QWEN2_BLOG, QWEN2_BLOG),
    _open("qwen2-7b-instruct", "Qwen2-7B-Instruct", LITE, OPEN_LITE.format(when="June 2024") + " Instruct model.",
          date(2024, 6, 7), 131072, _hf("Qwen2-7B-Instruct"), QWEN2_BLOG,
          api=("qwen2-7b-instruct", MODELS_2024_09, _cny(S23, "0.001", "0.002"))),
    _open("qwen2-57b-a14b", "Qwen2-57B-A14B", LITE,
          "MoE open-weight model (14B activated) at release (June 2024), below Qwen2-72B and the API tiers. Base model.",
          date(2024, 6, 7), 32768, QWEN2_BLOG, QWEN2_BLOG),
    _open("qwen2-57b-a14b-instruct", "Qwen2-57B-A14B-Instruct", LITE,
          "MoE open-weight model (14B activated) at release (June 2024), below Qwen2-72B and the API tiers. "
          "Instruct model.",
          date(2024, 6, 7), 65536, _hf("Qwen2-57B-A14B-Instruct"), QWEN2_BLOG,
          api=("qwen2-57b-a14b-instruct", MODELS_2024_09, _cny(S23, "0.0035", "0.007"))),
    _open("qwen2-72b", "Qwen2-72B", MID, OPEN_TOP.format(when="June 2024") + " Base model.",
          date(2024, 6, 7), 32768, QWEN2_BLOG, QWEN2_BLOG),
    _open("qwen2-72b-instruct", "Qwen2-72B-Instruct", MID, OPEN_TOP.format(when="June 2024") + " Instruct model.",
          date(2024, 6, 7), 131072, _hf("Qwen2-72B-Instruct"), QWEN2_BLOG,
          api=("qwen2-72b-instruct", MODELS_2024_09, _cny(S23, "0.005", "0.01"))),
    # Qwen2 specialist lines, August-September 2024
    *(
        _open(f"qwen2-math-{size.lower().replace('.', '-')}", f"Qwen2-Math-{size}",
              MID if size == "72B" else LITE,
              ("Largest" if size == "72B" else "Smaller") + " Qwen2-Math open-weight size at release (August 2024). "
              "Base model.",
              date(2024, 8, 8), None, QWEN2_MATH_BLOG, QWEN2_MATH_BLOG)
        for size in ("1.5B", "7B", "72B")
    ),
    _open("qwen2-math-1-5b-instruct", "Qwen2-Math-1.5B-Instruct", LITE,
          "Smaller Qwen2-Math open-weight size at release (August 2024). Instruct model.",
          date(2024, 8, 8), None, QWEN2_MATH_BLOG, QWEN2_MATH_BLOG,
          api=("qwen2-math-1.5b-instruct", MODELS_2024_09, _free(S23, FREE_TRIAL))),
    _open("qwen2-math-7b-instruct", "Qwen2-Math-7B-Instruct", LITE,
          "Smaller Qwen2-Math open-weight size at release (August 2024). Instruct model.",
          date(2024, 8, 8), None, QWEN2_MATH_BLOG, QWEN2_MATH_BLOG,
          api=("qwen2-math-7b-instruct", MODELS_2024_09, _cny(S23, "0.001", "0.002"))),
    _open("qwen2-math-72b-instruct", "Qwen2-Math-72B-Instruct", MID,
          "Largest Qwen2-Math open-weight size at release (August 2024). Instruct model.",
          date(2024, 8, 8), None, QWEN2_MATH_BLOG, QWEN2_MATH_BLOG,
          api=("qwen2-math-72b-instruct", MODELS_2024_09, _cny(S23, "0.004", "0.012"))),
    _open("qwen2-audio-7b", "Qwen2-Audio-7B", LITE,
          "7B open audio-language model at release (August 2024); audio and text in, text out. Base model.",
          date(2024, 8, 9), None, QWEN2_AUDIO_BLOG, QWEN2_AUDIO_BLOG, inputs=TEXT_AUDIO),
    _open("qwen2-audio-7b-instruct", "Qwen2-Audio-7B-Instruct", LITE,
          "7B open audio-language model at release (August 2024); audio and text in, text out. Instruct model.",
          date(2024, 8, 9), None, QWEN2_AUDIO_BLOG, QWEN2_AUDIO_BLOG, inputs=TEXT_AUDIO,
          api=("qwen2-audio-instruct", MODELS_2024_09, _free(S23, FREE_TRIAL))),
    _open("qwen2-vl-2b-instruct", "Qwen2-VL-2B-Instruct", LITE,
          "Smallest Qwen2-VL open-weight size at release (August 2024).",
          date(2024, 8, 29), None, QWEN2_VL_BLOG, QWEN2_VL_BLOG, inputs=TEXT_IMAGE_VIDEO,
          api=("qwen2-vl-2b-instruct", MODELS_2024_12, _free(D24, LIMITED_FREE))),
    _open("qwen2-vl-7b-instruct", "Qwen2-VL-7B-Instruct", LITE,
          "Mid Qwen2-VL open-weight size at release (August 2024).",
          date(2024, 8, 29), None, QWEN2_VL_BLOG, QWEN2_VL_BLOG, inputs=TEXT_IMAGE_VIDEO,
          api=("qwen2-vl-7b-instruct", MODELS_2024_12, _free(D24, FREE_TRIAL))),
    _open("qwen2-vl-72b-instruct", "Qwen2-VL-72B-Instruct", MID,
          "Largest Qwen2-VL open-weight size at release (open-sourced September 2024 with Qwen2.5).",
          date(2024, 9, 19), None, QWEN25_BLOG, QWEN25_BLOG, inputs=TEXT_IMAGE_VIDEO),
    # Qwen2.5, September 2024 (context lengths from the Qwen2.5-LLM post's model card table)
    *(
        _open(f"qwen2-5-{size.lower().replace('.', '-')}", f"Qwen2.5-{size}",
              MID if size == "72B" else LITE,
              (OPEN_TOP if size == "72B" else OPEN_LITE).format(when="September 2024") + " Base model.",
              date(2024, 9, 19), ctx, QWEN25_LLM_BLOG, QWEN25_LLM_BLOG)
        for size, ctx in (("0.5B", 32768), ("1.5B", 32768), ("3B", 32768), ("7B", 131072), ("14B", 131072),
                          ("32B", 131072), ("72B", 131072))
    ),
    *(
        _open(f"qwen2-5-{size.lower().replace('.', '-')}-instruct", f"Qwen2.5-{size}-Instruct",
              MID if size == "72B" else LITE,
              (OPEN_TOP if size == "72B" else OPEN_LITE).format(when="September 2024") + " Instruct model.",
              date(2024, 9, 19), ctx, QWEN25_LLM_BLOG, QWEN25_LLM_BLOG,
              api=(f"qwen2.5-{size.lower()}-instruct", MODELS_2024_09, note))
        for size, ctx, note in (
            ("0.5B", 32768, _free(S23, LIMITED_FREE)),
            ("1.5B", 32768, _free(S23, LIMITED_FREE)),
            ("3B", 32768, _free(S23, LIMITED_FREE)),
            ("7B", 131072, _cny(S23, "0.001", "0.002")),
            ("14B", 131072, _cny(S23, "0.002", "0.006")),
            ("32B", 131072, _cny(S23, "0.0035", "0.007")),
            ("72B", 131072, _cny(S23, "0.004", "0.012")),
        )
    ),
    # Qwen2.5-Coder: 1.5B/7B on 2024-09-19, the other sizes on 2024-11-12
    *(
        _open(f"qwen2-5-coder-{size.lower().replace('.', '-')}", f"Qwen2.5-Coder-{size}", LITE,
              f"{size} open-weight code model at release ({when}), below Alibaba's API tiers. Base model.",
              released, ctx, _hf(f"Qwen2.5-Coder-{size}"), blog)
        for size, ctx, released, when, blog in (
            ("0.5B", 32768, date(2024, 11, 12), "November 2024", QWEN25_CODER_FAMILY_BLOG),
            ("1.5B", 32768, date(2024, 9, 19), "September 2024", QWEN25_CODER_BLOG),
            ("3B", 32768, date(2024, 11, 12), "November 2024", QWEN25_CODER_FAMILY_BLOG),
            ("7B", 131072, date(2024, 9, 19), "September 2024", QWEN25_CODER_BLOG),
            ("14B", 131072, date(2024, 11, 12), "November 2024", QWEN25_CODER_FAMILY_BLOG),
            ("32B", 131072, date(2024, 11, 12), "November 2024", QWEN25_CODER_FAMILY_BLOG),
        )
    ),
    *(
        _open(f"qwen2-5-coder-{size.lower().replace('.', '-')}-instruct", f"Qwen2.5-Coder-{size}-Instruct", LITE,
              f"{size} open-weight code model at release ({when}), below Alibaba's API tiers. Instruct model.",
              released, ctx, _hf(f"Qwen2.5-Coder-{size}-Instruct"), QWEN25_CODER_FAMILY_BLOG,
              api=(f"qwen2.5-coder-{size.lower()}-instruct", page, note))
        for size, ctx, released, when, page, note in (
            ("0.5B", 32768, date(2024, 11, 12), "November 2024", MODELS_2024_12, _free(D24, LIMITED_FREE)),
            ("1.5B", 32768, date(2024, 9, 19), "September 2024", MODELS_2024_09, _free(S23, LIMITED_FREE)),
            ("3B", 32768, date(2024, 11, 12), "November 2024", MODELS_2024_12, _free(D24, LIMITED_FREE)),
            ("7B", 131072, date(2024, 9, 19), "September 2024", MODELS_2024_09, _cny(S23, "0.001", "0.002")),
            ("14B", 131072, date(2024, 11, 12), "November 2024", MODELS_2024_12, _cny(D24, "0.002", "0.006")),
            ("32B", 131072, date(2024, 11, 12), "November 2024", MODELS_2024_12, _cny(D24, "0.0035", "0.007")),
        )
    ),
    # Qwen2.5-Math, September 2024
    *(
        _open(f"qwen2-5-math-{size.lower().replace('.', '-')}", f"Qwen2.5-Math-{size}",
              MID if size == "72B" else LITE,
              ("Largest" if size == "72B" else "Smaller") + " Qwen2.5-Math open-weight size at release "
              "(September 2024). Base model.",
              date(2024, 9, 19), None, QWEN25_MATH_BLOG, QWEN25_MATH_BLOG)
        for size in ("1.5B", "7B", "72B")
    ),
    *(
        _open(f"qwen2-5-math-{size.lower().replace('.', '-')}-instruct", f"Qwen2.5-Math-{size}-Instruct",
              MID if size == "72B" else LITE,
              ("Largest" if size == "72B" else "Smaller") + " Qwen2.5-Math open-weight size at release "
              "(September 2024). Instruct model.",
              date(2024, 9, 19), None, QWEN25_MATH_BLOG, QWEN25_MATH_BLOG,
              api=(f"qwen2.5-math-{size.lower()}-instruct", MODELS_2024_09, note))
        for size, note in (
            ("1.5B", _free(S23, LIMITED_FREE)),
            ("7B", _cny(S23, "0.001", "0.002")),
            ("72B", _cny(S23, "0.004", "0.012")),
        )
    ),
    # Reasoning previews, November-December 2024
    _open("qwq-32b-preview", "QwQ-32B-Preview", LITE,
          "Experimental 32B open-weight reasoning preview at release (November 2024), below Alibaba's API Max tier.",
          date(2024, 11, 28), 32768, _hf("QwQ-32B-Preview"), QWQ_BLOG,
          api=("qwq-32b-preview", MODELS_2024_12, _free(D24, FREE_TRIAL))),
    _open("qvq-72b-preview", "QVQ-72B-Preview", MID,
          "Experimental 72B open-weight visual reasoning preview at release (December 2024), built on Qwen2-VL-72B.",
          date(2024, 12, 25), None, QVQ_BLOG, QVQ_BLOG, inputs=TEXT_IMAGE),
    # Closed API snapshots (DashScope / Model Studio); release date = snapshot date in the id
    _api("qwen-max-1201", "Qwen-Max (1201)", "qwen-max-1201", FRONTIER,
         "Dated snapshot of Qwen-Max, Alibaba's flagship API model at release (December 2023). " + SNAPSHOT_RULE,
         date(2023, 12, 1), None, DASHSCOPE_BILLING_2023_12,
         "The 2023-12-28 archived DashScope billing page lists qwen-max-1201 as free for a limited time "
         "(限时免费开放中); no token price."),
    *(
        _api(f"qwen-max-{iso}", f"Qwen-Max ({iso})", f"qwen-max-{iso}", FRONTIER,
             f"Snapshot of Qwen-Max, Alibaba's flagship API model at release ({month}). Also qwen-max-{short}. "
             + SNAPSHOT_RULE,
             date.fromisoformat(iso), ctx, MODELS_2024_09, _cny(S23, inp, out))
        for iso, short, month, ctx, inp, out in (
            ("2024-01-07", "0107", "January 2024", 8000, "0.04", "0.12"),
            ("2024-04-03", "0403", "April 2024", 8000, "0.04", "0.12"),
            ("2024-04-28", "0428", "April 2024", 8000, "0.04", "0.12"),
            ("2024-09-19", "0919", "September 2024", 32768, "0.02", "0.06"),
        )
    ),
    *(
        _api(f"qwen-plus-{iso}", f"Qwen-Plus ({iso})", f"qwen-plus-{iso}", MID,
             f"Snapshot of Qwen-Plus, Alibaba's balanced mid tier between Max and Turbo at release ({month}). "
             f"Also qwen-plus-{short}. " + SNAPSHOT_RULE,
             date.fromisoformat(iso), ctx, page, _cny(when, inp, out))
        for iso, short, month, ctx, page, when, inp, out in (
            ("2024-02-06", "0206", "February 2024", 32000, MODELS_2024_09, S23, "0.004", "0.012"),
            ("2024-06-24", "0624", "June 2024", 32000, MODELS_2024_09, S23, "0.004", "0.012"),
            ("2024-07-23", "0723", "July 2024", 32000, MODELS_2024_09, S23, "0.004", "0.012"),
            ("2024-08-06", "0806", "August 2024", 131072, MODELS_2024_09, S23, "0.004", "0.012"),
            ("2024-09-19", "0919", "September 2024", 131072, MODELS_2024_09, S23, "0.0008", "0.002"),
            ("2024-11-25", "1125", "November 2024", 131072, MODELS_2024_12, D24, "0.0008", "0.002"),
            ("2024-11-27", "1127", "November 2024", 131072, MODELS_2024_12, D24, "0.0008", "0.002"),
            ("2024-12-20", "1220", "December 2024", 131072, MODELS_2025_01, J25, "0.0008", "0.002"),
        )
    ),
    *(
        _api(f"qwen-turbo-{iso}", f"Qwen-Turbo ({iso})", f"qwen-turbo-{iso}", LITE,
             f"Snapshot of Qwen-Turbo, Alibaba's fastest, lowest-cost API tier at release ({month}). "
             f"Also qwen-turbo-{short}.{extra} " + SNAPSHOT_RULE,
             date.fromisoformat(iso), ctx, page, _cny(when, inp, out))
        for iso, short, month, ctx, page, when, inp, out, extra in (
            ("2024-02-06", "0206", "February 2024", 8000, MODELS_2024_09, S23, "0.002", "0.006", ""),
            ("2024-06-24", "0624", "June 2024", 8000, MODELS_2024_09, S23, "0.002", "0.006", ""),
            ("2024-09-19", "0919", "September 2024", 131072, MODELS_2024_09, S23, "0.0003", "0.0006",
             " The Qwen-Turbo benchmarked in the Qwen2.5 launch post."),
            ("2024-11-01", "1101", "November 2024", 1000000, MODELS_2024_12, D24, "0.0003", "0.0006",
             " The 1M-context Qwen2.5-Turbo announced on 2024-11-15 (post: price remains 0.3 CNY per 1M tokens)."),
        )
    ),
    _api("qwen-coder-turbo-2024-09-19", "Qwen-Coder-Turbo (2024-09-19)", "qwen-coder-turbo-2024-09-19", LITE,
         "Snapshot of the low-cost Qwen coding API model at release (September 2024). Also qwen-coder-turbo-0919. "
         + SNAPSHOT_RULE,
         date(2024, 9, 19), 131072, MODELS_2024_09, _cny(S23, "0.002", "0.006")),
    _api("qwen-coder-plus-2024-11-06", "Qwen-Coder-Plus (2024-11-06)", "qwen-coder-plus-2024-11-06", MID,
         "Snapshot of the Plus-tier Qwen coding API model at release (November 2024). Also qwen-coder-plus-1106. "
         + SNAPSHOT_RULE,
         date(2024, 11, 6), 131072, MODELS_2024_12, _cny(D24, "0.0035", "0.007")),
    *(
        _api(f"qwen-math-{tier_name}-{iso}", f"Qwen-Math-{tier_name.title()} ({iso})",
             f"qwen-math-{tier_name}-{iso}", tier,
             f"Snapshot of the {tier_name.title()}-tier Qwen math API model at release ({month}). "
             f"Also qwen-math-{tier_name}-{short}. " + SNAPSHOT_RULE,
             date.fromisoformat(iso), 4096, MODELS_2024_09, _cny(S23, inp, out))
        for tier_name, tier, iso, short, month, inp, out in (
            ("plus", MID, "2024-08-16", "0816", "August 2024", "0.004", "0.012"),
            ("plus", MID, "2024-09-19", "0919", "September 2024", "0.004", "0.012"),
            ("turbo", LITE, "2024-09-19", "0919", "September 2024", "0.002", "0.006"),
        )
    ),
    _api("qwen-vl-plus-2023-12-01", "Qwen-VL-Plus (2023-12-01)", "qwen-vl-plus-2023-12-01", MID,
         "Snapshot of Qwen-VL-Plus, the enhanced (second) tier of Qwen's API vision models at release "
         "(December 2023; introduced in the January 2024 Qwen-VL post). " + SNAPSHOT_RULE,
         date(2023, 12, 1), 8000, MODELS_2024_12, _cny(D24, "0.008"), TEXT_IMAGE),
    _api("qwen-vl-max-2024-02-01", "Qwen-VL-Max (2024-02-01)", "qwen-vl-max-2024-02-01", FRONTIER,
         "Snapshot of Qwen-VL-Max, which Alibaba called its most capable vision-language model at release "
         "(February 2024). Also qwen-vl-max-0201. " + SNAPSHOT_RULE,
         date(2024, 2, 1), 8000, MODELS_2024_09, _cny(S23, "0.02"), TEXT_IMAGE),
    _api("qwen-vl-plus-2024-08-09", "Qwen-VL-Plus (2024-08-09)", "qwen-vl-plus-2024-08-09", MID,
         "Snapshot of Qwen-VL-Plus, the second tier of Qwen's API vision models at release (August 2024). "
         "Also qwen-vl-plus-0809. " + SNAPSHOT_RULE,
         date(2024, 8, 9), 32000, MODELS_2024_09, _cny(S23, "0.008"), TEXT_IMAGE),
    *(
        _api(f"qwen-vl-max-{iso}", f"Qwen-VL-Max ({iso})", f"qwen-vl-max-{iso}", FRONTIER,
             f"Snapshot of Qwen-VL-Max, Alibaba's most capable API vision model at release ({month}). "
             f"Also qwen-vl-max-{short}. " + SNAPSHOT_RULE,
             date.fromisoformat(iso), 32000, page, _cny(when, "0.02"), TEXT_IMAGE)
        for iso, short, month, page, when in (
            ("2024-08-09", "0809", "August 2024", MODELS_2024_09, S23),
            ("2024-10-30", "1030", "October 2024", MODELS_2024_12, D24),
            ("2024-11-19", "1119", "November 2024", MODELS_2024_12, D24),
        )
    ),
    _api("qwen-vl-ocr-2024-10-28", "Qwen-VL-OCR (2024-10-28)", "qwen-vl-ocr-2024-10-28", LITE,
         "Snapshot of the low-cost text-extraction (OCR) API vision model at release (October 2024). "
         "Also qwen-vl-ocr-1028. " + SNAPSHOT_RULE,
         date(2024, 10, 28), 34096, MODELS_2024_12, _cny(D24, "0.005"), TEXT_IMAGE),
    *(
        _api(f"qwen-audio-turbo-{iso}", f"Qwen-Audio-Turbo ({iso})", f"qwen-audio-turbo-{iso}", LITE,
             f"Snapshot of the Turbo-tier Qwen audio-understanding API model at release ({month}); audio and text "
             f"in, text out. Also qwen-audio-turbo-{short}. " + SNAPSHOT_RULE,
             date.fromisoformat(iso), ctx, page, _free(when, FREE_TRIAL), TEXT_AUDIO)
        for iso, short, month, ctx, page, when in (
            ("2024-08-07", "0807", "August 2024", 8000, MODELS_2024_12, D24),
            ("2024-12-04", "1204", "December 2024", 8192, MODELS_2024_12, D24),
        )
    ),
)


def _setup(*pairs: tuple[str, str]) -> tuple[SetupDetail, ...]:
    return tuple(SetupDetail(label=label, value=value) for label, value in pairs)


def _scores(
    model_id: str, src: SourceReference, rows: tuple[tuple[str, float, tuple[SetupDetail, ...]], ...]
) -> tuple[BenchmarkScore, ...]:
    return tuple(
        BenchmarkScore(model_id=model_id, benchmark_id=bench, value=value, setup=setup, source=src)
        for bench, value, setup in rows
    )


def _shots(n: str, *extra: tuple[str, str]) -> tuple[SetupDetail, ...]:
    return _setup(("Shots", n), *extra)


def _table(name: str, *extra: tuple[str, str]) -> tuple[SetupDetail, ...]:
    return _setup(("Table", name), *extra)


# Qwen GitHub README base-model table (shots from its header row)
QWEN1_SHOTS = {"mmlu": "5-shot", "c-eval": "5-shot", "gsm8k": "8-shot", "math": "4-shot",
               "humaneval": "0-shot", "mbpp": "3-shot", "bbh": "3-shot", "cmmlu": "5-shot"}
QWEN1_BASE = {
    "qwen-1-8b": (45.3, 56.1, 32.3, 2.3, 15.2, 14.2, 22.3, 52.1),
    "qwen-7b": (58.2, 63.5, 51.7, 11.6, 29.9, 31.6, 45.0, 62.2),
    "qwen-14b": (66.3, 72.1, 61.3, 24.8, 32.3, 40.8, 53.4, 71.0),
    "qwen-72b": (77.4, 83.3, 78.9, 35.2, 35.4, 52.2, 67.7, 83.6),
}

# Qwen1.5 post, base-model basic-capabilities tables (MMLU stated as 5-shot; other shots not stated)
QWEN15_COLUMNS = ("mmlu", "c-eval", "gsm8k", "math", "humaneval", "mbpp", "bbh", "cmmlu")
QWEN15_BASE = {
    "qwen1-5-0-5b": (39.2, 50.5, 22.0, 3.1, 12.2, 6.8, 18.3, 46.6),
    "qwen1-5-1-8b": (46.8, 59.7, 38.4, 10.1, 20.1, 18.0, 24.2, 57.8),
    "qwen1-5-4b": (56.1, 67.6, 57.0, 10.0, 25.6, 29.2, 32.5, 66.7),
    "qwen1-5-7b": (61.0, 74.1, 62.5, 20.3, 36.0, 37.4, 40.2, 73.1),
    "qwen1-5-14b": (67.6, 78.7, 70.1, 29.2, 37.8, 44.0, 53.7, 77.6),
    "qwen1-5-72b": (77.5, 84.1, 79.5, 34.1, 41.5, 53.4, 65.5, 83.5),
}


def _qwen15_setup(bench: str) -> tuple[SetupDetail, ...]:
    if bench == "mmlu":
        return _shots("5-shot")
    return _setup(("Setting", "Base model; shot count not stated in the post"))


# Qwen2 Technical Report, Tables 2-5 (base) with the report's stated shots
QWEN2_BASE_SHOTS = {"mmlu": "5-shot", "mmlu-pro": "5-shot", "bbh": "3-shot", "hellaswag": "10-shot",
                    "winogrande": "5-shot", "arc-challenge": "25-shot", "humaneval": "0-shot", "mbpp": "0-shot",
                    "gsm8k": "5-shot", "math": "4-shot", "c-eval": "5-shot", "cmmlu": "5-shot"}
QWEN2_BASE = {
    "qwen2-72b": ("Table 2", (84.2, 55.6, 82.4, 87.6, 85.1, 68.9, 64.6, 76.9, 89.5, 51.1, 91.0, 90.1)),
    "qwen2-57b-a14b": ("Table 3", (76.5, 43.0, 67.0, 85.2, 79.5, 64.1, 53.0, 71.9, 80.7, 43.0, 87.7, 88.5)),
    "qwen2-7b": ("Table 4", (70.3, 40.0, 62.6, 80.7, 77.0, 60.6, 51.2, 65.9, 79.9, 44.2, 83.2, 83.9)),
    "qwen2-1-5b": ("Table 5", (56.5, 21.8, 37.2, 66.6, 66.2, 43.9, 31.1, 37.4, 58.5, 21.7, 70.6, 70.3)),
    "qwen2-0-5b": ("Table 5", (45.4, 14.7, 28.4, 49.3, 56.8, 31.5, 22.0, 22.0, 36.5, 10.7, 58.2, 55.1)),
}

# Qwen2 Technical Report, Tables 6-9 (instruction-tuned); the Qwen2 post says the report takes precedence
QWEN2_INSTRUCT = {
    "qwen2-72b-instruct": ("Table 6", {"mmlu": 82.3, "mmlu-pro": 64.4, "humaneval": 86.0, "mbpp": 80.2,
                                       "livecodebench": 35.7, "gsm8k": 93.2, "math": 69.0, "mt-bench": 9.12,
                                       "arena-hard": 48.1, "ifeval": 77.6}),
    "qwen2-57b-a14b-instruct": ("Table 7", {"mmlu": 75.4, "mmlu-pro": 52.8, "humaneval": 79.9, "mbpp": 70.9,
                                            "livecodebench": 25.5, "gsm8k": 85.3, "math": 49.1, "mt-bench": 8.55,
                                            "ifeval": 59.9}),
    "qwen2-7b-instruct": ("Table 8", {"mmlu": 70.5, "mmlu-pro": 44.1, "humaneval": 79.9, "mbpp": 67.2,
                                      "livecodebench": 26.6, "gsm8k": 85.7, "math": 52.9, "mt-bench": 8.41,
                                      "ifeval": 54.7}),
    "qwen2-1-5b-instruct": ("Table 9", {"mmlu": 52.4, "humaneval": 47.0, "mbpp": 51.9, "gsm8k": 61.6,
                                        "ifeval": 29.0}),
    "qwen2-0-5b-instruct": ("Table 9", {"mmlu": 37.9, "humaneval": 29.9, "mbpp": 37.8, "gsm8k": 40.1,
                                        "ifeval": 20.0}),
}
QWEN2_INSTRUCT_DETAIL = {
    "livecodebench": ("Problem window", "LiveCodeBench v1"),
    "ifeval": ("Metric", "strict-prompt"),
}

# Qwen2.5-LLM post, base-model tables with the post's stated shots
QWEN25_BASE_SHOTS = {"mmlu": "5-shot", "mmlu-pro": "5-shot", "mmlu-redux": "5-shot", "bbh": "3-shot",
                     "arc-challenge": "25-shot", "winogrande": "5-shot", "hellaswag": "10-shot", "math": "4-shot",
                     "gsm8k": "4-shot", "humaneval": "0-shot", "humaneval-plus": "0-shot", "mbpp": "0-shot",
                     "mbpp-plus": "0-shot"}
QWEN25_BASE = {
    "qwen2-5-72b": (86.1, 58.1, 83.9, 86.3, 72.4, 83.9, 87.6, 62.1, 91.5, 59.1, 51.2, 84.7, 69.2),
    "qwen2-5-32b": (83.3, 55.1, 82.0, 84.5, 70.4, 82.0, 85.2, 57.7, 92.9, 58.5, 52.4, 84.5, 67.2),
    "qwen2-5-14b": (79.7, 51.2, 76.6, 78.2, 67.3, None, None, 55.6, 90.2, 56.7, 51.2, 76.7, 63.2),
    "qwen2-5-7b": (74.2, 45.0, 71.1, 70.4, 63.7, 75.9, 80.2, 49.8, 85.4, 57.9, 50.6, 74.9, 62.9),
    "qwen2-5-3b": (65.6, 34.6, 63.7, 56.3, 56.5, 71.1, 74.6, 42.6, 79.1, 42.1, 36.0, 57.1, 49.4),
    "qwen2-5-1-5b": (60.9, 28.5, 58.5, 45.1, 54.7, 65.0, 67.9, 35.0, 68.5, 37.2, 32.9, 60.2, 49.6),
    "qwen2-5-0-5b": (47.5, 15.7, 45.1, 20.3, 35.6, 56.3, 52.1, 19.5, 41.6, 30.5, 26.8, 39.3, 33.8),
}

# Qwen2.5-LLM post, instruction-tuned tables (Qwen-Turbo = the qwen-turbo-2024-09-19 snapshot)
QWEN25_INSTRUCT_COLUMNS = ("mmlu-pro", "mmlu-redux", "math", "gsm8k", "humaneval", "mbpp", "livecodebench",
                           "ifeval", "arena-hard", "mt-bench")
QWEN25_INSTRUCT = {
    "qwen2-5-72b-instruct": (71.1, 86.8, 83.1, 95.8, 86.6, 88.2, 55.5, 84.1, 81.2, 9.35),
    "qwen2-5-32b-instruct": (69.0, 83.9, 83.1, 95.9, 88.4, 84.0, 51.2, 79.5, 74.5, 9.20),
    "qwen2-5-14b-instruct": (63.7, 80.0, 80.0, 94.8, 83.5, 82.0, 42.6, 81.0, 68.3, 8.88),
    "qwen-turbo-2024-09-19": (64.8, 80.4, 81.0, 93.6, 86.6, 80.2, 43.1, 74.9, 68.4, 8.86),
    "qwen2-5-7b-instruct": (56.3, 75.4, 75.5, 91.6, 84.8, 79.2, 28.7, 71.2, 52.0, 8.75),
    "qwen2-5-3b-instruct": (43.7, 64.4, 65.9, 86.7, 74.4, 72.7, 19.9, 58.2, None, None),
    "qwen2-5-1-5b-instruct": (32.4, 50.7, 55.2, 73.2, 61.6, 63.2, 14.8, 42.5, None, None),
    "qwen2-5-0-5b-instruct": (15.0, 24.1, 34.4, 49.6, 35.4, 49.6, 5.1, 27.9, None, None),
}
QWEN25_INSTRUCT_DETAIL = {
    "livecodebench": ("Problem window", "2305-2409"),
    "ifeval": ("Metric", "strict-prompt"),
}

# Qwen2.5-Coder Technical Report: Table 5 (HumanEval/MBPP base), Table 12 (math base, 4-shot), Table 13 (MMLU
# family), Table 14 (general), Table 16 (instruct code) and Table 20 (instruct math and general)
CODER_BASE = {
    # HE, HE+, MBPP, MBPP+, MBPP 3-shot, MATH, GSM8K, MMLU, MMLU-Pro, MMLU-Redux, ARC-C, WinoGrande, HellaSwag
    "qwen2-5-coder-0-5b": (28.0, 23.8, 52.9, 47.1, 40.4, 15.4, 34.5, 42.0, 13.3, 40.6, 34.4, 54.8, 48.4),
    "qwen2-5-coder-1-5b": (43.9, 36.6, 69.2, 58.6, 59.2, 30.9, 65.8, 53.6, 23.1, 50.9, 45.2, 60.7, 61.8),
    "qwen2-5-coder-3b": (52.4, 42.7, 72.2, 61.4, 65.2, 40.0, 75.7, 61.2, 32.0, 59.5, 52.9, 67.4, 70.9),
    "qwen2-5-coder-7b": (61.6, 53.0, 76.9, 62.9, 68.8, 46.6, 83.9, 68.0, 40.1, 66.6, 60.9, 72.9, 76.8),
    "qwen2-5-coder-14b": (64.0, 57.9, 81.0, 66.7, 71.4, 52.8, 88.7, 75.2, 49.3, 72.4, 66.0, 76.8, 80.2),
    "qwen2-5-coder-32b": (65.9, 60.4, 83.0, 68.2, 76.4, 57.2, 91.1, 79.1, 50.4, 77.5, 70.5, 80.8, 83.0),
}
CODER_INSTRUCT = {
    # HE, HE+, MBPP, MBPP+, then (MATH, GSM8K, AIME24, MMLU, MMLU-Pro, IFEval, C-Eval) or None
    "qwen2-5-coder-0-5b-instruct": ((61.6, 57.3, 52.4, 43.7), None),
    "qwen2-5-coder-1-5b-instruct": ((70.7, 66.5, 69.2, 59.4), None),
    "qwen2-5-coder-3b-instruct": ((84.1, 80.5, 73.6, 62.4), (58.1, 80.7, 6.7, 56.5, 35.2, 44.2, 53.9)),
    "qwen2-5-coder-7b-instruct": ((88.4, 84.1, 83.5, 71.7), (66.8, 86.7, 10.0, 68.7, 45.6, 58.6, 61.4)),
    "qwen2-5-coder-14b-instruct": ((89.6, 87.2, 86.2, 72.8), (66.8, 94.2, 10.0, 71.7, 55.6, 66.5, 66.2)),
    "qwen2-5-coder-32b-instruct": ((92.7, 87.2, 90.2, 75.1), (76.4, 93.0, 20.0, 77.6, 62.3, 79.9, 68.9)),
}

# Qwen2.5-Math Technical Report: base table (GSM8K 8-shot, MATH 4-shot) and English instruct table
# (Chain-of-Thought greedy listed first; maj@8, rm@8 and tool-integrated reasoning also reported)
MATH25_BASE = {"qwen2-5-math-1-5b": (76.8, 49.8), "qwen2-5-math-7b": (91.6, 55.4), "qwen2-5-math-72b": (90.8, 66.8)}
MATH25_INSTRUCT = {
    "qwen2-5-math-1-5b-instruct": ((84.8, "maj@8 89.5; rm@8 94.1; TIR 83.7"), (75.8, "maj@8 80.3; rm@8 83.9; TIR 79.9")),
    "qwen2-5-math-7b-instruct": ((95.2, "maj@8 96.7; rm@8 97.9; TIR 94.6"), (83.6, "maj@8 87.1; rm@8 88.5; TIR 85.2")),
    "qwen2-5-math-72b-instruct": ((95.9, "maj@8 96.0; rm@8 96.4; TIR 95.8"), (85.9, "maj@8 88.6; rm@8 89.8; TIR 88.1")),
}

# Qwen2-VL instruct model cards (image and video benchmark tables)
QWEN2_VL = {
    # MMMU val, DocVQA test, ChartQA test, TextVQA val, MMBench-EN test (CN, V1.1), MathVista testmini, Video-MME
    "qwen2-vl-2b-instruct": (41.1, 90.1, 73.5, 79.7, (74.9, "73.5", "72.2"), 43.0, (55.6, "60.4")),
    "qwen2-vl-7b-instruct": (54.1, 94.5, 83.0, 84.3, (83.0, "80.5", "80.7"), 58.2, (63.3, "69.0")),
    "qwen2-vl-72b-instruct": (64.5, 96.5, 88.3, 85.5, (86.5, "86.6", "85.9"), 70.5, (71.2, "77.8")),
}

QWEN_VL_API_TABLE = {
    # DocVQA, ChartQA, AI2D, TextVQA, MMMU, MathVista (Qwen-VL post, 2024-01-25). Its Qwen-VL-Max row predates the
    # earliest recorded Qwen-VL-Max snapshot (2024-02-01), so it is not placed on any record.
    "qwen-vl-plus-2023-12-01": (91.4, 78.1, 75.9, 78.9, 45.2, 43.3),
}

QWEN1_CHAT = {
    # C-Eval val 0-shot (5-shot, test), MMLU 0-shot (5-shot), HumanEval 0-shot pass@1, GSM8K 0-shot (8-shot)
    "qwen-1-8b-chat": (QWEN_1_8B_CHAT_CARD, (55.6, None, "53.8"), (43.3, None), 26.2, (33.7, None)),
    "qwen-7b-chat": (_hf("Qwen-7B-Chat"), (59.7, "59.3", "58.6"), (55.8, "57.0"), 37.2, (50.3, "54.1")),
    "qwen-14b-chat": (_hf("Qwen-14B-Chat"), (69.8, "71.7", "69.1"), (64.6, "66.5"), 43.9, (60.1, "59.3")),
    "qwen-72b-chat": (_hf("Qwen-72B-Chat"), (80.1, "82.9", "79.5"), (74.3, "75.0"), 64.6, (76.4, "75.7")),
}


def _qwen1_chat(model_id: str) -> tuple[BenchmarkScore, ...]:
    src, ceval, mmlu, humaneval, gsm8k = QWEN1_CHAT[model_id]
    ceval_setup = [("Shots", "0-shot"), ("Split", "validation")]
    if ceval[1]:
        ceval_setup.append(("Also reported", f"{ceval[1]} (5-shot, validation)"))
    ceval_setup.append(("Also reported", f"{ceval[2]} (0-shot, test)"))
    mmlu_setup = [("Shots", "0-shot")] + ([("Also reported", f"{mmlu[1]} (5-shot)")] if mmlu[1] else [])
    gsm_setup = [("Shots", "0-shot")] + ([("Also reported", f"{gsm8k[1]} (8-shot)")] if gsm8k[1] else [])
    return _scores(model_id, src, (
        ("c-eval", ceval[0], _setup(*ceval_setup)),
        ("mmlu", mmlu[0], _setup(*mmlu_setup)),
        ("humaneval", humaneval, _shots("0-shot", ("Metric", "pass@1"))),
        ("gsm8k", gsm8k[0], _setup(*gsm_setup)),
    ))


SCORES: tuple[BenchmarkScore, ...] = (
    # Qwen (first generation)
    *(
        score
        for model_id, values in QWEN1_BASE.items()
        for score in _scores(model_id, QWEN_GH, tuple(
            (bench, value, _shots(QWEN1_SHOTS[bench], ("Model", "Base model")))
            for bench, value in zip(QWEN1_SHOTS, values)
        ))
    ),
    *(score for model_id in QWEN1_CHAT for score in _qwen1_chat(model_id)),
    *_scores("qwen-vl", _hf("Qwen-VL"), tuple(
        (bench, value, _table("Text-oriented VQA", ("Model", "Qwen-VL (Qwen-7B), generalist model")))
        for bench, value in (("textvqa", 63.8), ("docvqa", 65.1), ("chartqa", 65.7), ("ai2d", 62.3))
    )),
    # Qwen-VL-Plus / Qwen-VL-Max API models
    *(
        score
        for model_id, values in QWEN_VL_API_TABLE.items()
        for score in _scores(model_id, QWEN_VL_BLOG, tuple(
            (bench, value, _table("Qwen-VL post comparison table (January 2024)"))
            for bench, value in zip(("docvqa", "chartqa", "ai2d", "textvqa", "mmmu", "mathvista"), values)
        ))
    ),
    # Qwen1.5
    *(
        score
        for model_id, values in QWEN15_BASE.items()
        for score in _scores(model_id, QWEN15_BLOG, tuple(
            (bench, value, _qwen15_setup(bench)) for bench, value in zip(QWEN15_COLUMNS, values)
        ))
    ),
    *(
        score
        for model_id, value, spread in (
            ("qwen1-5-7b-chat", 7.60, "7.60 ± 0.05 (7.58/7.55/7.66)"),
            ("qwen1-5-14b-chat", 7.91, "7.91 ± 0.11 (7.99/7.99/7.77)"),
            ("qwen1-5-72b-chat", 8.61, "8.61 ± 0.04 (8.67/8.61/8.56)"),
        )
        for score in _scores(model_id, QWEN15_BLOG, (
            ("mt-bench", value, _setup(("Runs", "Average of three seeds"), ("Also reported", spread))),
        ))
    ),
    *_scores("qwen1-5-32b", QWEN15_32B_BLOG, tuple(
        (bench, value, _qwen15_setup(bench))
        for bench, value in zip(QWEN15_COLUMNS, (73.4, 83.5, 77.4, 36.1, 37.2, 49.4, 66.8, 82.3))
    )),
    *_scores("qwen1-5-32b-chat", QWEN15_32B_BLOG, (
        ("mt-bench", 8.30, _table("Chat evaluation", ("Metric", "Average score"))),
        ("alpacaeval-2", 27.49, _table("Chat evaluation", ("Metric", "LC win rate"))),
    )),
    *_scores("qwen1-5-110b", QWEN15_110B_BLOG, tuple(
        (bench, value, _setup(("Setting", "Base model; shot count not stated in the post")))
        for bench, value in (("mmlu", 80.4), ("hellaswag", 87.5), ("bbh", 74.8), ("arc-challenge", 69.6),
                             ("gsm8k", 85.4), ("math", 49.6), ("humaneval", 52.4), ("mbpp", 58.1))
    )),
    *_scores("qwen1-5-110b-chat", QWEN15_110B_BLOG, (
        ("mt-bench", 8.88, _table("Chat evaluation", ("Metric", "Average score"))),
        ("alpacaeval-2", 43.90, _table("Chat evaluation", ("Metric", "LC win rate"))),
    )),
    *_scores("qwen1-5-moe-a2-7b", QWEN15_MOE_BLOG, tuple(
        (bench, value, _setup(("Setting", "Base model; shot count not stated in the post")))
        for bench, value in (("mmlu", 62.5), ("gsm8k", 61.5), ("humaneval", 34.2))
    )),
    *_scores("qwen1-5-moe-a2-7b-chat", QWEN15_MOE_BLOG, (
        ("mt-bench", 7.17, _setup(("Setting", "Chat model, MT-Bench column of the post's comparison table"))),
    )),
    *_scores("codeqwen1-5-7b", CODEQWEN_BLOG, (
        ("humaneval", 51.8, _shots("0-shot")),
        ("humaneval-plus", 45.7, _shots("0-shot")),
        ("mbpp", 72.2, _shots("0-shot", ("Also reported", "61.8 (3-shot)"))),
        ("mbpp-plus", 60.2, _shots("0-shot")),
    )),
    *_scores("codeqwen1-5-7b-chat", CODEQWEN_BLOG, (
        ("humaneval", 83.5, _shots("0-shot")),
        ("humaneval-plus", 78.7, _shots("0-shot")),
        ("mbpp", 77.7, _shots("0-shot", ("Also reported", "70.6 (3-shot)"))),
        ("mbpp-plus", 67.2, _shots("0-shot")),
    )),
    *_scores("qwen-max-2024-04-28", QWEN_MAX_0428_BLOG, (
        ("mt-bench", 8.96, _setup(("Setting", "Qwen-Max-0428 row of the post's MT-Bench table"))),
    )),
    # Qwen2
    *(
        score
        for model_id, (table, values) in QWEN2_BASE.items()
        for score in _scores(model_id, QWEN2_REPORT, tuple(
            (bench, value, _shots(shots, ("Table", table)))
            for (bench, shots), value in zip(QWEN2_BASE_SHOTS.items(), values)
        ))
    ),
    *(
        score
        for model_id, (table, values) in QWEN2_INSTRUCT.items()
        for score in _scores(model_id, QWEN2_REPORT, tuple(
            (bench, value, _table(table, *((QWEN2_INSTRUCT_DETAIL[bench],) if bench in QWEN2_INSTRUCT_DETAIL else ())))
            for bench, value in values.items()
        ))
    ),
    # Qwen2-VL
    *(
        score
        for model_id, (mmmu, docvqa, chartqa, textvqa, mmbench, mathvista, video) in QWEN2_VL.items()
        for score in _scores(model_id, _hf(model_id.replace("qwen2-vl-", "Qwen2-VL-").replace("b-instruct", "B-Instruct")), (
            ("mmmu", mmmu, _setup(("Split", "val"))),
            ("docvqa", docvqa, _setup(("Split", "test"))),
            ("chartqa", chartqa, _setup(("Split", "test"))),
            ("textvqa", textvqa, _setup(("Split", "val"))),
            ("mmbench", mmbench[0], _setup(("Split", "MMBench-EN test"),
                                           ("Also reported", f"MMBench-CN test {mmbench[1]}; MMBench-V1.1 test {mmbench[2]}"))),
            ("mathvista", mathvista, _setup(("Split", "testmini"))),
            ("video-mme", video[0], _setup(("Subtitles", "without subtitles"),
                                           ("Also reported", f"{video[1]} (with subtitles)"))),
        ))
    ),
    # Qwen2.5
    *(
        score
        for model_id, values in QWEN25_BASE.items()
        for score in _scores(model_id, QWEN25_LLM_BLOG, tuple(
            (bench, value, _shots(shots, ("Model", "Base model")))
            for (bench, shots), value in zip(QWEN25_BASE_SHOTS.items(), values)
            if value is not None
        ))
    ),
    *(
        score
        for model_id, values in QWEN25_INSTRUCT.items()
        for score in _scores(model_id, QWEN25_LLM_BLOG, tuple(
            (bench, value, _table("Instruction-tuned model evaluation",
                                  *((QWEN25_INSTRUCT_DETAIL[bench],) if bench in QWEN25_INSTRUCT_DETAIL else ())))
            for bench, value in zip(QWEN25_INSTRUCT_COLUMNS, values)
            if value is not None
        ))
    ),
    *_scores("qwen-turbo-2024-11-01", QWEN25_TURBO_BLOG, (
        ("ruler", 93.1, _setup(("Setting", "Overall RULER score stated in the post's introduction"),
                               ("Context", "Model supports 1M tokens; per-length scores not stated in text"))),
    )),
    # Qwen2.5-Coder
    *(
        score
        for model_id, v in CODER_BASE.items()
        for score in _scores(model_id, QWEN25_CODER_REPORT, (
            ("humaneval", v[0], _table("Table 5 (base models)")),
            ("humaneval-plus", v[1], _table("Table 5 (base models)")),
            ("mbpp", v[2], _table("Table 5 (base models)", ("Also reported", f"{v[4]} (3-shot)"))),
            ("mbpp-plus", v[3], _table("Table 5 (base models)")),
            ("math", v[5], _shots("4-shot", ("Table", "Table 12"))),
            ("gsm8k", v[6], _shots("4-shot", ("Table", "Table 12"))),
            ("mmlu", v[7], _table("Table 13")),
            ("mmlu-pro", v[8], _table("Table 13")),
            ("mmlu-redux", v[9], _table("Table 13")),
            ("arc-challenge", v[10], _table("Table 14")),
            ("winogrande", v[11], _table("Table 14")),
            ("hellaswag", v[12], _table("Table 14")),
        ))
    ),
    *(
        score
        for model_id, (code, general) in CODER_INSTRUCT.items()
        for score in _scores(model_id, QWEN25_CODER_REPORT, (
            *(
                (bench, value, _table("Table 16 (instruct models)"))
                for bench, value in zip(("humaneval", "humaneval-plus", "mbpp", "mbpp-plus"), code)
            ),
            *(
                (bench, value, _table("Table 20 (math and general, instruct models)"))
                for bench, value in zip(("math", "gsm8k", "aime-2024", "mmlu", "mmlu-pro", "ifeval", "c-eval"),
                                        general or ())
            ),
        ))
    ),
    # Qwen2.5-Math
    *(
        score
        for model_id, (gsm8k, math_score) in MATH25_BASE.items()
        for score in _scores(model_id, QWEN25_MATH_REPORT, (
            ("gsm8k", gsm8k, _shots("8-shot", ("Prompting", "Chain-of-thought")))
            , ("math", math_score, _shots("4-shot", ("Prompting", "Chain-of-thought"))),
        ))
    ),
    *(
        score
        for model_id, ((gsm8k, gsm_also), (math_score, math_also)) in MATH25_INSTRUCT.items()
        for score in _scores(model_id, QWEN25_MATH_REPORT, (
            ("gsm8k", gsm8k, _setup(("Prompting", "Chain-of-Thought, greedy"), ("Also reported", gsm_also))),
            ("math", math_score, _setup(("Prompting", "Chain-of-Thought, greedy"), ("Also reported", math_also))),
        ))
    ),
    # Reasoning previews
    *_scores("qwq-32b-preview", QWQ_BLOG, (
        ("math-500", 90.6, _setup(("Setting", "Score stated in the release post"))),
        ("livecodebench", 50.0, _setup(("Setting", "Score stated in the release post"),
                                       ("Problem window", "Not stated in the post text"))),
    )),
    *_scores("qvq-72b-preview", _hf("QVQ-72B-Preview"), (
        ("mmmu", 70.3, _setup(("Split", "val"))),
        ("mathvista", 71.4, _setup(("Split", "mini"))),
    )),
)

BENCHMARKS = ()
