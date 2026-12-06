"""Moonshot AI model history since 2022-11-30 (stage module; see history/__init__.py)."""

from datetime import date

from app.model_benchmarks.builders import (
    not_applicable_pricing,
    not_reported_pricing,
    source,
)
from app.model_benchmarks.types import (
    Availability,
    BenchmarkScore,
    Modality,
    ModelRecord,
    ModelTier,
    SetupDetail,
    WeightsStatus,
)

STAGE_DATE = date(2026, 12, 6)


def _moonshot(title: str, url: str, published_at: date | None):
    return source(title, "Moonshot AI", "moonshot", url, published_at, verified_at=STAGE_DATE)


# Announcements and changelog (platform.kimi.com, formerly platform.moonshot.cn)
CHANGELOG = _moonshot(
    "Kimi 开放平台：新功能发布记录",
    "https://platform.kimi.com/blog/posts/changelog",
    date(2025, 11, 7),
)
THINKING_PREVIEW_BLOG = _moonshot(
    "Kimi 长思考模型 API 正式发布",
    "https://platform.kimi.com/blog/posts/kimi-thinking",
    date(2025, 5, 6),
)
K2_0905_BLOG = _moonshot(
    "Kimi K2 模型更新，带来更强的代码能力、更快的 API",
    "https://platform.kimi.com/blog/posts/kimi-k2-0905",
    date(2025, 9, 5),
)
K2_THINKING_BLOG = _moonshot(
    "Kimi K2 Thinking 模型发布并开源，全面提升 Agent 和推理能力",
    "https://platform.kimi.com/blog/posts/k2-think",
    date(2025, 11, 6),
)
PRICING_JUNE_2025 = _moonshot(
    "Model Inference Pricing Explanation (archived 2025-06-17)",
    "https://web.archive.org/web/20250617080255/https://platform.moonshot.ai/docs/pricing/chat",
    None,
)
VISION_GUIDE = _moonshot(
    "使用 Kimi 视觉模型（Vision）(archived 2026-03-31)",
    "https://web.archive.org/web/20260331115733/https://platform.moonshot.cn/docs/guide/use-kimi-vision-model",
    None,
)

# Model cards, repositories and technical reports
MOONLIGHT_PAPER = _moonshot(
    "Muon is Scalable for LLM Training", "https://arxiv.org/abs/2502.16982", date(2025, 2, 24)
)
MOONLIGHT_CARD = _moonshot(
    "Moonlight-16B-A3B model card", "https://huggingface.co/moonshotai/Moonlight-16B-A3B", None
)
MOONLIGHT_INSTRUCT_CARD = _moonshot(
    "Moonlight-16B-A3B-Instruct model card",
    "https://huggingface.co/moonshotai/Moonlight-16B-A3B-Instruct",
    None,
)
KIMI_VL_REPORT = _moonshot(
    "Kimi-VL Technical Report", "https://arxiv.org/abs/2504.07491", date(2025, 4, 10)
)
KIMI_VL_REPO = _moonshot("Kimi-VL GitHub repository", "https://github.com/MoonshotAI/Kimi-VL", None)
KIMI_VL_INSTRUCT_CARD = _moonshot(
    "Kimi-VL-A3B-Instruct model card", "https://huggingface.co/moonshotai/Kimi-VL-A3B-Instruct", None
)
KIMI_VL_THINKING_CARD = _moonshot(
    "Kimi-VL-A3B-Thinking model card", "https://huggingface.co/moonshotai/Kimi-VL-A3B-Thinking", None
)
KIMI_VL_2506_CARD = _moonshot(
    "Kimi-VL-A3B-Thinking-2506 model card",
    "https://huggingface.co/moonshotai/Kimi-VL-A3B-Thinking-2506",
    None,
)
KIMI_AUDIO_REPO = _moonshot(
    "Kimi-Audio GitHub repository", "https://github.com/MoonshotAI/Kimi-Audio", None
)
KIMI_AUDIO_CARD = _moonshot(
    "Kimi-Audio-7B model card", "https://huggingface.co/moonshotai/Kimi-Audio-7B", None
)
KIMI_AUDIO_INSTRUCT_CARD = _moonshot(
    "Kimi-Audio-7B-Instruct model card",
    "https://huggingface.co/moonshotai/Kimi-Audio-7B-Instruct",
    None,
)
KIMI_DEV_BLOG = _moonshot(
    "Introducing Kimi-Dev: A Strong and Open-source Coding LLM for Issue Resolution",
    "https://moonshotai.github.io/Kimi-Dev/",
    date(2025, 6, 16),
)
KIMI_DEV_CARD = _moonshot(
    "Kimi-Dev-72B model card", "https://huggingface.co/moonshotai/Kimi-Dev-72B", None
)
K2_BASE_CARD = _moonshot(
    "Kimi-K2-Base model card", "https://huggingface.co/moonshotai/Kimi-K2-Base", None
)
K2_INSTRUCT_CARD = _moonshot(
    "Kimi-K2-Instruct model card", "https://huggingface.co/moonshotai/Kimi-K2-Instruct", None
)
K2_0905_CARD = _moonshot(
    "Kimi-K2-Instruct-0905 model card",
    "https://huggingface.co/moonshotai/Kimi-K2-Instruct-0905",
    None,
)
K2_THINKING_CARD = _moonshot(
    "Kimi-K2-Thinking model card", "https://huggingface.co/moonshotai/Kimi-K2-Thinking", None
)
KIMI_LINEAR_PAPER = _moonshot(
    "Kimi Linear: An Expressive, Efficient Attention Architecture",
    "https://arxiv.org/abs/2510.26692",
    date(2025, 10, 30),
)
KIMI_LINEAR_BASE_CARD = _moonshot(
    "Kimi-Linear-48B-A3B-Base model card",
    "https://huggingface.co/moonshotai/Kimi-Linear-48B-A3B-Base",
    None,
)
KIMI_LINEAR_INSTRUCT_CARD = _moonshot(
    "Kimi-Linear-48B-A3B-Instruct model card",
    "https://huggingface.co/moonshotai/Kimi-Linear-48B-A3B-Instruct",
    None,
)
K25_CARD = _moonshot("Kimi K2.5 model card", "https://huggingface.co/moonshotai/Kimi-K2.5", None)

TEXT = (Modality.TEXT,)
TEXT_IMAGE = (Modality.TEXT, Modality.IMAGE)
TEXT_IMAGE_VIDEO = (Modality.TEXT, Modality.IMAGE, Modality.VIDEO)
AUDIO_TEXT_IN = (Modality.AUDIO, Modality.TEXT)
TEXT_AUDIO_OUT = (Modality.TEXT, Modality.AUDIO)

NO_ARCHIVED_PRICE = (
    "No first-party page fetched in this stage states the launch price: the archived "
    "platform pricing pages load their price tables client-side, so the snapshots carry no prices."
)


def _weights(card, note: str = "Weights-only release; Moonshot sells no API access to this checkpoint."):
    return not_applicable_pricing(card, note)


def _record(model_id, name, api_id, tier, reason, released, context, inputs, outputs, weights,
            availability, pricing, spec) -> ModelRecord:
    return ModelRecord(
        id=model_id, display_name=name, api_model_id=api_id, provider_id="moonshot", tier=tier,
        tier_reason=reason, release_date=released, context_window_tokens=context,
        input_modalities=inputs, output_modalities=outputs, weights_status=weights,
        availability=availability, pricing=pricing, specification_source=spec,
        verified_at=STAGE_DATE, archived_at=STAGE_DATE,
    )


OPEN = WeightsStatus.OPEN_WEIGHT
CLOSED = WeightsStatus.CLOSED
WEIGHTS = Availability.OFFICIAL_WEIGHTS
API = Availability.OFFICIAL_API
API_AND_WEIGHTS = Availability.OFFICIAL_API_AND_WEIGHTS
LITE = ModelTier.LITE
MID = ModelTier.MID_RANGE
FRONTIER = ModelTier.FRONTIER

VISION_PREVIEW_REASON = (
    "Editorial placement at release (January 2025): vision variant of the moonshot-v1 line, then "
    "Moonshot's only API family; the 8k/32k/128k vision ids differ by context length. "
    "The page cited states no context window."
)
VISION_PREVIEW_PRICING = not_reported_pricing(
    CHANGELOG, "Launched on the CN platform on 2025-01-13 (changelog). " + NO_ARCHIVED_PRICE
)

MODELS: tuple[ModelRecord, ...] = (
    _record("moonshot-v1-8k-vision-preview", "Moonshot v1 8K Vision Preview",
            "moonshot-v1-8k-vision-preview", FRONTIER, VISION_PREVIEW_REASON, date(2025, 1, 13),
            None, TEXT_IMAGE, TEXT, CLOSED, API, VISION_PREVIEW_PRICING, VISION_GUIDE),
    _record("moonshot-v1-32k-vision-preview", "Moonshot v1 32K Vision Preview",
            "moonshot-v1-32k-vision-preview", FRONTIER, VISION_PREVIEW_REASON, date(2025, 1, 13),
            None, TEXT_IMAGE, TEXT, CLOSED, API, VISION_PREVIEW_PRICING, VISION_GUIDE),
    _record("moonshot-v1-128k-vision-preview", "Moonshot v1 128K Vision Preview",
            "moonshot-v1-128k-vision-preview", FRONTIER, VISION_PREVIEW_REASON, date(2025, 1, 13),
            None, TEXT_IMAGE, TEXT, CLOSED, API, VISION_PREVIEW_PRICING, VISION_GUIDE),
    _record("moonlight-16b-a3b", "Moonlight-16B-A3B", None, LITE,
            "Small research MoE (16B total, 3B active, Muon optimizer) at release (February 2025); "
            "pretrained base checkpoint.",
            date(2025, 2, 24), 8_000, TEXT, TEXT, OPEN, WEIGHTS, _weights(MOONLIGHT_CARD),
            MOONLIGHT_CARD),
    _record("moonlight-16b-a3b-instruct", "Moonlight-16B-A3B-Instruct", None, LITE,
            "Small research MoE (16B total, 3B active) at release (February 2025); "
            "instruction-tuned checkpoint released with the base model.",
            date(2025, 2, 24), 8_000, TEXT, TEXT, OPEN, WEIGHTS, _weights(MOONLIGHT_INSTRUCT_CARD),
            MOONLIGHT_INSTRUCT_CARD),
    _record("kimi-vl-a3b-instruct", "Kimi-VL-A3B-Instruct", None, LITE,
            "Efficient open vision-language MoE (2.8B active LLM parameters) at release "
            "(April 2025, Kimi-VL technical report).",
            date(2025, 4, 10), 128_000, TEXT_IMAGE_VIDEO, TEXT, OPEN, WEIGHTS,
            _weights(KIMI_VL_INSTRUCT_CARD), KIMI_VL_INSTRUCT_CARD),
    _record("kimi-vl-a3b-thinking", "Kimi-VL-A3B-Thinking", None, LITE,
            "Efficient open long-thinking vision-language MoE at release (April 2025); "
            "Moonshot later marked it deprecated in favour of the 2506 version.",
            date(2025, 4, 10), 128_000, TEXT_IMAGE_VIDEO, TEXT, OPEN, WEIGHTS,
            _weights(KIMI_VL_THINKING_CARD), KIMI_VL_THINKING_CARD),
    _record("kimi-audio-7b-instruct", "Kimi-Audio-7B-Instruct", None, LITE,
            "Small open audio foundation model (7B, built on Qwen2.5-7B) at release (April 2025); "
            "takes audio and text, returns text and audio.",
            date(2025, 4, 25), None, AUDIO_TEXT_IN, TEXT_AUDIO_OUT, OPEN, WEIGHTS,
            _weights(KIMI_AUDIO_INSTRUCT_CARD), KIMI_AUDIO_REPO),
    _record("kimi-audio-7b", "Kimi-Audio-7B", None, LITE,
            "Small open audio foundation model at release (April 2025); pretrained base model "
            "without fine-tuning.",
            date(2025, 4, 27), None, AUDIO_TEXT_IN, TEXT_AUDIO_OUT, OPEN, WEIGHTS,
            _weights(KIMI_AUDIO_CARD), KIMI_AUDIO_REPO),
    _record("kimi-thinking-preview", "Kimi Thinking Preview", "kimi-thinking-preview", FRONTIER,
            "Moonshot's latest k-series multimodal thinking model at release (May 2025); "
            "discontinued when K2 Thinking launched in November 2025.",
            date(2025, 5, 6), 128_000, TEXT_IMAGE, TEXT, CLOSED, API,
            not_reported_pricing(THINKING_PREVIEW_BLOG, NO_ARCHIVED_PRICE), PRICING_JUNE_2025),
    _record("kimi-dev-72b", "Kimi-Dev-72B", None, MID,
            "Editorial placement at release (June 2025): open 72B coding model for issue "
            "resolution, below Moonshot's general flagship.",
            date(2025, 6, 16), None, TEXT, TEXT, OPEN, WEIGHTS, _weights(KIMI_DEV_CARD),
            KIMI_DEV_BLOG),
    _record("kimi-vl-a3b-thinking-2506", "Kimi-VL-A3B-Thinking-2506", None, LITE,
            "Efficient open vision-language thinking MoE at release (June 2025), updating "
            "Kimi-VL-A3B-Thinking.",
            date(2025, 6, 21), 128_000, TEXT_IMAGE_VIDEO, TEXT, OPEN, WEIGHTS,
            _weights(KIMI_VL_2506_CARD), KIMI_VL_REPO),
    _record("kimi-k2-base", "Kimi K2 Base", None, FRONTIER,
            "Foundation checkpoint of Moonshot's 1T-parameter flagship at release (July 2025).",
            date(2025, 7, 11), 128_000, TEXT, TEXT, OPEN, WEIGHTS, _weights(K2_BASE_CARD),
            K2_BASE_CARD),
    _record("kimi-k2-instruct", "Kimi K2 Instruct", "kimi-k2-0711-preview", FRONTIER,
            "Flagship at release (July 2025), served as kimi-k2-0711-preview; kimi-k2-turbo-preview "
            "(August 2025) is a faster serving of the same model, not a separate record.",
            date(2025, 7, 11), 128_000, TEXT, TEXT, OPEN, API_AND_WEIGHTS,
            not_reported_pricing(CHANGELOG, "API launched 2025-07-11 (changelog). " + NO_ARCHIVED_PRICE),
            K2_INSTRUCT_CARD),
    _record("kimi-k2-instruct-0905", "Kimi K2-Instruct-0905", "kimi-k2-0905-preview", FRONTIER,
            "Flagship at release (September 2025), replacing the 0711 version; the turbo id was "
            "moved to this model.",
            date(2025, 9, 5), 256_000, TEXT, TEXT, OPEN, API_AND_WEIGHTS,
            not_reported_pricing(K2_0905_BLOG, "The launch post says pricing is unchanged from the "
                                 "0711 version but quotes no figures. " + NO_ARCHIVED_PRICE),
            K2_0905_CARD),
    _record("kimi-linear-48b-a3b-base", "Kimi-Linear-48B-A3B-Base", None, LITE,
            "Research hybrid linear-attention MoE (48B total, 3B active) at release (October 2025); "
            "base checkpoint.",
            date(2025, 10, 30), 1_000_000, TEXT, TEXT, OPEN, WEIGHTS,
            _weights(KIMI_LINEAR_BASE_CARD), KIMI_LINEAR_BASE_CARD),
    _record("kimi-linear-48b-a3b-instruct", "Kimi-Linear-48B-A3B-Instruct", None, LITE,
            "Research hybrid linear-attention MoE (48B total, 3B active) at release (October 2025); "
            "instruction-tuned checkpoint.",
            date(2025, 10, 30), 1_000_000, TEXT, TEXT, OPEN, WEIGHTS,
            _weights(KIMI_LINEAR_INSTRUCT_CARD), KIMI_LINEAR_INSTRUCT_CARD),
    _record("kimi-k2-thinking", "Kimi K2 Thinking", "kimi-k2-thinking", FRONTIER,
            "Moonshot's most capable open thinking model at release (November 2025); "
            "kimi-k2-thinking-turbo is a faster serving of the same model, not a separate record.",
            date(2025, 11, 6), 256_000, TEXT, TEXT, OPEN, API_AND_WEIGHTS,
            not_reported_pricing(K2_THINKING_BLOG, "The launch post quotes no price. " + NO_ARCHIVED_PRICE),
            K2_THINKING_CARD),
)


def _s(model_id: str, benchmark_id: str, value: float, src, *setup: tuple[str, str]) -> BenchmarkScore:
    return BenchmarkScore(
        model_id=model_id, benchmark_id=benchmark_id, value=value,
        setup=tuple(SetupDetail(label=label, value=text) for label, text in setup), source=src,
    )


ALSO = "Also reported"
SCORES: tuple[BenchmarkScore, ...] = (
    # Moonlight (pretrained, 5.7T tokens): technical report Table 5
    _s("moonlight-16b-a3b", "mmlu", 70.0, MOONLIGHT_PAPER, ("Shots", "5-shot")),
    _s("moonlight-16b-a3b", "mmlu-pro", 42.4, MOONLIGHT_PAPER, ("Shots", "5-shot")),
    _s("moonlight-16b-a3b", "bbh", 65.2, MOONLIGHT_PAPER, ("Shots", "3-shot")),
    _s("moonlight-16b-a3b", "triviaqa", 66.3, MOONLIGHT_PAPER, ("Shots", "5-shot"), ("Split", "Full set")),
    _s("moonlight-16b-a3b", "humaneval", 48.1, MOONLIGHT_PAPER, ("Metric", "pass@1")),
    _s("moonlight-16b-a3b", "mbpp", 63.8, MOONLIGHT_PAPER, ("Metric", "pass@1")),
    _s("moonlight-16b-a3b", "gsm8k", 77.4, MOONLIGHT_PAPER, ("Shots", "4-shot")),
    _s("moonlight-16b-a3b", "math", 45.3, MOONLIGHT_PAPER, ("Shots", "Not stated in the report")),
    _s("moonlight-16b-a3b", "c-eval", 77.2, MOONLIGHT_PAPER, ("Shots", "5-shot")),
    _s("moonlight-16b-a3b", "cmmlu", 78.2, MOONLIGHT_PAPER, ("Shots", "5-shot")),
    # Kimi-VL-A3B-Instruct: model card full comparison table
    _s("kimi-vl-a3b-instruct", "mmmu", 57.0, KIMI_VL_INSTRUCT_CARD, ("Split", "Validation"), ("Metric", "Pass@1")),
    _s("kimi-vl-a3b-instruct", "mmbench", 83.1, KIMI_VL_INSTRUCT_CARD, ("Edition", "MMBench-EN-v1.1"), ("Metric", "Accuracy")),
    _s("kimi-vl-a3b-instruct", "ai2d", 84.9, KIMI_VL_INSTRUCT_CARD, ("Metric", "Accuracy")),
    _s("kimi-vl-a3b-instruct", "mathvista", 68.7, KIMI_VL_INSTRUCT_CARD, ("Metric", "Pass@1")),
    _s("kimi-vl-a3b-instruct", "video-mme", 67.8, KIMI_VL_INSTRUCT_CARD, ("Subtitles", "Without subtitles"),
       (ALSO, "72.6 (with subtitles)")),
    # Kimi-VL-A3B-Thinking: model card table
    _s("kimi-vl-a3b-thinking", "mathvista", 71.3, KIMI_VL_THINKING_CARD, ("Split", "mini"), ("Metric", "Pass@1")),
    _s("kimi-vl-a3b-thinking", "mmmu", 61.7, KIMI_VL_THINKING_CARD, ("Split", "Validation"), ("Metric", "Pass@1")),
    # Kimi-VL-A3B-Thinking-2506: model card tables
    _s("kimi-vl-a3b-thinking-2506", "mmbench", 84.4, KIMI_VL_2506_CARD, ("Edition", "MMBench-EN-v1.1"), ("Metric", "Accuracy")),
    _s("kimi-vl-a3b-thinking-2506", "mmmu", 64.0, KIMI_VL_2506_CARD, ("Split", "Validation"), ("Metric", "Pass@1")),
    _s("kimi-vl-a3b-thinking-2506", "mmmu-pro", 46.3, KIMI_VL_2506_CARD, ("Metric", "Pass@1")),
    _s("kimi-vl-a3b-thinking-2506", "mathvista", 80.1, KIMI_VL_2506_CARD, ("Split", "MathVista_MINI"), ("Metric", "Pass@1")),
    _s("kimi-vl-a3b-thinking-2506", "video-mme", 71.9, KIMI_VL_2506_CARD, ("Subtitles", "With subtitles")),
    _s("kimi-vl-a3b-thinking-2506", "mmlu", 82.0, KIMI_VL_2506_CARD, ("Setting", "Text results table; shots not stated")),
    _s("kimi-vl-a3b-thinking-2506", "mmlu-pro", 68.5, KIMI_VL_2506_CARD, ("Setting", "Text results table; shots not stated")),
    _s("kimi-vl-a3b-thinking-2506", "math", 91.8, KIMI_VL_2506_CARD, ("Setting", "Text results table; shots not stated")),
    _s("kimi-vl-a3b-thinking-2506", "gpqa-diamond", 42.3, KIMI_VL_2506_CARD, ("Setting", "Text results table; shots not stated")),
    # Kimi-Dev-72B: release post
    _s("kimi-dev-72b", "swe-bench-verified", 60.4, KIMI_DEV_BLOG,
       ("Setting", "Headline open-source result in the release post; harness not stated beside the number")),
    # Kimi K2 Base: model card base-model table
    _s("kimi-k2-base", "mmlu", 87.8, K2_BASE_CARD, ("Shots", "5-shot"), ("Metric", "EM")),
    _s("kimi-k2-base", "mmlu-pro", 69.2, K2_BASE_CARD, ("Shots", "5-shot"), ("Metric", "EM")),
    _s("kimi-k2-base", "mmlu-redux", 90.2, K2_BASE_CARD, ("Edition", "MMLU-Redux-2.0"), ("Shots", "5-shot")),
    _s("kimi-k2-base", "simpleqa", 35.3, K2_BASE_CARD, ("Shots", "5-shot"), ("Metric", "Correct")),
    _s("kimi-k2-base", "triviaqa", 85.1, K2_BASE_CARD, ("Shots", "5-shot"), ("Metric", "EM")),
    _s("kimi-k2-base", "gpqa-diamond", 48.1, K2_BASE_CARD, ("Shots", "5-shot"), ("Metric", "Avg@8")),
    _s("kimi-k2-base", "livecodebench", 26.3, K2_BASE_CARD, ("Version", "v6"), ("Shots", "1-shot")),
    _s("kimi-k2-base", "math", 70.2, K2_BASE_CARD, ("Shots", "4-shot"), ("Metric", "EM")),
    _s("kimi-k2-base", "gsm8k", 92.1, K2_BASE_CARD, ("Shots", "8-shot"), ("Metric", "EM")),
    _s("kimi-k2-base", "c-eval", 92.5, K2_BASE_CARD, ("Shots", "5-shot"), ("Metric", "EM")),
    # Kimi K2 Instruct: model card instruction-model table
    _s("kimi-k2-instruct", "livecodebench", 53.7, K2_INSTRUCT_CARD, ("Version", "v6 (Aug 24 - May 25)"), ("Metric", "Pass@1")),
    _s("kimi-k2-instruct", "swe-bench-verified", 51.8, K2_INSTRUCT_CARD,
       ("Setting", "Agentless coding, single patch without test"),
       (ALSO, "65.8 (agentic, single attempt); 71.6 (agentic, multiple attempts)")),
    _s("kimi-k2-instruct", "aider-polyglot", 60.0, K2_INSTRUCT_CARD, ("Metric", "Accuracy")),
    _s("kimi-k2-instruct", "aime-2024", 69.6, K2_INSTRUCT_CARD, ("Metric", "Avg@64")),
    _s("kimi-k2-instruct", "aime-2025", 49.5, K2_INSTRUCT_CARD, ("Metric", "Avg@64")),
    _s("kimi-k2-instruct", "math-500", 97.4, K2_INSTRUCT_CARD, ("Metric", "Accuracy")),
    _s("kimi-k2-instruct", "gpqa-diamond", 75.1, K2_INSTRUCT_CARD, ("Metric", "Avg@8")),
    _s("kimi-k2-instruct", "hle", 4.7, K2_INSTRUCT_CARD, ("Subset", "Text-only"), ("Mode", "Non-thinking (reflex-grade) model")),
    _s("kimi-k2-instruct", "mmlu", 89.5, K2_INSTRUCT_CARD, ("Metric", "EM")),
    _s("kimi-k2-instruct", "mmlu-redux", 92.7, K2_INSTRUCT_CARD, ("Metric", "EM")),
    _s("kimi-k2-instruct", "mmlu-pro", 81.1, K2_INSTRUCT_CARD, ("Metric", "EM")),
    _s("kimi-k2-instruct", "ifeval", 89.8, K2_INSTRUCT_CARD, ("Metric", "Prompt strict")),
    _s("kimi-k2-instruct", "simpleqa", 31.0, K2_INSTRUCT_CARD, ("Metric", "Correct")),
    # Kimi K2-Instruct-0905: model card table
    _s("kimi-k2-instruct-0905", "swe-bench-verified", 69.2, K2_0905_CARD,
       ("Harness", "In-house harness derived from SWE-agent"), ("Runs", "Mean of five full-test-set runs (± 0.63)")),
    # Kimi K2 Thinking: model card tables
    _s("kimi-k2-thinking", "hle", 23.9, K2_THINKING_CARD, ("Subset", "Text-only"), ("Tools", "No tools"),
       ("Budget", "96k thinking tokens")),
    _s("kimi-k2-thinking", "hle-tools", 44.9, K2_THINKING_CARD, ("Subset", "Text-only"),
       ("Tools", "Search, code interpreter, web browsing"), (ALSO, "51.0 (heavy mode)")),
    _s("kimi-k2-thinking", "aime-2025", 94.5, K2_THINKING_CARD, ("Tools", "No tools"), ("Metric", "Avg@32"),
       (ALSO, "99.1 (with Python, avg@16); 100.0 (heavy mode)")),
    _s("kimi-k2-thinking", "mmlu-pro", 84.6, K2_THINKING_CARD, ("Tools", "No tools")),
    _s("kimi-k2-thinking", "mmlu-redux", 94.4, K2_THINKING_CARD, ("Tools", "No tools")),
    _s("kimi-k2-thinking", "browsecomp", 60.2, K2_THINKING_CARD, ("Tools", "Search, code interpreter, web browsing")),
    _s("kimi-k2-thinking", "swe-bench-verified", 71.3, K2_THINKING_CARD,
       ("Harness", "In-house harness derived from SWE-agent"), ("Runs", "Average of 5 runs")),
    _s("kimi-k2-thinking", "livecodebench", 83.1, K2_THINKING_CARD, ("Version", "v6"), ("Tools", "No tools"),
       ("Budget", "128k thinking tokens")),
    # Kimi K2.5 (archived catalog model): legacy benchmarks from its model card
    _s("kimi-k2-5", "aime-2025", 96.1, K25_CARD, ("Mode", "Thinking"), ("Metric", "Avg@32"),
       ("Budget", "96k completion tokens")),
    _s("kimi-k2-5", "mmlu-pro", 87.1, K25_CARD, ("Mode", "Thinking")),
    _s("kimi-k2-5", "mathvista", 90.1, K25_CARD, ("Split", "mini"), ("Mode", "Thinking"), ("Runs", "Avg@3")),
    _s("kimi-k2-5", "video-mme", 87.4, K25_CARD, ("Mode", "Thinking"), ("Runs", "Avg@3")),
    _s("kimi-k2-5", "livecodebench", 85.0, K25_CARD, ("Version", "v6"), ("Mode", "Thinking"),
       ("Runs", "Average of 5 runs")),
)

BENCHMARKS = ()
