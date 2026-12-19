"""Z.AI (Zhipu AI, including THUDM releases) model history since 2022-11-30 (stage module; see history/__init__.py)."""

from datetime import date

from app.model_benchmarks.builders import (
    not_applicable_pricing,
    not_reported_pricing,
    reported_pricing,
    source,
)
from app.model_benchmarks.history.benchmarks import PROVIDER_SETUP, REASONING, _benchmark, _info, _paper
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


def _z(title: str, url: str, published_at: date | None = None) -> SourceReference:
    return source(title, "Z.AI", "zai", url, published_at, verified_at=STAGE_DATE)


def _hf(repo: str, thudm: bool = False) -> SourceReference:
    org = "THUDM (now zai-org)" if thudm else "zai-org"
    return _z(f"{repo} model card, Hugging Face {org}", f"https://huggingface.co/zai-org/{repo}")


def _gh(repo: str) -> SourceReference:
    return _z(f"{repo} GitHub README, THUDM (now zai-org)", f"https://github.com/zai-org/{repo}")


def _price_page(stamp: str, day: date) -> SourceReference:
    return _z(
        f"Z.AI API pricing (web.archive.org snapshot {day.isoformat()})",
        f"https://web.archive.org/web/{stamp}/https://docs.z.ai/guides/overview/pricing",
        None,
    )


# Papers and first-party pages.
CHATGLM_PAPER = _z(
    "ChatGLM: A Family of Large Language Models from GLM-130B to GLM-4 All Tools (THUDM and Zhipu AI)",
    "https://arxiv.org/html/2406.12793",
)
GLM45_PAPER = _z("GLM-4.5: Agentic, Reasoning, and Coding (ARC) Foundation Models", "https://arxiv.org/html/2508.06471")
GLMV_PAPER = _z(
    "GLM-4.5V and GLM-4.1V-Thinking: Towards Versatile Multimodal Reasoning with Scalable Reinforcement Learning",
    "https://arxiv.org/html/2507.01006",
)
BM_RELEASES = _z("BigModel (bigmodel.cn) model and product release log", "https://docs.bigmodel.cn/cn/update/new-releases")
BM_GLM4 = _z("BigModel GLM-4 series model page", "https://docs.bigmodel.cn/cn/guide/models/text/glm-4")
BM_Z1 = _z("BigModel GLM-Z1 series model page", "https://docs.bigmodel.cn/cn/guide/models/text/glm-z1")
BM_GLM41V = _z(
    "BigModel GLM-4.1V-Thinking series model page", "https://docs.bigmodel.cn/cn/guide/models/vlm/glm-4.1v-thinking"
)
BM_GLM45 = _z("BigModel GLM-4.5 series model page", "https://docs.bigmodel.cn/cn/guide/models/text/glm-4.5")
BM_GLM45V = _z("BigModel GLM-4.5V model page", "https://docs.bigmodel.cn/cn/guide/models/vlm/glm-4.5v")
BM_GLM46 = _z("BigModel GLM-4.6 model page", "https://docs.bigmodel.cn/cn/guide/models/text/glm-4.6")
BM_GLM47 = _z("BigModel GLM-4.7 series model page", "https://docs.bigmodel.cn/cn/guide/models/text/glm-4.7")
BM_GLM5 = _z("BigModel GLM-5 model page", "https://docs.bigmodel.cn/cn/guide/models/text/glm-5")
BM_OVERVIEW = _z("BigModel model overview", "https://docs.bigmodel.cn/cn/guide/start/model-overview")
BM_GLM5_TURBO = _z("BigModel GLM-5-Turbo model page", "https://docs.bigmodel.cn/cn/guide/models/text/glm-5-turbo")
BM_GLM5V_TURBO = _z("BigModel GLM-5V-Turbo model page", "https://docs.bigmodel.cn/cn/guide/models/vlm/glm-5v-turbo")
ZD_GLM46V = _z("Z.AI GLM-4.6V series guide", "https://docs.z.ai/guides/vlm/glm-4.6v")
ZD_GLM_OCR = _z("Z.AI GLM-OCR guide", "https://docs.z.ai/guides/vlm/glm-ocr")
ZP_DEVDAY_2024 = _z(
    "First Zhipu AI technology open day (GLM-4 launch, 16 January 2024)", "https://www.zhipuai.cn/zh/research/8"
)
ZP_OPEN_DAY_2024 = _z("Zhipu AI Open Day, 5 June 2024 (GLM-4-Air, GLM-4-9B)", "https://www.zhipuai.cn/zh/research/86")
GLM46_BLOG = _z("GLM-4.6: Advanced Agentic, Reasoning and Coding Capabilities", "https://z.ai/blog/glm-4.6", date(2025, 9, 30))

# GitHub READMEs.
CHATGLM2_GH = _gh("ChatGLM2-6B")
CHATGLM3_GH = _gh("ChatGLM3")

# Hugging Face model cards.
CHATGLM6B_CARD = _hf("chatglm-6b", True)
VISUALGLM_CARD = _hf("visualglm-6b", True)
CHATGLM2_CARD = _hf("chatglm2-6b", True)
CHATGLM2_32K_CARD = _hf("chatglm2-6b-32k", True)
CODEGEEX2_CARD = _hf("codegeex2-6b", True)
CHATGLM3_CARD = _hf("chatglm3-6b", True)
CHATGLM3_BASE_CARD = _hf("chatglm3-6b-base", True)
COGVLM_CHAT_CARD = _hf("cogvlm-chat-hf", True)
COGVLM_B224_CARD = _hf("cogvlm-base-224-hf", True)
COGVLM_B490_CARD = _hf("cogvlm-base-490-hf", True)
COGVLM_GG_CARD = _hf("cogvlm-grounding-generalist-hf", True)
COGVLM_GB_CARD = _hf("cogvlm-grounding-base-hf", True)
COGAGENT_CHAT_CARD = _hf("cogagent-chat-hf", True)
COGAGENT_VQA_CARD = _hf("cogagent-vqa-hf", True)
COGVLM2_CARD = _hf("cogvlm2-llama3-chat-19B", True)
COGVLM2_ZH_CARD = _hf("cogvlm2-llama3-chinese-chat-19B", True)
COGVLM2_VIDEO_CARD = _hf("cogvlm2-video-llama3-chat", True)
COGVLM2_VIDEO_BASE_CARD = _hf("cogvlm2-video-llama3-base", True)
GLM4_9B_CARD = _hf("glm-4-9b", True)
GLM4_9B_CHAT_CARD = _hf("glm-4-9b-chat", True)
GLM4_9B_1M_CARD = _hf("glm-4-9b-chat-1m", True)
GLM4V_9B_CARD = _hf("glm-4v-9b", True)
GLM4_9B_0414_CARD = _hf("GLM-4-9B-0414", True)
GLM4_32B_0414_CARD = _hf("GLM-4-32B-0414", True)
GLM4_32B_BASE_0414_CARD = _hf("GLM-4-32B-Base-0414", True)
Z1_9B_CARD = _hf("GLM-Z1-9B-0414", True)
Z1_32B_CARD = _hf("GLM-Z1-32B-0414", True)
Z1_RUM_CARD = _hf("GLM-Z1-Rumination-32B-0414", True)
GLM41V_BASE_CARD = _hf("GLM-4.1V-9B-Base")
GLM41V_THINK_CARD = _hf("GLM-4.1V-9B-Thinking")
GLM45_BASE_CARD = _hf("GLM-4.5-Base")
GLM45_AIR_BASE_CARD = _hf("GLM-4.5-Air-Base")
GLM47_CARD = _hf("GLM-4.7")
GLM47_FLASH_CARD = _hf("GLM-4.7-Flash")
GLM5_CARD = _hf("GLM-5")

# Z.AI USD pricing page snapshots (closest after each release).
PRICE_2025_07_30 = _price_page("20250730192638", date(2025, 7, 30))
PRICE_2025_08_13 = _price_page("20250813063236", date(2025, 8, 13))
PRICE_2025_10_02 = _price_page("20251002233644", date(2025, 10, 2))
PRICE_2025_12_14 = _price_page("20251214171349", date(2025, 12, 14))
PRICE_2025_12_23 = _price_page("20251223000946", date(2025, 12, 23))
PRICE_2026_01_21 = _price_page("20260121112646", date(2026, 1, 21))
PRICE_2026_02_11 = _price_page("20260211182605", date(2026, 2, 11))
PRICE_2026_03_28 = _price_page("20260328152923", date(2026, 3, 28))
PRICE_2026_04_04 = _price_page("20260404003417", date(2026, 4, 4))

TEXT = (Modality.TEXT,)
TEXT_IMAGE = (Modality.TEXT, Modality.IMAGE)
TEXT_VIDEO = (Modality.TEXT, Modality.VIDEO)
TEXT_IMAGE_VIDEO = (Modality.TEXT, Modality.IMAGE, Modality.VIDEO)
CLOSED, OPEN = WeightsStatus.CLOSED, WeightsStatus.OPEN_WEIGHT
API, WEIGHTS, BOTH = Availability.OFFICIAL_API, Availability.OFFICIAL_WEIGHTS, Availability.OFFICIAL_API_AND_WEIGHTS
FRONTIER, MID, LITE = ModelTier.FRONTIER, ModelTier.MID_RANGE, ModelTier.LITE

CNY_RULE = "No first-party CNY/USD exchange rate is available, so no USD price is recorded."
CACHE_NOTE = "Cached-input storage was listed as limited-time free."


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
        provider_id="zai",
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


def _weights(
    model_id: str,
    display_name: str,
    tier: ModelTier,
    tier_reason: str,
    release_date: date,
    context_window_tokens: int,
    input_modalities: tuple[Modality, ...],
    card: SourceReference,
) -> ModelRecord:
    """Open-weights checkpoint with no API model id of its own; context window from the repo's config.json."""
    note = (
        "Open weights on Hugging Face; Z.AI sells no API access under this checkpoint's name. "
        "Context window taken from the repository's config.json."
    )
    return _model(
        model_id, display_name, None, tier, tier_reason, release_date, context_window_tokens, input_modalities,
        OPEN, WEIGHTS, not_applicable_pricing(card, note), card,
    )


def _usd(src: SourceReference, inp: float, cached: float | None, out: float, note: str | None = None) -> ModelPricing:
    pricing = reported_pricing(src, inp, cached, out)
    return pricing.model_copy(update={"note": note}) if note else pricing


def _score(model_id: str, benchmark_id: str, value: float, src: SourceReference, *setup: tuple[str, str]) -> BenchmarkScore:
    return BenchmarkScore(
        model_id=model_id,
        benchmark_id=benchmark_id,
        value=value,
        setup=tuple(SetupDetail(label=label, value=text) for label, text in setup),
        source=src,
    )


MODELS: tuple[ModelRecord, ...] = (
    # 2023: ChatGLM generations and THUDM vision models (open weights).
    _weights(
        "chatglm-6b", "ChatGLM-6B", LITE,
        "Small open model at release (14 March 2023): open-sourced the day the hosted ChatGLM-130B flagship went "
        "live (ChatGLM paper); 2K context.",
        date(2023, 3, 14), 2048, TEXT, CHATGLM6B_CARD,
    ),
    _weights(
        "visualglm-6b", "VisualGLM-6B", LITE,
        "Small open vision-language chat model at release (17 May 2023), built on ChatGLM-6B.",
        date(2023, 5, 17), 2048, TEXT_IMAGE, VISUALGLM_CARD,
    ),
    _weights(
        "chatglm2-6b", "ChatGLM2-6B", LITE,
        "Small open chat model at release (25 June 2023): second-generation ChatGLM-6B with 32K base context.",
        date(2023, 6, 25), 32768, TEXT, CHATGLM2_CARD,
    ),
    _weights(
        "codegeex2-6b", "CodeGeeX2-6B", LITE,
        "Small open coding model at release (25 July 2023): ChatGLM2-6B with further code pre-training.",
        date(2023, 7, 25), 8192, TEXT, CODEGEEX2_CARD,
    ),
    _weights(
        "chatglm2-6b-32k", "ChatGLM2-6B-32K", LITE,
        "Small open long-context variant at release (31 July 2023) of ChatGLM2-6B, aimed at long-text understanding.",
        date(2023, 7, 31), 32768, TEXT, CHATGLM2_32K_CARD,
    ),
    _weights(
        "cogvlm-chat", "CogVLM-Chat", MID,
        "Open vision-language flagship at release (5 October 2023, CogVLM-17B); the Hugging Face checkpoint is "
        "cogvlm-chat-v1.1, updated 20 November 2023.",
        date(2023, 10, 5), 2048, TEXT_IMAGE, COGVLM_CHAT_CARD,
    ),
    _weights(
        "chatglm3-6b", "ChatGLM3-6B", LITE,
        "Small open chat model at release (27 October 2023): third-generation ChatGLM-6B, adds function calling; "
        "8K context in the README model list.",
        date(2023, 10, 27), 8192, TEXT, CHATGLM3_CARD,
    ),
    _weights(
        "chatglm3-6b-base", "ChatGLM3-6B-Base", LITE,
        "Small open base model at release (27 October 2023) underlying ChatGLM3-6B.",
        date(2023, 10, 27), 32768, TEXT, CHATGLM3_BASE_CARD,
    ),
    _weights(
        "cogvlm-base-224", "CogVLM-Base-224", MID,
        "Open CogVLM pre-training checkpoint at release (20 November 2023), 224-pixel input.",
        date(2023, 11, 20), 2048, TEXT_IMAGE, COGVLM_B224_CARD,
    ),
    _weights(
        "cogvlm-base-490", "CogVLM-Base-490", MID,
        "Open CogVLM pre-training checkpoint at release (20 November 2023), 490-pixel input.",
        date(2023, 11, 20), 2048, TEXT_IMAGE, COGVLM_B490_CARD,
    ),
    _weights(
        "cogvlm-grounding-generalist", "CogVLM-Grounding-Generalist", MID,
        "Open CogVLM visual-grounding checkpoint at release (20 November 2023); updated to v1.1 on 8 December 2023.",
        date(2023, 11, 20), 2048, TEXT_IMAGE, COGVLM_GG_CARD,
    ),
    _weights(
        "cogvlm-grounding-base", "CogVLM-Grounding-Base", MID,
        "Open CogVLM grounding base checkpoint at release (20 November 2023).",
        date(2023, 11, 20), 2048, TEXT_IMAGE, COGVLM_GB_CARD,
    ),
    _weights(
        "cogagent-chat", "CogAgent-Chat", MID,
        "Open GUI-agent vision model at release (15 December 2023): CogVLM-based, 1120-pixel input; chat version.",
        date(2023, 12, 15), 2048, TEXT_IMAGE, COGAGENT_CHAT_CARD,
    ),
    _weights(
        "cogagent-vqa", "CogAgent-VQA", MID,
        "Open GUI-agent vision model at release (15 December 2023): VQA version of CogAgent for single-turn questions.",
        date(2023, 12, 15), 2048, TEXT_IMAGE, COGAGENT_VQA_CARD,
    ),
    # 2024: GLM-4.
    _model(
        "glm-4-0116", "GLM-4 (0116)", "glm-4", FRONTIER,
        "Flagship at release (16 January 2024): new-generation base model launched at Zhipu's DevDay; 128K "
        "context (ChatGLM paper).",
        date(2024, 1, 16), 128_000, TEXT, CLOSED, API,
        not_reported_pricing(
            ZP_DEVDAY_2024,
            f"No launch price on a fetched first-party page; GLM-4 was billed in CNY on bigmodel.cn. {CNY_RULE}",
        ),
        CHATGLM_PAPER,
    ),
    _weights(
        "cogvlm2-llama3-chat-19b", "CogVLM2-Llama3-Chat-19B", MID,
        "Open vision-language flagship at release (20 May 2024): next-generation CogVLM built on Meta-Llama-3-8B-Instruct, "
        "8K text, 1344x1344 images.",
        date(2024, 5, 20), 8192, TEXT_IMAGE, COGVLM2_CARD,
    ),
    _weights(
        "cogvlm2-llama3-chinese-chat-19b", "CogVLM2-Llama3-Chinese-Chat-19B", MID,
        "Open bilingual vision-language model at release (20 May 2024): Chinese-English CogVLM2 variant.",
        date(2024, 5, 20), 8192, TEXT_IMAGE, COGVLM2_ZH_CARD,
    ),
    _weights(
        "glm-4-9b", "GLM-4-9B", LITE,
        "Small open base model at release (5 June 2024), below the API-only GLM-4 flagship; 8K context.",
        date(2024, 6, 5), 8192, TEXT, GLM4_9B_CARD,
    ),
    _weights(
        "glm-4-9b-chat", "GLM-4-9B-Chat", LITE,
        "Small open chat model at release (5 June 2024), below the API-only GLM-4 flagship; 128K context.",
        date(2024, 6, 5), 131072, TEXT, GLM4_9B_CHAT_CARD,
    ),
    _weights(
        "glm-4-9b-chat-1m", "GLM-4-9B-Chat-1M", LITE,
        "Small open long-context chat model at release (5 June 2024): GLM-4-9B-Chat with 1M context.",
        date(2024, 6, 5), 1048576, TEXT, GLM4_9B_1M_CARD,
    ),
    _weights(
        "glm-4v-9b", "GLM-4V-9B", LITE,
        "Small open vision model at release (5 June 2024): first open GLM-based vision model.",
        date(2024, 6, 5), 8192, TEXT_IMAGE, GLM4V_9B_CARD,
    ),
    _model(
        "glm-4-air", "GLM-4-Air (0605)", "glm-4-air", MID,
        "Cost-efficient tier at release (5 June 2024): matches GLM-4-0116 at a lower price, 3x faster, 128K context.",
        date(2024, 6, 5), 128_000, TEXT, CLOSED, API,
        not_reported_pricing(
            ZP_OPEN_DAY_2024,
            f"Open Day post gives speed but no price; GLM-4-Air was billed in CNY on bigmodel.cn. {CNY_RULE}",
        ),
        ZP_OPEN_DAY_2024,
    ),
    _weights(
        "cogvlm2-video-llama3-chat", "CogVLM2-Video-Llama3-Chat", MID,
        "Open video-understanding model at release (8 July 2024) in the CogVLM2 family.",
        date(2024, 7, 8), 2048, TEXT_VIDEO, COGVLM2_VIDEO_CARD,
    ),
    _weights(
        "cogvlm2-video-llama3-base", "CogVLM2-Video-Llama3-Base", MID,
        "Open video-understanding base checkpoint at release (8 July 2024) in the CogVLM2 family.",
        date(2024, 7, 8), 2048, TEXT_VIDEO, COGVLM2_VIDEO_BASE_CARD,
    ),
    # April 2025: GLM-4-0414 / GLM-Z1 open weights and API models.
    _weights(
        "glm-4-9b-0414", "GLM-4-9B-0414", LITE,
        "Small open model at release (14 April 2025) in the GLM-4-0414 series.",
        date(2025, 4, 14), 32768, TEXT, GLM4_9B_0414_CARD,
    ),
    _weights(
        "glm-4-32b-0414", "GLM-4-32B-0414", MID,
        "Largest open model at release (14 April 2025) in the GLM-4-0414 series, below API flagships such as GLM-4-Plus.",
        date(2025, 4, 14), 32768, TEXT, GLM4_32B_0414_CARD,
    ),
    _weights(
        "glm-4-32b-base-0414", "GLM-4-32B-Base-0414", MID,
        "Open base model at release (14 April 2025) underlying GLM-4-32B-0414.",
        date(2025, 4, 14), 32768, TEXT, GLM4_32B_BASE_0414_CARD,
    ),
    _weights(
        "glm-z1-9b-0414", "GLM-Z1-9B-0414", LITE,
        "Small open reasoning model at release (14 April 2025) in the GLM-Z1 series.",
        date(2025, 4, 14), 32768, TEXT, Z1_9B_CARD,
    ),
    _weights(
        "glm-z1-32b-0414", "GLM-Z1-32B-0414", MID,
        "Open reasoning model at release (14 April 2025): GLM-Z1 deep-thinking model on GLM-4-32B-0414.",
        date(2025, 4, 14), 32768, TEXT, Z1_32B_CARD,
    ),
    _weights(
        "glm-z1-rumination-32b-0414", "GLM-Z1-Rumination-32B-0414", MID,
        "Open deep-research reasoning model at release (14 April 2025) in the GLM-Z1 series.",
        date(2025, 4, 14), 131072, TEXT, Z1_RUM_CARD,
    ),
    _model(
        "glm-4-air-250414", "GLM-4-Air-250414", "glm-4-air-250414", MID,
        "Cost-efficient tier at release (14 April 2025) in the GLM-4 API series; 128K context.",
        date(2025, 4, 14), 128_000, TEXT, CLOSED, API,
        not_reported_pricing(
            BM_GLM4,
            "The current BigModel GLM-4 page lists GLM-4-Air-250414 at 0.5 CNY per million tokens but does not say "
            f"this was the launch price. {CNY_RULE}",
        ),
        BM_GLM4,
    ),
    _model(
        "glm-4-flash-250414", "GLM-4-Flash-250414", "glm-4-flash-250414", LITE,
        "Free tier at release (14 April 2025) in the GLM-4 API series; 128K context.",
        date(2025, 4, 14), 128_000, TEXT, CLOSED, API,
        not_reported_pricing(
            BM_RELEASES, "The 14 April 2025 BigModel release log lists GLM-4-Flash-250414 as the free version (免费版)."
        ),
        BM_GLM4,
    ),
    _model(
        "glm-z1-air", "GLM-Z1-Air", "glm-z1-air", MID,
        "Cost-efficient reasoning API at release (14 April 2025); the GLM-Z1 API series is now offline.",
        date(2025, 4, 14), 128_000, TEXT, CLOSED, API,
        not_reported_pricing(
            BM_Z1,
            "The BigModel GLM-Z1 page (series now offline) lists GLM-Z1-Air at 0.5 CNY per million tokens without "
            f"saying it was the launch price; the release log calls it 1/30 of DeepSeek-R1's price. {CNY_RULE}",
        ),
        BM_Z1,
    ),
    _model(
        "glm-z1-airx", "GLM-Z1-AirX", "glm-z1-airx", MID,
        "High-speed reasoning API at release (14 April 2025): up to 200 tokens/s; 32K context.",
        date(2025, 4, 14), 32_000, TEXT, CLOSED, API,
        not_reported_pricing(
            BM_Z1,
            "The BigModel GLM-Z1 page (series now offline) lists GLM-Z1-AirX at 5 CNY per million tokens without "
            f"saying it was the launch price. {CNY_RULE}",
        ),
        BM_Z1,
    ),
    _model(
        "glm-z1-flash", "GLM-Z1-Flash", "glm-z1-flash", LITE,
        "Free reasoning API at release (14 April 2025) in the GLM-Z1 series; 128K context.",
        date(2025, 4, 14), 128_000, TEXT, CLOSED, API,
        not_reported_pricing(
            BM_RELEASES, "The 14 April 2025 BigModel release log lists GLM-Z1-Flash as the free version (免费版)."
        ),
        BM_Z1,
    ),
    # July 2025: GLM-4.1V-Thinking.
    _weights(
        "glm-4-1v-9b-base", "GLM-4.1V-9B-Base", LITE,
        "Small open vision base model at release (1 July 2025) underlying GLM-4.1V-9B-Thinking.",
        date(2025, 7, 1), 65536, TEXT_IMAGE_VIDEO, GLM41V_BASE_CARD,
    ),
    _weights(
        "glm-4-1v-9b-thinking", "GLM-4.1V-9B-Thinking", LITE,
        "Small open vision reasoning model at release (1 July 2025); the API serves it as GLM-4.1V-Thinking-Flash/FlashX.",
        date(2025, 7, 1), 65536, TEXT_IMAGE_VIDEO, GLM41V_THINK_CARD,
    ),
    _model(
        "glm-4-1v-thinking-flash", "GLM-4.1V-Thinking-Flash", "glm-4.1v-thinking-flash", LITE,
        "Free vision reasoning API at release (2 July 2025); 64K context.",
        date(2025, 7, 2), 64_000, TEXT_IMAGE_VIDEO, CLOSED, API,
        not_reported_pricing(
            BM_GLM41V, "The current BigModel page lists GLM-4.1V-Thinking-Flash as free (免费版); no launch-dated price."
        ),
        BM_GLM41V,
    ),
    _model(
        "glm-4-1v-thinking-flashx", "GLM-4.1V-Thinking-FlashX", "glm-4.1v-thinking-flashx", LITE,
        "High-concurrency vision reasoning API at release (2 July 2025); 64K context.",
        date(2025, 7, 2), 64_000, TEXT_IMAGE_VIDEO, CLOSED, API,
        not_reported_pricing(
            BM_GLM41V,
            "The current BigModel page lists GLM-4.1V-Thinking-FlashX at 2 CNY per million tokens without saying it "
            f"was the launch price. {CNY_RULE}",
        ),
        BM_GLM41V,
    ),
    # July-August 2025: GLM-4.5 family.
    _model(
        "glm-4-5", "GLM-4.5", "glm-4.5", FRONTIER,
        "Flagship at release (28 July 2025): 355B-total / 32B-active MoE agentic model; 128K context.",
        date(2025, 7, 28), 128_000, TEXT, OPEN, BOTH,
        _usd(PRICE_2025_07_30, 0.6, 0.11, 2.2, CACHE_NOTE),
        BM_GLM45,
    ),
    _weights(
        "glm-4-5-base", "GLM-4.5-Base", FRONTIER,
        "Open base model of the flagship at release (28 July 2025) underlying GLM-4.5.",
        date(2025, 7, 28), 131072, TEXT, GLM45_BASE_CARD,
    ),
    _weights(
        "glm-4-5-air-base", "GLM-4.5-Air-Base", LITE,
        "Open base model at release (28 July 2025) underlying GLM-4.5-Air (106B total / 12B active).",
        date(2025, 7, 28), 131072, TEXT, GLM45_AIR_BASE_CARD,
    ),
    _model(
        "glm-4-5-x", "GLM-4.5-X", "glm-4.5-x", FRONTIER,
        "High-speed premium flagship API at release (28 July 2025): GLM-4.5 served faster at a higher price.",
        date(2025, 7, 28), 128_000, TEXT, CLOSED, API,
        _usd(PRICE_2025_07_30, 2.2, 0.45, 8.9, CACHE_NOTE),
        BM_GLM45,
    ),
    _model(
        "glm-4-5-airx", "GLM-4.5-AirX", "glm-4.5-airx", LITE,
        "High-speed version of GLM-4.5-Air at release (28 July 2025).",
        date(2025, 7, 28), 128_000, TEXT, CLOSED, API,
        _usd(PRICE_2025_07_30, 1.1, 0.22, 4.5, CACHE_NOTE),
        BM_GLM45,
    ),
    _model(
        "glm-4-5-flash", "GLM-4.5-Flash", "glm-4.5-flash", LITE,
        "Free tier at release (28 July 2025) of the GLM-4.5 series.",
        date(2025, 7, 28), 128_000, TEXT, CLOSED, API,
        _usd(
            PRICE_2025_07_30, 0.0, None, 0.0,
            "Listed as Free; the snapshot's row label reads GLM-4-Flash but its API model name is glm-4.5-flash.",
        ),
        BM_GLM45,
    ),
    _model(
        "glm-4-5v", "GLM-4.5V", "glm-4.5v", MID,
        "Vision flagship at release (11 August 2025): visual reasoning MoE on GLM-4.5-Air (106B / 12B active); 64K context.",
        date(2025, 8, 11), 64_000, TEXT_IMAGE_VIDEO, OPEN, BOTH,
        _usd(PRICE_2025_08_13, 0.6, 0.11, 1.8),
        BM_GLM45V,
    ),
    # Late 2025 onward.
    _model(
        "glm-4-6", "GLM-4.6", "glm-4.6", FRONTIER,
        "Flagship at release (30 September 2025): context extended to 200K, stronger coding and agents.",
        date(2025, 9, 30), 200_000, TEXT, OPEN, BOTH,
        _usd(PRICE_2025_10_02, 0.6, 0.11, 2.2),
        BM_GLM46,
    ),
    _model(
        "glm-4-6v", "GLM-4.6V", "glm-4.6v", MID,
        "Vision flagship at release (8 December 2025): 106B visual reasoning model with native tool calling; 128K context.",
        date(2025, 12, 8), 128_000, TEXT_IMAGE_VIDEO, OPEN, BOTH,
        _usd(PRICE_2025_12_14, 0.3, 0.05, 0.9),
        ZD_GLM46V,
    ),
    _model(
        "glm-4-6v-flash", "GLM-4.6V-Flash", "glm-4.6v-flash", LITE,
        "Free lightweight vision model at release (8 December 2025) in the GLM-4.6V series; 128K context.",
        date(2025, 12, 8), 128_000, TEXT_IMAGE_VIDEO, OPEN, BOTH,
        _usd(PRICE_2025_12_14, 0.0, None, 0.0, "Listed as Free."),
        ZD_GLM46V,
    ),
    _model(
        "glm-4-7", "GLM-4.7", "glm-4.7", FRONTIER,
        "Flagship at release (22 December 2025): agentic-coding upgrade of GLM-4.6; 200K context.",
        date(2025, 12, 22), 200_000, TEXT, OPEN, BOTH,
        _usd(PRICE_2025_12_23, 0.6, 0.11, 2.2),
        BM_GLM47,
    ),
    _model(
        "glm-4-7-flash", "GLM-4.7-Flash", "glm-4.7-flash", LITE,
        "Free tier at release (19 January 2026): 30B-total / 3B-active free version of GLM-4.7; 200K context.",
        date(2026, 1, 19), 200_000, TEXT, OPEN, BOTH,
        _usd(PRICE_2026_01_21, 0.0, None, 0.0, "Listed as Free."),
        BM_OVERVIEW,
    ),
    _model(
        "glm-ocr", "GLM-OCR", "glm-ocr", LITE,
        "Lightweight document-parsing model at release (3 February 2026): 0.9B-parameter OCR model.",
        date(2026, 2, 3), None, (Modality.IMAGE, Modality.PDF), OPEN, BOTH,
        _usd(PRICE_2026_02_11, 0.03, None, 0.03),
        ZD_GLM_OCR,
    ),
    _model(
        "glm-5", "GLM-5", "glm-5", FRONTIER,
        "Flagship at release (12 February 2026): 744B-total / 40B-active base model for agentic engineering; 200K context.",
        date(2026, 2, 12), 200_000, TEXT, OPEN, BOTH,
        _usd(PRICE_2026_02_11, 1.0, 0.2, 3.2),
        BM_GLM5,
    ),
    _model(
        "glm-5-turbo", "GLM-5-Turbo", "glm-5-turbo", FRONTIER,
        "Agent-tuned flagship variant at release (15 March 2026), optimised for OpenClaw tasks and priced above GLM-5.",
        date(2026, 3, 15), 200_000, TEXT, CLOSED, API,
        _usd(PRICE_2026_03_28, 1.2, 0.24, 4.0),
        BM_GLM5_TURBO,
    ),
    _model(
        "glm-5v-turbo", "GLM-5V-Turbo", "glm-5v-turbo", MID,
        "Multimodal coding model at release (2 April 2026): first multimodal coding base model, smaller than GLM-5.",
        date(2026, 4, 2), 200_000, TEXT_IMAGE_VIDEO, CLOSED, API,
        _usd(PRICE_2026_04_04, 1.2, 0.24, 4.0),
        BM_GLM5V_TURBO,
    ),
)

# Setup details reused across scores.
T1 = ("Source table", "ChatGLM paper Table 1 (open ChatGLM-6B, ChatGLM2-6B, ChatGLM3-6B and GLM-4-9B)")
T2 = ("Source table", "ChatGLM paper Table 2 (GLM-4 on academic benchmarks)")
COT = ("Prompting", "Chain-of-thought prompting")
CG2_CHAT = ("Setup", "Chat-aligned version evaluated zero-shot with chain-of-thought")
CG2_FEW = ("Setup", "Few-shot chain-of-thought")
CG3_ZERO = ("Setup", "0-shot")
GLM4_9B_CHAT_TABLE = ("Source table", "GLM-4-9B-Chat model card evaluation table")
GLM4_CARD_CMP = ("Reported in", "Comparison row in the GLM-4-9B-Chat model card table")
COGVLM2_SETUP = ("Setup", "Pixel-only input, no external OCR tools")
GLM45_REASON = ("Source table", "GLM-4.5 report Table 4 (reasoning benchmarks)")
GLM45_GENERAL = ("Source table", "GLM-4.5 report general-ability table")
GLM45_BASE = ("Source table", "GLM-4.5 report base-model comparison table")
EM = ("Metric", "EM")
GLMV_T2 = ("Setup", "GLM-V paper Table 2; vLLM, max output 8,192 tokens, GPT-4o (2024-11-20) for answer extraction where needed")
GLM46_CTX = ("Setup", "Evaluated under 128K context length")
GLM47_DEFAULT = ("Sampling", "temperature 1.0, top-p 0.95, max new tokens 131072")
GLM47_SWE = ("Sampling", "temperature 0.7, top-p 1.0, max new tokens 16384")
GLM47_TAU = (
    "Setup",
    "Temperature 0, max new tokens 16384; extra user prompt in Retail and Telecom, Airline domain fixes as in the "
    "Claude Opus 4.5 report",
)
GLM47_CARD_CMP = ("Reported in", "GLM-4.6 column of the GLM-4.7 model card table")
GLM5_REASON = ("Sampling", "temperature 1.0, top_p 0.95, max_new_tokens 131072; text-only subset; GPT-5.2 (medium) judge")
GLM5_SWE = ("Harness", "OpenHands with tailored instruction prompt; temperature 0.7, top_p 0.95, max_new_tokens 16384, 200K context")
GPQA_AS = ("Reported as", "GPQA")

SCORES: tuple[BenchmarkScore, ...] = (
    # ChatGLM-6B (ChatGLM paper Table 1).
    _score("chatglm-6b", "gsm8k", 1.5, CHATGLM_PAPER, T1, ("Also reported", "4.82 (few-shot CoT, ChatGLM2-6B README)")),
    _score("chatglm-6b", "math", 3.1, CHATGLM_PAPER, T1),
    _score("chatglm-6b", "bbh", 0.0, CHATGLM_PAPER, T1, ("Also reported", "18.73 (few-shot CoT, ChatGLM2-6B README)")),
    _score("chatglm-6b", "mmlu", 25.2, CHATGLM_PAPER, T1, ("Also reported", "40.63 (ChatGLM2-6B README)")),
    _score("chatglm-6b", "humaneval", 0.0, CHATGLM_PAPER, T1),
    _score("chatglm-6b", "boolq", 51.8, CHATGLM_PAPER, T1),
    _score("chatglm-6b", "hellaswag", 30.4, CHATGLM_PAPER, T1),
    _score("chatglm-6b", "piqa", 65.7, CHATGLM_PAPER, T1),
    _score("chatglm-6b", "drop", 3.9, CHATGLM_PAPER, T1),
    _score("chatglm-6b", "c-eval", 23.7, CHATGLM_PAPER, T1, ("Also reported", "38.9 (ChatGLM2-6B README)")),
    _score("chatglm-6b", "cmmlu", 25.3, CHATGLM_PAPER, T1),
    # ChatGLM2-6B (chat model rows of the ChatGLM2-6B README).
    _score("chatglm2-6b", "mmlu", 45.46, CHATGLM2_GH, CG2_CHAT, ("Also reported", "47.86 (base, few-shot answer-only)")),
    _score("chatglm2-6b", "c-eval", 50.1, CHATGLM2_GH, CG2_CHAT, ("Also reported", "51.7 (base, few-shot answer-only)")),
    _score("chatglm2-6b", "gsm8k", 28.05, CHATGLM2_GH, CG2_FEW, ("Also reported", "20.45 (500-query Chinese translation)")),
    _score("chatglm2-6b", "bbh", 30.00, CHATGLM2_GH, CG2_FEW),
    # ChatGLM3-6B-Base (ChatGLM3 README) and paper-only columns.
    _score("chatglm3-6b-base", "gsm8k", 72.3, CHATGLM3_GH, ("Setup", "0-shot CoT")),
    _score("chatglm3-6b-base", "math", 25.7, CHATGLM3_GH, ("Setup", "0-shot CoT")),
    _score("chatglm3-6b-base", "bbh", 66.1, CHATGLM3_GH, ("Setup", "3-shot")),
    _score("chatglm3-6b-base", "mmlu", 61.4, CHATGLM3_GH, CG3_ZERO),
    _score("chatglm3-6b-base", "c-eval", 69.0, CHATGLM3_GH, CG3_ZERO),
    _score("chatglm3-6b-base", "cmmlu", 67.5, CHATGLM3_GH, CG3_ZERO),
    _score("chatglm3-6b-base", "mbpp", 52.4, CHATGLM3_GH, ("Setup", "0-shot generation, Pass@1 from running test cases")),
    _score("chatglm3-6b-base", "agieval", 53.7, CHATGLM3_GH, CG3_ZERO),
    _score("chatglm3-6b-base", "humaneval", 58.5, CHATGLM_PAPER, T1),
    _score("chatglm3-6b-base", "boolq", 87.9, CHATGLM_PAPER, T1),
    _score("chatglm3-6b-base", "hellaswag", 79.7, CHATGLM_PAPER, T1),
    _score("chatglm3-6b-base", "piqa", 80.1, CHATGLM_PAPER, T1),
    _score("chatglm3-6b-base", "drop", 70.9, CHATGLM_PAPER, T1),
    # ChatGLM3-6B (comparison row in the GLM-4-9B-Chat card).
    _score("chatglm3-6b", "mt-bench", 5.50, GLM4_9B_CHAT_CARD, GLM4_CARD_CMP),
    _score("chatglm3-6b", "ifeval", 28.1, GLM4_9B_CHAT_CARD, GLM4_CARD_CMP),
    _score("chatglm3-6b", "mmlu", 66.4, GLM4_9B_CHAT_CARD, GLM4_CARD_CMP),
    _score("chatglm3-6b", "humaneval", 58.5, GLM4_9B_CHAT_CARD, GLM4_CARD_CMP),
    # GLM-4 (0116) and GLM-4-Air (0605), ChatGLM paper Tables 2-3.
    _score("glm-4-0116", "mmlu", 81.5, CHATGLM_PAPER, T2, ("Format", "All answers shown; model picks the letter")),
    _score("glm-4-0116", "gsm8k", 87.6, CHATGLM_PAPER, T2, COT),
    _score("glm-4-0116", "math", 47.9, CHATGLM_PAPER, T2, COT),
    _score("glm-4-0116", "bbh", 82.3, CHATGLM_PAPER, T2, COT),
    _score("glm-4-0116", "humaneval", 72.0, CHATGLM_PAPER, T2),
    _score("glm-4-air", "mmlu", 81.9, CHATGLM_PAPER, T2, ("Format", "All answers shown; model picks the letter")),
    _score("glm-4-air", "gsm8k", 90.9, CHATGLM_PAPER, T2, COT),
    _score("glm-4-air", "math", 57.9, CHATGLM_PAPER, T2, COT),
    _score("glm-4-air", "bbh", 80.4, CHATGLM_PAPER, T2, COT),
    _score("glm-4-air", "humaneval", 75.7, CHATGLM_PAPER, T2),
    _score(
        "glm-4-air", "ifeval", 80.4, CHATGLM_PAPER,
        ("Setup", "ChatGLM paper Table 3, English, prompt-level loose"),
        ("Also reported", "75.2 (prompt strict); 86.1 (instruction loose); 82.3 (instruction strict)"),
    ),
    # CogVLM2 (model card table).
    _score("cogvlm2-llama3-chat-19b", "textvqa", 84.2, COGVLM2_CARD, COGVLM2_SETUP),
    _score("cogvlm2-llama3-chat-19b", "docvqa", 92.3, COGVLM2_CARD, COGVLM2_SETUP),
    _score("cogvlm2-llama3-chat-19b", "chartqa", 81.0, COGVLM2_CARD, COGVLM2_SETUP),
    _score("cogvlm2-llama3-chat-19b", "mmmu", 44.3, COGVLM2_CARD, COGVLM2_SETUP),
    _score("cogvlm2-llama3-chat-19b", "mmbench", 80.5, COGVLM2_CARD, COGVLM2_SETUP),
    _score("cogvlm2-llama3-chinese-chat-19b", "textvqa", 85.0, COGVLM2_CARD, COGVLM2_SETUP),
    _score("cogvlm2-llama3-chinese-chat-19b", "docvqa", 88.4, COGVLM2_CARD, COGVLM2_SETUP),
    _score("cogvlm2-llama3-chinese-chat-19b", "chartqa", 74.7, COGVLM2_CARD, COGVLM2_SETUP),
    _score("cogvlm2-llama3-chinese-chat-19b", "mmmu", 42.8, COGVLM2_CARD, COGVLM2_SETUP),
    _score("cogvlm2-llama3-chinese-chat-19b", "mmbench", 78.9, COGVLM2_CARD, COGVLM2_SETUP),
    # GLM-4-9B (model card; paper Table 1 for the rest).
    _score("glm-4-9b", "mmlu", 74.7, GLM4_9B_CARD, ("Source table", "GLM-4-9B base-model card table")),
    _score("glm-4-9b", "c-eval", 77.1, GLM4_9B_CARD, ("Source table", "GLM-4-9B base-model card table")),
    _score("glm-4-9b", "gsm8k", 84.0, GLM4_9B_CARD, ("Source table", "GLM-4-9B base-model card table")),
    _score("glm-4-9b", "math", 30.4, GLM4_9B_CARD, ("Source table", "GLM-4-9B base-model card table")),
    _score("glm-4-9b", "humaneval", 70.1, GLM4_9B_CARD, ("Source table", "GLM-4-9B base-model card table")),
    _score("glm-4-9b", "bbh", 76.3, CHATGLM_PAPER, T1),
    _score("glm-4-9b", "boolq", 89.6, CHATGLM_PAPER, T1),
    _score("glm-4-9b", "hellaswag", 82.6, CHATGLM_PAPER, T1),
    _score("glm-4-9b", "piqa", 79.1, CHATGLM_PAPER, T1),
    _score("glm-4-9b", "drop", 77.2, CHATGLM_PAPER, T1),
    _score("glm-4-9b", "cmmlu", 75.1, CHATGLM_PAPER, T1),
    # GLM-4-9B-Chat (model card; paper Table 2 for BBH).
    _score("glm-4-9b-chat", "mt-bench", 8.35, GLM4_9B_CHAT_CARD, GLM4_9B_CHAT_TABLE),
    _score(
        "glm-4-9b-chat", "ifeval", 69.0, GLM4_9B_CHAT_CARD, GLM4_9B_CHAT_TABLE,
        ("Also reported", "73.0 (English prompt-level loose, ChatGLM paper Table 3)"),
    ),
    _score("glm-4-9b-chat", "mmlu", 72.4, GLM4_9B_CHAT_CARD, GLM4_9B_CHAT_TABLE),
    _score("glm-4-9b-chat", "c-eval", 75.6, GLM4_9B_CHAT_CARD, GLM4_9B_CHAT_TABLE),
    _score("glm-4-9b-chat", "gsm8k", 79.6, GLM4_9B_CHAT_CARD, GLM4_9B_CHAT_TABLE),
    _score("glm-4-9b-chat", "math", 50.6, GLM4_9B_CHAT_CARD, GLM4_9B_CHAT_TABLE),
    _score("glm-4-9b-chat", "humaneval", 71.8, GLM4_9B_CHAT_CARD, GLM4_9B_CHAT_TABLE),
    _score("glm-4-9b-chat", "bbh", 76.3, CHATGLM_PAPER, T2, COT),
    _score(
        "glm-4-9b-chat", "mgsm", 65.3, GLM4_9B_CHAT_CARD,
        ("Source table", "GLM-4-9B-Chat multilingual table"), ("Languages", "zh, en, bn, de, es, fr, ja, ru, sw, te, th"),
    ),
    # GLM-4V-9B (model card).
    _score(
        "glm-4v-9b", "mmbench", 81.1, GLM4V_9B_CARD,
        ("Reported as", "MMBench-EN-Test"), ("Also reported", "79.4 (MMBench-CN-Test)"),
    ),
    _score("glm-4v-9b", "mmmu", 47.2, GLM4V_9B_CARD, ("Source table", "GLM-4V-9B model card multimodal table")),
    _score("glm-4v-9b", "ai2d", 81.1, GLM4V_9B_CARD, ("Source table", "GLM-4V-9B model card multimodal table")),
    # GLM-4-32B-0414 (model card).
    _score("glm-4-32b-0414", "ifeval", 87.6, GLM4_32B_0414_CARD, ("Source table", "GLM-4-32B-0414 card agent and instruction table")),
    _score(
        "glm-4-32b-0414", "simpleqa-tools", 88.1, GLM4_32B_0414_CARD,
        ("Setup", "About 500 sampled test cases, basic search and click tools, averaged over 3 runs"),
    ),
    _score(
        "glm-4-32b-0414", "swe-bench-verified", 33.8, GLM4_32B_0414_CARD,
        ("Harness", "Moatless v0.0.3, react response format, max 30 iterations, no retries"),
        ("Also reported", "30.7 (Agentless); 27.2 (OpenHands)"),
    ),
    # GLM-4.1V-9B-Thinking, GLM-4.5V and GLM-4.6V (GLM-V paper Table 2).
    _score("glm-4-1v-9b-thinking", "mmbench", 85.8, GLMV_PAPER, GLMV_T2, ("Reported as", "MMBench V1.1 (EN)"), ("Also reported", "84.7 (CN)")),
    _score("glm-4-1v-9b-thinking", "mmmu", 68.0, GLMV_PAPER, GLMV_T2, ("Split", "Val")),
    _score("glm-4-1v-9b-thinking", "mmmu-pro", 57.1, GLMV_PAPER, GLMV_T2),
    _score("glm-4-1v-9b-thinking", "mathvista", 80.7, GLMV_PAPER, GLMV_T2),
    _score("glm-4-1v-9b-thinking", "ai2d", 87.9, GLMV_PAPER, GLMV_T2),
    _score("glm-4-1v-9b-thinking", "video-mme", 68.2, GLMV_PAPER, GLMV_T2, ("Subtitles", "Without subtitles"), ("Also reported", "73.6 (with subtitles)")),
    _score("glm-4-5v", "mmbench", 88.2, GLMV_PAPER, GLMV_T2, ("Reported as", "MMBench V1.1 (EN)"), ("Also reported", "88.3 (CN)")),
    _score("glm-4-5v", "mmmu", 75.4, GLMV_PAPER, GLMV_T2, ("Split", "Val")),
    _score("glm-4-5v", "mmmu-pro", 65.2, GLMV_PAPER, GLMV_T2),
    _score("glm-4-5v", "mathvista", 84.6, GLMV_PAPER, GLMV_T2),
    _score("glm-4-5v", "ai2d", 88.1, GLMV_PAPER, GLMV_T2),
    _score("glm-4-5v", "video-mme", 74.6, GLMV_PAPER, GLMV_T2, ("Subtitles", "Without subtitles"), ("Also reported", "80.7 (with subtitles)")),
    _score("glm-4-6v", "mmbench", 88.8, GLMV_PAPER, GLMV_T2, ("Reported as", "MMBench V1.1 (EN)"), ("Also reported", "88.2 (CN)")),
    _score("glm-4-6v", "mmmu", 76.0, GLMV_PAPER, GLMV_T2, ("Split", "Val")),
    _score("glm-4-6v", "mmmu-pro", 66.0, GLMV_PAPER, GLMV_T2),
    _score("glm-4-6v", "mathvista", 85.2, GLMV_PAPER, GLMV_T2),
    _score("glm-4-6v", "ai2d", 88.8, GLMV_PAPER, GLMV_T2),
    _score("glm-4-6v", "video-mme", 74.8, GLMV_PAPER, GLMV_T2, ("Subtitles", "Without subtitles"), ("Also reported", "81.8 (with subtitles)")),
    # GLM-4.5 (GLM-4.5 report).
    _score("glm-4-5", "mmlu-pro", 84.6, GLM45_PAPER, GLM45_REASON),
    _score("glm-4-5", "aime-2024", 91.0, GLM45_PAPER, GLM45_REASON, ("Sampling", "Avg@32")),
    _score("glm-4-5", "math-500", 98.2, GLM45_PAPER, GLM45_REASON),
    _score("glm-4-5", "hle", 14.4, GLM45_PAPER, GLM45_REASON, ("Subset", "Text-only questions, GPT-4o judge")),
    _score("glm-4-5", "livecodebench", 72.9, GLM45_PAPER, GLM45_REASON, ("Window", "Problems 2024-07-01 to 2025-01-01")),
    _score(
        "glm-4-5", "swe-bench-verified", 64.2, GLM45_PAPER,
        ("Harness", "OpenHands v0.34.0, 100 iterations, history truncation to stay within 128K"),
    ),
    _score("glm-4-5", "browsecomp", 26.4, GLM45_PAPER, ("Source table", "GLM-4.5 report agentic benchmark table")),
    _score("glm-4-5", "mmlu", 90.0, GLM45_PAPER, GLM45_GENERAL, EM),
    _score("glm-4-5", "simpleqa", 26.4, GLM45_PAPER, GLM45_GENERAL, ("Metric", "Correct")),
    _score("glm-4-5", "ifeval", 86.1, GLM45_PAPER, GLM45_GENERAL, ("Metric", "Prompt Strict")),
    # GLM-4.5-Air (archived catalog model): legacy benchmarks from the GLM-4.5 report.
    _score("glm-4-5-air", "mmlu-pro", 81.4, GLM45_PAPER, GLM45_REASON),
    _score("glm-4-5-air", "aime-2024", 89.4, GLM45_PAPER, GLM45_REASON, ("Sampling", "Avg@32")),
    _score("glm-4-5-air", "math-500", 98.1, GLM45_PAPER, GLM45_REASON),
    _score("glm-4-5-air", "livecodebench", 70.7, GLM45_PAPER, GLM45_REASON, ("Window", "Problems 2024-07-01 to 2025-01-01")),
    _score("glm-4-5-air", "mmlu", 87.4, GLM45_PAPER, GLM45_GENERAL, EM),
    _score("glm-4-5-air", "simpleqa", 14.5, GLM45_PAPER, GLM45_GENERAL, ("Metric", "Correct")),
    _score("glm-4-5-air", "ifeval", 86.3, GLM45_PAPER, GLM45_GENERAL, ("Metric", "Prompt Strict")),
    # GLM-4.5-Base (GLM-4.5 report base-model table).
    _score("glm-4-5-base", "simpleqa", 30.0, GLM45_PAPER, GLM45_BASE, EM),
    _score("glm-4-5-base", "bbh", 86.2, GLM45_PAPER, GLM45_BASE, EM),
    _score("glm-4-5-base", "mmlu", 86.1, GLM45_PAPER, GLM45_BASE, EM),
    _score("glm-4-5-base", "hellaswag", 87.1, GLM45_PAPER, GLM45_BASE, EM),
    _score("glm-4-5-base", "piqa", 85.3, GLM45_PAPER, GLM45_BASE, EM),
    _score("glm-4-5-base", "triviaqa", 80.0, GLM45_PAPER, GLM45_BASE, EM),
    _score("glm-4-5-base", "gsm8k", 79.4, GLM45_PAPER, GLM45_BASE, EM),
    _score("glm-4-5-base", "math", 61.0, GLM45_PAPER, GLM45_BASE, EM),
    _score("glm-4-5-base", "c-eval", 86.9, GLM45_PAPER, GLM45_BASE, EM),
    # GLM-4.6 (launch blog chart; GLM-4.7 card column for benchmarks the blog lacks).
    _score(
        "glm-4-6", "gpqa-diamond", 81.0, GLM46_BLOG, GLM46_CTX, GPQA_AS, ("Also reported", "82.9 (with tools)"),
        ("Subset", "Diamond: the GLM-4.7 model card lists GLM-4.6 at 81.0 on GPQA-Diamond"),
    ),
    _score("glm-4-6", "aime-2025", 93.9, GLM46_BLOG, GLM46_CTX, ("Also reported", "98.6 (with tools)")),
    _score("glm-4-6", "livecodebench", 82.8, GLM46_BLOG, GLM46_CTX, ("Reported as", "LiveCodeBench v6"), ("Also reported", "84.5 (with tools)")),
    _score("glm-4-6", "hle", 17.2, GLM46_BLOG, GLM46_CTX),
    _score("glm-4-6", "hle-tools", 30.4, GLM46_BLOG, GLM46_CTX, ("Tools", "With tools")),
    _score("glm-4-6", "browsecomp", 45.1, GLM46_BLOG, GLM46_CTX, ("Also reported", "57.5 (with context management, GLM-4.7 card)")),
    _score("glm-4-6", "swe-bench-verified", 68.0, GLM46_BLOG, GLM46_CTX),
    _score("glm-4-6", "tau2-bench", 75.9, GLM46_BLOG, GLM46_CTX, ("Reported as", "τ²-Bench (Weighted)"), ("Also reported", "75.2 (GLM-4.7 card)")),
    _score("glm-4-6", "mmlu-pro", 83.2, GLM47_CARD, GLM47_CARD_CMP),
    _score("glm-4-6", "swe-bench-multilingual", 53.8, GLM47_CARD, GLM47_CARD_CMP),
    _score("glm-4-6", "terminal-bench-2-0", 24.5, GLM47_CARD, GLM47_CARD_CMP),
    # GLM-4.7 (model card).
    _score("glm-4-7", "mmlu-pro", 84.3, GLM47_CARD, GLM47_DEFAULT),
    _score("glm-4-7", "gpqa-diamond", 85.7, GLM47_CARD, GLM47_DEFAULT),
    _score("glm-4-7", "hle", 24.8, GLM47_CARD, GLM47_DEFAULT),
    _score("glm-4-7", "hle-tools", 42.8, GLM47_CARD, GLM47_DEFAULT, ("Tools", "With tools")),
    _score("glm-4-7", "aime-2025", 95.7, GLM47_CARD, GLM47_DEFAULT),
    _score("glm-4-7", "livecodebench", 84.9, GLM47_CARD, GLM47_DEFAULT, ("Reported as", "LiveCodeBench-v6")),
    _score("glm-4-7", "swe-bench-verified", 73.8, GLM47_CARD, GLM47_SWE),
    _score("glm-4-7", "swe-bench-multilingual", 66.7, GLM47_CARD, ("Reported in", "GLM-4.7 model card table; settings not separately stated")),
    _score("glm-4-7", "terminal-bench-2-0", 41.0, GLM47_CARD, GLM47_SWE, ("Mode", "Preserved Thinking mode")),
    _score("glm-4-7", "browsecomp", 52.0, GLM47_CARD, GLM47_DEFAULT, ("Also reported", "67.5 (with context management)")),
    _score("glm-4-7", "tau2-bench", 87.4, GLM47_CARD, GLM47_TAU),
    # GLM-4.7-Flash (model card).
    _score("glm-4-7-flash", "aime-2025", 91.6, GLM47_FLASH_CARD, GLM47_DEFAULT),
    _score("glm-4-7-flash", "hle", 14.4, GLM47_FLASH_CARD, GLM47_DEFAULT),
    _score("glm-4-7-flash", "swe-bench-verified", 59.2, GLM47_FLASH_CARD, GLM47_SWE),
    _score("glm-4-7-flash", "tau2-bench", 79.5, GLM47_FLASH_CARD, GLM47_TAU),
    _score("glm-4-7-flash", "browsecomp", 42.8, GLM47_FLASH_CARD, GLM47_DEFAULT),
    # GLM-5 (model card).
    _score("glm-5", "hle", 30.5, GLM5_CARD, GLM5_REASON),
    _score("glm-5", "hle-tools", 50.4, GLM5_CARD, GLM5_REASON, ("Context", "Up to 202,752 tokens with tools")),
    _score("glm-5", "gpqa-diamond", 86.0, GLM5_CARD, GLM5_REASON),
    _score("glm-5", "swe-bench-verified", 77.8, GLM5_CARD, GLM5_SWE),
    _score("glm-5", "swe-bench-multilingual", 73.3, GLM5_CARD, GLM5_SWE),
    _score(
        "glm-5", "terminal-bench-2-0", 56.2, GLM5_CARD,
        ("Harness", "Terminus 2; timeout 2h, temperature 0.7, top_p 1.0, 128K context, 16 CPUs / 32 GB RAM"),
        ("Also reported", "60.7 (verified task fixes); 56.2 / 61.1 (Claude Code)"),
    ),
    _score(
        "glm-5", "cybergym", 43.2, GLM5_CARD,
        ("Harness", "Claude Code 2.1.18, think mode, no web tools, 250-minute timeout; single-run Pass@1 over 1,507 tasks"),
    ),
    _score(
        "glm-5", "browsecomp", 62.0, GLM5_CARD,
        ("Context", "Keeps details of the most recent 5 turns"), ("Also reported", "75.9 (with context management)"),
    ),
    _score(
        "glm-5", "tau2-bench", 89.7, GLM5_CARD,
        ("Setup", "Prompt adjustment in Retail and Telecom; Airline domain fixes from the Claude Opus 4.5 system card"),
    ),
)

BENCHMARKS: tuple[BenchmarkDefinition, ...] = (
    # swe-bench-multilingual and terminal-bench-2-0 are defined in history/minimax.py.
    _benchmark(
        "tau2-bench",
        "τ²-bench (overall)",
        REASONING,
        "τ²-bench, average over its airline, retail and telecom domains",
        PROVIDER_SETUP,
        _info(
            "Tool-using customer-service agents that must follow domain policy while talking to an LLM-simulated user, "
            "including a dual-control telecom domain where the user also acts on the shared state.",
            "τ²-bench airline, retail and telecom domains, reported as one overall number.",
            "Share of tasks completed correctly, as a percentage; the provider chooses how domains are averaged.",
            "Higher scores indicate more reliable policy-following tool use.",
            ("Domain weighting, prompt addenda and domain fixes are recorded per score.",),
            (
                "Overall numbers depend on how domains are weighted and on provider prompt or task fixes.",
                "Not comparable with single-domain τ²-bench scores.",
            ),
        ),
        _paper(
            "τ²-Bench: Evaluating Conversational Agents in a Dual-Control Environment",
            "Barres et al.",
            "https://arxiv.org/abs/2506.07982",
            date(2025, 6, 9),
        ),
    ),
)
