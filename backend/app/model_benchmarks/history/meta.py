"""Meta model history since 2022-11-30 (stage module; see history/__init__.py).

Covers LLaMA 1, Llama 2, Code Llama, Llama 3 / 3.1 / 3.2 / 3.3, the Llama 4 pre-trained checkpoints,
Meta FAIR open-weight language models (OPT-IML, Chameleon, LLM Compiler, MobileLLM, Perception LM, BLT, CWM,
MobileLLM-R1 / R1.5 / R2) and the Muse models absent from the catalog (Muse Spark 1.1 / 1.2, Muse Glimmer,
Muse Spark Open). Llama Guard, Prompt Guard, quantized/reformatted repos, speculative-decoding drafters and
image, speech and segmentation models are not records. Legacy scores for the archived catalog models
llama-3-2-3b-instruct, llama-4-scout and llama-4-maverick are in SCORES.
"""

from datetime import date

from app.model_benchmarks.builders import not_applicable_pricing, reported_pricing, source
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

T = (Modality.TEXT,)
TI = (Modality.TEXT, Modality.IMAGE)
TIV = (Modality.TEXT, Modality.IMAGE, Modality.VIDEO)
TIAV = (Modality.TEXT, Modality.IMAGE, Modality.AUDIO, Modality.VIDEO)
TIVAP = (Modality.TEXT, Modality.IMAGE, Modality.VIDEO, Modality.AUDIO, Modality.PDF)
FRONTIER = ModelTier.FRONTIER
MID = ModelTier.MID_RANGE
LITE = ModelTier.LITE


def _src(title: str, url: str, published_at: date | None) -> SourceReference:
    return source(title, "Meta", "meta", url, published_at, verified_at=STAGE_DATE)


# --- Sources (all fetched 2026-12-06). Announcement sources not cited below are the release-date --------
# --- provenance for records whose specification source is a model card. -------------------------------
LLAMA1_BLOG = _src(
    "Introducing LLaMA: A foundational, 65-billion-parameter large language model",
    "https://ai.meta.com/blog/large-language-model-llama-meta-ai/",
    date(2023, 2, 24),
)
LLAMA1_PAPER = _src(
    "LLaMA: Open and Efficient Foundation Language Models (arXiv:2302.13971)",
    "https://arxiv.org/abs/2302.13971",
    date(2023, 2, 27),
)
LLAMA2_NEWS = _src(
    "Meta and Microsoft Introduce the Next Generation of Llama",
    "https://about.fb.com/news/2023/07/llama-2/",
    date(2023, 7, 18),
)
LLAMA2_PAPER = _src(
    "Llama 2: Open Foundation and Fine-Tuned Chat Models (arXiv:2307.09288)",
    "https://arxiv.org/abs/2307.09288",
    date(2023, 7, 18),
)
LLAMA2_CARD = _src("Llama 2 model card", "https://github.com/meta-llama/llama/blob/main/MODEL_CARD.md", None)
CODE_LLAMA_BLOG = _src(
    "Introducing Code Llama, a state-of-the-art large language model for coding",
    "https://ai.meta.com/blog/code-llama-large-language-model-coding/",
    date(2023, 8, 24),
)
CODE_LLAMA_PAPER = _src(
    "Code Llama: Open Foundation Models for Code (arXiv:2308.12950)",
    "https://arxiv.org/abs/2308.12950",
    date(2023, 8, 24),
)
CODE_LLAMA_CARD = _src(
    "Code Llama model card", "https://github.com/meta-llama/codellama/blob/main/MODEL_CARD.md", None
)
CODE_LLAMA_70B_INSTRUCT_HF = _src(
    "meta-llama/CodeLlama-70b-Instruct-hf model card",
    "https://huggingface.co/meta-llama/CodeLlama-70b-Instruct-hf",
    None,
)
CODE_LLAMA_70B_PYTHON_HF = _src(
    "meta-llama/CodeLlama-70b-Python-hf model card",
    "https://huggingface.co/meta-llama/CodeLlama-70b-Python-hf",
    None,
)
LLAMA3_BLOG = _src(
    "Introducing Meta Llama 3: The most capable openly available LLM to date",
    "https://ai.meta.com/blog/meta-llama-3/",
    date(2024, 4, 18),
)
LLAMA3_CARD = _src(
    "Meta Llama 3 model card", "https://github.com/meta-llama/llama3/blob/main/MODEL_CARD.md", date(2024, 4, 18)
)
LLAMA31_BLOG = _src(
    "Introducing Llama 3.1: Our most capable models to date",
    "https://ai.meta.com/blog/meta-llama-3-1/",
    date(2024, 7, 23),
)
LLAMA31_CARD = _src(
    "Llama 3.1 model card",
    "https://github.com/meta-llama/llama-models/blob/main/models/llama3_1/MODEL_CARD.md",
    date(2024, 7, 23),
)
LLAMA32_BLOG = _src(
    "Llama 3.2: Revolutionizing edge AI and vision with open, customizable models",
    "https://ai.meta.com/blog/llama-3-2-connect-2024-vision-edge-mobile-devices/",
    date(2024, 9, 25),
)
LLAMA32_CARD = _src(
    "Llama 3.2 model card",
    "https://github.com/meta-llama/llama-models/blob/main/models/llama3_2/MODEL_CARD.md",
    None,
)
LLAMA32_VISION_CARD = _src(
    "Llama 3.2-Vision model card",
    "https://github.com/meta-llama/llama-models/blob/main/models/llama3_2/MODEL_CARD_VISION.md",
    date(2024, 9, 25),
)
LLAMA33_CARD = _src(
    "Llama 3.3 model card",
    "https://github.com/meta-llama/llama-models/blob/main/models/llama3_3/MODEL_CARD.md",
    date(2024, 12, 6),
)
LLAMA4_CARD = _src(
    "Llama 4 model card",
    "https://github.com/meta-llama/llama-models/blob/main/models/llama4/MODEL_CARD.md",
    date(2025, 4, 5),
)
OPT_IML_PAPER = _src(
    "OPT-IML: Scaling Language Model Instruction Meta Learning through the Lens of Generalization (arXiv:2212.12017)",
    "https://arxiv.org/abs/2212.12017",
    date(2022, 12, 22),
)
OPT_IML_HF = _src("facebook/opt-iml-30b model card", "https://huggingface.co/facebook/opt-iml-30b", None)
FAIR_JUNE_2024 = _src(
    "Sharing new research, models, and datasets from Meta FAIR",
    "https://ai.meta.com/blog/meta-fair-research-new-releases/",
    date(2024, 6, 18),
)
CHAMELEON_PAPER = _src(
    "Chameleon: Mixed-Modal Early-Fusion Foundation Models (arXiv:2405.09818v1)",
    "https://arxiv.org/html/2405.09818v1",
    date(2024, 5, 16),
)
LLM_COMPILER_PAPER = _src(
    "Meta Large Language Model Compiler: Foundation Models of Compiler Optimization (arXiv:2407.02524)",
    "https://arxiv.org/abs/2407.02524",
    date(2024, 6, 27),
)
LLM_COMPILER_HF = _src(
    "facebook/llm-compiler-13b model card", "https://huggingface.co/facebook/llm-compiler-13b", None,
)
MOBILELLM_GH = _src(
    "MobileLLM repository README", "https://github.com/facebookresearch/MobileLLM", date(2024, 10, 30)
)
MOBILELLM_HF = _src("facebook/MobileLLM-125M model card", "https://huggingface.co/facebook/MobileLLM-125M", None)
FAIR_APRIL_2025 = _src(
    "Advancing AI systems through progress in perception, localization, and reasoning",
    "https://ai.meta.com/blog/meta-fair-updates-perception-localization-reasoning/",
    date(2025, 4, 17),
)
CWM_PUB = _src(
    "CWM: An Open-Weights LLM for Research on Code Generation with World Models",
    "https://ai.meta.com/research/publications/cwm-an-open-weights-llm-for-research-on-code-generation-with-world-models/",
    date(2025, 9, 24),
)
CWM_HF = _src("facebook/cwm-sft model card", "https://huggingface.co/facebook/cwm-sft", None)
MOBILELLM_R1_HF = _src(
    "facebook/MobileLLM-R1-950M model card", "https://huggingface.co/facebook/MobileLLM-R1-950M", date(2025, 9, 12)
)
MOBILELLM_R15_HF = _src(
    "facebook/MobileLLM-R1.5-950M model card", "https://huggingface.co/facebook/MobileLLM-R1.5-950M", date(2025, 11, 24)
)
MOBILELLM_R2_HF = _src(
    "facebook/MobileLLM-R2-2.5B model card", "https://huggingface.co/facebook/MobileLLM-R2-2.5B", date(2026, 11, 30)
)
MUSE_SPARK_11_BLOG = _src(
    "Introducing Muse Spark 1.1", "https://ai.meta.com/blog/introducing-muse-spark-meta-model-api/", date(2026, 7, 9)
)
MUSE_SPARK_11_PAGE = _src("Muse Spark 1.1", "https://dev.meta.ai/models/muse-spark-1-1", None)
MUSE_SPARK_DOCS = _src("Muse Spark (Meta Model API docs)", "https://dev.meta.ai/docs/muse-spark", None)
MODEL_API_PRICING_2026_08 = _src(
    "Meta Model API pricing and rate limits (archived 2026-08-04)",
    "https://web.archive.org/web/20260804014526/https://dev.meta.ai/docs/pricing-rate-limits",
    None,
)
MUSE_SPARK_12_BLOG = _src(
    "Introducing Muse Code and Muse Spark 1.2",
    "https://research.meta.ai/blog/introducing-muse-code-and-muse-spark-1-2",
    date(2026, 8, 5),
)
MUSE_SPARK_12_PAGE_2026_10 = _src(
    "Muse Spark 1.2 (archived 2026-10-09)",
    "https://web.archive.org/web/20261009092553/https://dev.meta.ai/models/muse-spark-1-2",
    None,
)
MUSE_GLIMMER_BLOG = _src(
    "Introducing Muse Glimmer: An Open Agentic Model That Runs on Your Device",
    "https://research.meta.ai/blog/introducing-muse-glimmer-open-agentic-model",
    date(2026, 8, 10),
)
MUSE_GLIMMER_HF = _src(
    "meta-models/Muse-Glimmer-30B model card", "https://huggingface.co/meta-models/Muse-Glimmer-30B", None
)
MUSE_SPARK_OPEN_BLOG = _src(
    "Introducing Muse Spark Open, The Most Capable US Open-Weight Model to Date",
    "https://research.meta.ai/blog/muse-spark-open",
    date(2026, 10, 15),
)
MUSE_SPARK_OPEN_HF = _src(
    "meta-models/Muse-Spark-Open-816B-A42B model card",
    "https://huggingface.co/meta-models/Muse-Spark-Open-816B-A42B",
    date(2026, 10, 15),
)

WEIGHTS_NOTE = "Meta supplies official weights; no direct Meta token price applies."


def _w(
    model_id: str,
    name: str,
    tier: ModelTier,
    reason: str,
    released: date,
    context: int | None,
    spec: SourceReference,
    inputs: tuple[Modality, ...] = T,
    outputs: tuple[Modality, ...] = T,
) -> ModelRecord:
    """An official-weights release (no Meta token price)."""
    return ModelRecord(
        id=model_id,
        display_name=name,
        provider_id="meta",
        tier=tier,
        tier_reason=reason,
        release_date=released,
        context_window_tokens=context,
        input_modalities=inputs,
        output_modalities=outputs,
        weights_status=WeightsStatus.OPEN_WEIGHT,
        availability=Availability.OFFICIAL_WEIGHTS,
        pricing=not_applicable_pricing(spec, WEIGHTS_NOTE),
        specification_source=spec,
        verified_at=STAGE_DATE,
        archived_at=STAGE_DATE,
    )


L1 = date(2023, 2, 24)
L1_LICENCE = "released under a noncommercial research licence, access granted case by case on request"
L2 = date(2023, 7, 18)
CL = date(2023, 8, 24)
CL70 = date(2024, 1, 29)
CL_CTX = "fine-tuned with up to 16K tokens and supports up to 100K tokens at inference time"
L3 = date(2024, 4, 18)
L31 = date(2024, 7, 23)
L32 = date(2024, 9, 25)
L4 = date(2025, 4, 5)

MODELS: tuple[ModelRecord, ...] = (
    # LLaMA 1: context 2,048 tokens per the Llama 2 paper ("from 2048 tokens to 4096 tokens").
    _w("llama-7b", "LLaMA 7B", LITE, f"Smallest LLaMA at release (February 2023); {L1_LICENCE}.", L1, 2048, LLAMA1_BLOG),
    _w("llama-13b", "LLaMA 13B", MID, f"Mid-size LLaMA at release (February 2023); {L1_LICENCE}.", L1, 2048, LLAMA1_BLOG),
    _w("llama-33b", "LLaMA 33B", MID, f"Second-largest LLaMA at release (February 2023); {L1_LICENCE}.", L1, 2048, LLAMA1_BLOG),
    _w("llama-65b", "LLaMA 65B", FRONTIER, f"Meta's flagship LLaMA at release (February 2023); {L1_LICENCE}.", L1, 2048, LLAMA1_BLOG),
    # Llama 2: 4k context (model card), base and Llama-2-Chat each released.
    _w("llama-2-7b", "Llama 2 7B", LITE, "Smallest Llama 2 pretrained model at release (July 2023).", L2, 4096, LLAMA2_CARD),
    _w("llama-2-7b-chat", "Llama 2 7B Chat", LITE, "Smallest Llama-2-Chat model at release (July 2023).", L2, 4096, LLAMA2_CARD),
    _w("llama-2-13b", "Llama 2 13B", MID, "Mid-size Llama 2 pretrained model at release (July 2023).", L2, 4096, LLAMA2_CARD),
    _w("llama-2-13b-chat", "Llama 2 13B Chat", MID, "Mid-size Llama-2-Chat model at release (July 2023).", L2, 4096, LLAMA2_CARD),
    _w("llama-2-70b", "Llama 2 70B", FRONTIER, "Meta's largest Llama 2 pretrained model at release (July 2023).", L2, 4096, LLAMA2_CARD),
    _w("llama-2-70b-chat", "Llama 2 70B Chat", FRONTIER, "Meta's flagship Llama-2-Chat model at release (July 2023).", L2, 4096, LLAMA2_CARD),
    # Code Llama: 7B/13B/34B on 2023-08-24, 70B on 2024-01-29 (blog update).
    _w("code-llama-7b", "Code Llama 7B", LITE, f"Smallest Code Llama at release (August 2023); {CL_CTX}.", CL, 100_000, CODE_LLAMA_CARD),
    _w("code-llama-7b-python", "Code Llama - Python 7B", LITE, f"Smallest Python-specialised Code Llama at release (August 2023); {CL_CTX}.", CL, 100_000, CODE_LLAMA_CARD),
    _w("code-llama-7b-instruct", "Code Llama - Instruct 7B", LITE, f"Smallest instruction-tuned Code Llama at release (August 2023); {CL_CTX}.", CL, 100_000, CODE_LLAMA_CARD),
    _w("code-llama-13b", "Code Llama 13B", MID, f"Mid-size Code Llama at release (August 2023); {CL_CTX}.", CL, 100_000, CODE_LLAMA_CARD),
    _w("code-llama-13b-python", "Code Llama - Python 13B", MID, f"Mid-size Python-specialised Code Llama at release (August 2023); {CL_CTX}.", CL, 100_000, CODE_LLAMA_CARD),
    _w("code-llama-13b-instruct", "Code Llama - Instruct 13B", MID, f"Mid-size instruction-tuned Code Llama at release (August 2023); {CL_CTX}.", CL, 100_000, CODE_LLAMA_CARD),
    _w("code-llama-34b", "Code Llama 34B", MID, f"Largest Code Llama at release (August 2023), a coding specialist below Llama 2 70B; {CL_CTX}.", CL, 100_000, CODE_LLAMA_CARD),
    _w("code-llama-34b-python", "Code Llama - Python 34B", MID, f"Largest Python-specialised Code Llama at release (August 2023); {CL_CTX}.", CL, 100_000, CODE_LLAMA_CARD),
    _w("code-llama-34b-instruct", "Code Llama - Instruct 34B", MID, f"Largest instruction-tuned Code Llama at release (August 2023); {CL_CTX}.", CL, 100_000, CODE_LLAMA_CARD),
    _w("code-llama-70b", "Code Llama 70B", FRONTIER, f"Meta's largest and best-performing Code Llama at release (January 2024); {CL_CTX}.", CL70, 100_000, CODE_LLAMA_CARD),
    _w(
        "code-llama-70b-python", "Code Llama - Python 70B", FRONTIER,
        "Largest Python-specialised Code Llama at release (January 2024); its card says it was fine-tuned with up to "
        "16k tokens and does not support the 100k long context.",
        CL70, 16_000, CODE_LLAMA_70B_PYTHON_HF,
    ),
    _w(
        "code-llama-70b-instruct", "Code Llama - Instruct 70B", FRONTIER,
        "Largest instruction-tuned Code Llama at release (January 2024); its card says it was fine-tuned with up to "
        "16k tokens and does not support the 100k long context.",
        CL70, 16_000, CODE_LLAMA_70B_INSTRUCT_HF,
    ),
    # Llama 3: trained on sequences of 8,192 tokens (model card).
    _w("llama-3-8b", "Llama 3 8B", LITE, "Smaller of the two Llama 3 pretrained models at release (April 2024).", L3, 8192, LLAMA3_CARD),
    _w("llama-3-8b-instruct", "Llama 3 8B Instruct", LITE, "Smaller of the two Llama 3 instruction-tuned models at release (April 2024).", L3, 8192, LLAMA3_CARD),
    _w("llama-3-70b", "Llama 3 70B", FRONTIER, "Meta's largest Llama 3 pretrained model at release (April 2024).", L3, 8192, LLAMA3_CARD),
    _w("llama-3-70b-instruct", "Llama 3 70B Instruct", FRONTIER, "Meta's flagship Llama 3 instruction-tuned model at release (April 2024).", L3, 8192, LLAMA3_CARD),
    # Llama 3.1: 128k context (model card).
    _w("llama-3-1-8b", "Llama 3.1 8B", LITE, "Smallest Llama 3.1 pretrained model at release (July 2024).", L31, 128_000, LLAMA31_CARD),
    _w("llama-3-1-8b-instruct", "Llama 3.1 8B Instruct", LITE, "Smallest Llama 3.1 instruction-tuned model at release (July 2024).", L31, 128_000, LLAMA31_CARD),
    _w("llama-3-1-70b", "Llama 3.1 70B", MID, "Mid-size Llama 3.1 pretrained model at release (July 2024), below 405B.", L31, 128_000, LLAMA31_CARD),
    _w("llama-3-1-70b-instruct", "Llama 3.1 70B Instruct", MID, "Mid-size Llama 3.1 instruction-tuned model at release (July 2024), below 405B.", L31, 128_000, LLAMA31_CARD),
    _w("llama-3-1-405b", "Llama 3.1 405B", FRONTIER, "Meta's largest pretrained model at release (July 2024); the FP8 repo is a quantized copy, not a record.", L31, 128_000, LLAMA31_CARD),
    _w("llama-3-1-405b-instruct", "Llama 3.1 405B Instruct", FRONTIER, "Meta's flagship instruction-tuned model at release (July 2024); the FP8 repo is a quantized copy, not a record.", L31, 128_000, LLAMA31_CARD),
    # Llama 3.2: 1B/3B text 128k, 11B/90B Vision 128k; released 2024-09-25 (blog).
    _w("llama-3-2-1b", "Llama 3.2 1B", LITE, "Smallest lightweight Llama 3.2 pretrained model for edge devices at release (September 2024).", L32, 128_000, LLAMA32_CARD),
    _w("llama-3-2-1b-instruct", "Llama 3.2 1B Instruct", LITE, "Smallest lightweight Llama 3.2 instruction model for edge devices at release (September 2024).", L32, 128_000, LLAMA32_CARD),
    _w("llama-3-2-3b", "Llama 3.2 3B", LITE, "Lightweight Llama 3.2 pretrained model for edge devices at release (September 2024).", L32, 128_000, LLAMA32_CARD),
    _w("llama-3-2-11b-vision", "Llama 3.2 11B Vision", LITE, "Smaller Llama 3.2 vision pretrained model at release (September 2024), well below 405B.", L32, 128_000, LLAMA32_VISION_CARD, TI),
    _w("llama-3-2-11b-vision-instruct", "Llama 3.2 11B Vision Instruct", LITE, "Smaller Llama 3.2 vision instruction model at release (September 2024), well below 405B.", L32, 128_000, LLAMA32_VISION_CARD, TI),
    _w("llama-3-2-90b-vision", "Llama 3.2 90B Vision", MID, "Larger Llama 3.2 vision pretrained model at release (September 2024), below Llama 3.1 405B.", L32, 128_000, LLAMA32_VISION_CARD, TI),
    _w("llama-3-2-90b-vision-instruct", "Llama 3.2 90B Vision Instruct", MID, "Larger Llama 3.2 vision instruction model at release (September 2024), below Llama 3.1 405B.", L32, 128_000, LLAMA32_VISION_CARD, TI),
    _w(
        "llama-3-3-70b-instruct", "Llama 3.3 70B Instruct", MID,
        "70B text model at release (December 2024) while Llama 3.1 405B remained Meta's largest model.",
        date(2024, 12, 6), 128_000, LLAMA33_CARD,
    ),
    # Llama 4 pre-trained checkpoints (the instruct models are catalog records llama-4-scout / llama-4-maverick).
    _w(
        "llama-4-scout-17b-16e", "Llama 4 Scout 17B-16E (pre-trained)", MID,
        "Pre-trained base of the efficient Llama 4 model at release (April 2025); repo meta-llama/Llama-4-Scout-17B-16E.",
        L4, 10_000_000, LLAMA4_CARD, TI,
    ),
    _w(
        "llama-4-maverick-17b-128e", "Llama 4 Maverick 17B-128E (pre-trained)", FRONTIER,
        "Pre-trained base of Meta's larger Llama 4 model at release (April 2025); repo "
        "meta-llama/Llama-4-Maverick-17B-128E.",
        L4, 1_000_000, LLAMA4_CARD, TI,
    ),
    # Meta FAIR: OPT-IML (inputs are sequences of 2048 tokens per the card). The 1.3B repos are left out: no
    # first-party page gives their release date (the paper releases only the 30B and 175B scales).
    _w("opt-iml-30b", "OPT-IML 30B", MID, "Mid-size instruction-tuned OPT at release (December 2022), below OPT-175B.", date(2022, 12, 22), 2048, OPT_IML_HF),
    _w("opt-iml-max-30b", "OPT-IML-Max 30B", MID, "Mid-size OPT-IML-Max (trained on all ~2000 tasks) at release (December 2022).", date(2022, 12, 22), 2048, OPT_IML_HF),
    # Chameleon: released weights take mixed text-image input and produce text only; 4k context (paper Table 1).
    _w(
        "chameleon-7b", "Meta Chameleon 7B", LITE,
        "Smaller FAIR mixed-modal research model at release (June 2024), research-only licence.",
        date(2024, 6, 18), 4000, FAIR_JUNE_2024, TI,
    ),
    _w(
        "chameleon-30b", "Meta Chameleon 30B", MID,
        "Larger FAIR mixed-modal research model at release (June 2024; called 34B in the paper and blog), "
        "research-only licence.",
        date(2024, 6, 18), 4000, FAIR_JUNE_2024, TI,
    ),
    # LLM Compiler: trained with a context window of 16,000 tokens (card).
    _w("llm-compiler-7b", "Meta LLM Compiler 7B", LITE, "Smaller compiler-optimisation model built on Code Llama at release (June 2024).", date(2024, 6, 27), 16_000, LLM_COMPILER_HF),
    _w("llm-compiler-7b-ftd", "Meta LLM Compiler FTD 7B", LITE, "Smaller LLM Compiler fine-tuned for code size and disassembly at release (June 2024).", date(2024, 6, 27), 16_000, LLM_COMPILER_HF),
    _w("llm-compiler-13b", "Meta LLM Compiler 13B", MID, "Larger compiler-optimisation model built on Code Llama at release (June 2024).", date(2024, 6, 27), 16_000, LLM_COMPILER_HF),
    _w("llm-compiler-13b-ftd", "Meta LLM Compiler FTD 13B", MID, "Larger LLM Compiler fine-tuned for code size and disassembly at release (June 2024).", date(2024, 6, 27), 16_000, LLM_COMPILER_HF),
    # MobileLLM (2k context per card; released on Hugging Face 2024-10-30 per the repository README).
    _w("mobilellm-125m", "MobileLLM-125M", LITE, "Sub-billion on-device research model at release (October 2024; on Hugging Face since 2024-10-30 per the repository README).", date(2024, 10, 30), 2000, MOBILELLM_HF),
    _w("mobilellm-350m", "MobileLLM-350M", LITE, "Sub-billion on-device research model at release (October 2024; on Hugging Face since 2024-10-30 per the repository README).", date(2024, 10, 30), 2000, MOBILELLM_HF),
    _w("mobilellm-600m", "MobileLLM-600M", LITE, "Sub-billion on-device research model at release (October 2024; on Hugging Face since 2024-10-30 per the repository README).", date(2024, 10, 30), 2000, MOBILELLM_HF),
    _w("mobilellm-1b", "MobileLLM-1B", LITE, "On-device research model at release (October 2024; on Hugging Face since 2024-10-30 per the repository README).", date(2024, 10, 30), 2000, MOBILELLM_HF),
    # Perception LM and BLT (FAIR, 2025-04-17). No context window is stated; BLT works on bytes, not tokens.
    _w("perception-lm-1b", "Perception LM 1B", LITE, "Smallest FAIR image and video understanding research model at release (April 2025).", date(2025, 4, 17), None, FAIR_APRIL_2025, TIV),
    _w("perception-lm-3b", "Perception LM 3B", LITE, "FAIR image and video understanding research model at release (April 2025).", date(2025, 4, 17), None, FAIR_APRIL_2025, TIV),
    _w("perception-lm-8b", "Perception LM 8B", LITE, "Largest FAIR Perception LM at release (April 2025), small next to Llama 4.", date(2025, 4, 17), None, FAIR_APRIL_2025, TIV),
    _w("blt-1b", "BLT 1B", LITE, "Smaller Byte Latent Transformer research checkpoint at release (April 2025).", date(2025, 4, 17), None, FAIR_APRIL_2025),
    _w("blt-7b", "BLT 7B", LITE, "Byte Latent Transformer research checkpoint at release (April 2025; the blog calls it the 8B model).", date(2025, 4, 17), None, FAIR_APRIL_2025),
    # CWM (mid-trained at 131,072 tokens per the card); noncommercial research licence.
    _w("cwm", "CWM", MID, "FAIR 32B open-weights coding research model, post-trained with RL, at release (September 2025), below Llama 4 Maverick.", date(2025, 9, 24), 131_072, CWM_HF),
    _w("cwm-sft", "CWM SFT", MID, "Supervised fine-tuned CWM checkpoint at release (September 2025).", date(2025, 9, 24), 131_072, CWM_HF),
    _w("cwm-pretrain", "CWM Pretrain", MID, "Mid-trained base CWM checkpoint at release (September 2025).", date(2025, 9, 24), 131_072, CWM_HF),
    # MobileLLM-R1 (base 4k, final 32k context per card).
    _w("mobilellm-r1-140m-base", "MobileLLM-R1-140M-base", LITE, "Sub-billion reasoning base model at release (September 2025).", date(2025, 9, 12), 4000, MOBILELLM_R1_HF),
    _w("mobilellm-r1-360m-base", "MobileLLM-R1-360M-base", LITE, "Sub-billion reasoning base model at release (September 2025).", date(2025, 9, 12), 4000, MOBILELLM_R1_HF),
    _w("mobilellm-r1-950m-base", "MobileLLM-R1-950M-base", LITE, "Sub-billion reasoning base model at release (September 2025).", date(2025, 9, 12), 4000, MOBILELLM_R1_HF),
    _w("mobilellm-r1-140m", "MobileLLM-R1-140M", LITE, "Sub-billion math and code reasoning model at release (September 2025).", date(2025, 9, 12), 32_000, MOBILELLM_R1_HF),
    _w("mobilellm-r1-360m", "MobileLLM-R1-360M", LITE, "Sub-billion math and code reasoning model at release (September 2025).", date(2025, 9, 12), 32_000, MOBILELLM_R1_HF),
    _w("mobilellm-r1-950m", "MobileLLM-R1-950M", LITE, "Sub-billion math and code reasoning model at release (September 2025).", date(2025, 9, 12), 32_000, MOBILELLM_R1_HF),
    _w("mobilellm-r1-5-140m", "MobileLLM-R1.5-140M", LITE, "Sub-billion reasoning model with on-policy distillation at release (November 2025).", date(2025, 11, 24), 32_000, MOBILELLM_R15_HF),
    _w("mobilellm-r1-5-360m", "MobileLLM-R1.5-360M", LITE, "Sub-billion reasoning model with on-policy distillation at release (November 2025).", date(2025, 11, 24), 32_000, MOBILELLM_R15_HF),
    _w("mobilellm-r1-5-950m", "MobileLLM-R1.5-950M", LITE, "Sub-billion reasoning model with on-policy distillation at release (November 2025).", date(2025, 11, 24), 32_000, MOBILELLM_R15_HF),
    _w("mobilellm-r2-2-5b-base", "MobileLLM-R2-2.5B-base", LITE, "2.5B on-device base model at release (November 2026).", date(2026, 11, 30), 16_000, MOBILELLM_R2_HF),
    _w("mobilellm-r2-2-5b", "MobileLLM-R2-2.5B", LITE, "2.5B on-device reasoning and agentic model at release (November 2026).", date(2026, 11, 30), 32_000, MOBILELLM_R2_HF),
    # Muse (Meta Superintelligence Labs).
    ModelRecord(
        id="muse-spark-1-1",
        display_name="Muse Spark 1.1",
        api_model_id="muse-spark-1.1",
        provider_id="meta",
        tier=FRONTIER,
        tier_reason="Meta's flagship and only Meta Model API model at release (July 2026), the original public Muse Spark version.",
        release_date=date(2026, 7, 9),
        context_window_tokens=1_048_576,
        input_modalities=TIVAP,
        output_modalities=T,
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=reported_pricing(
            MODEL_API_PRICING_2026_08, 1.25, 0.15, 4.25,
            "Meta Model API launch price per 1 million tokens (archived 2026-08-04, when Muse Spark 1.1 was the only "
            "Model API model); unchanged on the 2026-12-06 pricing page",
        ),
        specification_source=MUSE_SPARK_DOCS,
        verified_at=STAGE_DATE,
        archived_at=STAGE_DATE,
    ),
    ModelRecord(
        id="muse-spark-1-2",
        display_name="Muse Spark 1.2",
        api_model_id="muse-spark-1.2",
        provider_id="meta",
        tier=FRONTIER,
        tier_reason="Meta's flagship coding-focused Model API model at release (August 2026), before Muse Wonder; "
        "muse-spark-1.2-contributor is its discounted Contributor-mode id.",
        release_date=date(2026, 8, 5),
        context_window_tokens=1_048_576,
        input_modalities=TIVAP,
        output_modalities=T,
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=reported_pricing(
            MUSE_SPARK_12_PAGE_2026_10, 1.25, 0.15, 4.25,
            "Standard-mode muse-spark-1.2 price per 1 million tokens from the earliest readable archived page "
            "(2026-10-09; the 2026-08-06 pricing snapshot renders no prices); Contributor mode "
            "muse-spark-1.2-contributor is $0.10 input, $0.002 cached input, $0.20 output",
        ),
        specification_source=MUSE_SPARK_DOCS,
        verified_at=STAGE_DATE,
        archived_at=STAGE_DATE,
    ),
    _w(
        "muse-glimmer-30b", "Muse Glimmer 30B", LITE,
        "Meta's small local-agent model at release (August 2026), distilled from Muse Spark, Apache 2.0; the "
        "-assistant repo is a DFlash drafter, not a record.",
        date(2026, 8, 10), 131_072, MUSE_GLIMMER_HF, TI,
    ),
    _w(
        "muse-spark-open", "Muse Spark Open", MID,
        "Open-weight release of Muse Spark at release (October 2026), below the Muse Wonder flagship; repo "
        "meta-models/Muse-Spark-Open-816B-A42B (the NVFP4 repo is a quantized copy).",
        date(2026, 10, 15), 1_000_000, MUSE_SPARK_OPEN_HF, TIAV,
    ),
)


def _s(model_id: str, benchmark_id: str, value: float, src: SourceReference, *setup: tuple[str, str]) -> BenchmarkScore:
    return BenchmarkScore(
        model_id=model_id,
        benchmark_id=benchmark_id,
        value=value,
        setup=tuple(SetupDetail(label=label, value=detail) for label, detail in setup),
        source=src,
    )


def _rows(
    src: SourceReference, models: tuple[str, ...], rows: tuple[tuple[str, tuple[float | None, ...], tuple[tuple[str, str], ...]], ...]
) -> tuple[BenchmarkScore, ...]:
    """Expand one results table: each row is (benchmark id, values per model, setup); None = not reported."""
    return tuple(
        _s(model, bench, value, src, *setup)
        for bench, values, setup in rows
        for model, value in zip(models, values, strict=True)
        if value is not None
    )


SHOT0 = ("Shots", "0-shot")
SHOT5 = ("Shots", "5-shot")
NQ_ALSO = {
    "llama-7b": "18.7 (1-shot), 22.0 (5-shot), 26.1 (64-shot)",
    "llama-13b": "23.4 (1-shot), 28.1 (5-shot), 31.9 (64-shot)",
    "llama-33b": "28.3 (1-shot), 32.9 (5-shot), 36.0 (64-shot)",
    "llama-65b": "31.0 (1-shot), 35.0 (5-shot), 39.9 (64-shot)",
}
TQA_ALSO = {
    "llama-7b": "53.4 (1-shot), 56.3 (5-shot), 57.6 (64-shot)",
    "llama-13b": "60.5 (1-shot), 63.1 (5-shot), 64.0 (64-shot)",
    "llama-33b": "67.9 (1-shot), 69.9 (5-shot), 70.4 (64-shot)",
    "llama-65b": "71.6 (1-shot), 72.6 (5-shot), 73.0 (64-shot)",
}
MAJ = {
    "llama-7b": ("6.9", "18.1"), "llama-13b": ("8.8", "29.3"), "llama-33b": ("15.2", "53.1"), "llama-65b": ("20.5", "69.7"),
}
PASS_K = {
    "llama-7b": ("36.5", "56.2"), "llama-13b": ("52.5", "64.0"), "llama-33b": ("70.7", "73.4"), "llama-65b": ("79.3", "76.8"),
}
L1_IDS = ("llama-7b", "llama-13b", "llama-33b", "llama-65b")
L1_TABLE = {
    # benchmark: values for 7B, 13B, 33B, 65B (LLaMA paper Tables 3-9)
    "boolq": (76.5, 78.1, 83.1, 85.3),
    "piqa": (79.8, 80.1, 82.3, 82.8),
    "hellaswag": (76.1, 79.2, 82.8, 84.2),
    "winogrande": (70.1, 73.0, 76.0, 77.0),
    "arc-challenge": (47.6, 52.7, 57.8, 56.0),
    "natural-questions": (16.8, 20.1, 24.9, 23.8),
    "triviaqa": (50.0, 56.6, 65.1, 68.2),
    "math": (2.9, 3.9, 7.1, 10.6),
    "gsm8k": (11.0, 17.8, 35.6, 50.9),
    "humaneval": (10.5, 15.8, 21.7, 23.7),
    "mbpp": (17.7, 22.0, 30.2, 37.7),
    "mmlu": (35.1, 46.9, 57.8, 63.4),
}


def _llama1_setup(model: str, bench: str) -> tuple[tuple[str, str], ...]:
    if bench in ("boolq", "piqa", "hellaswag", "winogrande", "arc-challenge"):
        return (SHOT0, ("Table", "Zero-shot common sense reasoning (Table 3)"))
    if bench == "natural-questions":
        return (SHOT0, ("Metric", "Exact match"), ("Also reported", NQ_ALSO[model]))
    if bench == "triviaqa":
        return (SHOT0, ("Metric", "Exact match, filtered dev set"), ("Also reported", TQA_ALSO[model]))
    if bench == "math":
        return (("Metric", "maj1@1"), ("Also reported", f"{MAJ[model][0]} (maj1@k, k=256)"))
    if bench == "gsm8k":
        return (("Metric", "maj1@1"), ("Also reported", f"{MAJ[model][1]} (maj1@k, k=100)"))
    if bench == "humaneval":
        return (SHOT0, ("Metric", "pass@1, temperature 0.1"), ("Also reported", f"{PASS_K[model][0]} (pass@100)"))
    if bench == "mbpp":
        return (("Shots", "3-shot"), ("Metric", "pass@1, temperature 0.1"), ("Also reported", f"{PASS_K[model][1]} (pass@80)"))
    return (SHOT5, ("Metric", "Average accuracy over the four domains"))


LLAMA1_SCORES = tuple(
    _s(model, bench, values[i], LLAMA1_PAPER, *_llama1_setup(model, bench))
    for bench, values in L1_TABLE.items()
    for i, model in enumerate(L1_IDS)
)

LLAMA2_SCORES = _rows(
    LLAMA2_PAPER,
    ("llama-2-7b", "llama-2-13b", "llama-2-70b"),
    (
        ("mmlu", (45.3, 54.8, 68.9), (SHOT5, ("Table", "Table 3, pretrained models"))),
        ("bbh", (32.6, 39.4, 51.2), (("Shots", "3-shot"), ("Table", "Table 3, pretrained models"))),
        ("agieval", (29.3, 39.1, 54.2), (("Shots", "3-5 shot"), ("Subset", "English tasks, average"))),
        ("triviaqa", (None, None, 85.0), (("Shots", "1-shot"), ("Table", "Table 4, comparison to closed-source models"))),
        ("natural-questions", (None, None, 33.0), (("Shots", "1-shot"), ("Table", "Table 4, comparison to closed-source models"))),
        ("gsm8k", (None, None, 56.8), (("Shots", "8-shot"), ("Table", "Table 4, comparison to closed-source models"))),
        ("humaneval", (None, None, 29.9), (SHOT0, ("Table", "Table 4, comparison to closed-source models"))),
    ),
)

CODE_LLAMA_IDS = (
    "code-llama-7b", "code-llama-13b", "code-llama-34b", "code-llama-70b",
    "code-llama-7b-instruct", "code-llama-13b-instruct", "code-llama-34b-instruct", "code-llama-70b-instruct",
    "code-llama-7b-python", "code-llama-13b-python", "code-llama-34b-python", "code-llama-70b-python",
)
CODE_LLAMA_SCORES = _rows(
    CODE_LLAMA_PAPER,
    CODE_LLAMA_IDS,
    (
        (
            "humaneval",
            (33.5, 36.0, 48.8, 53.0, 34.8, 42.7, 41.5, 67.8, 38.4, 43.3, 53.7, 57.3),
            (SHOT0, ("Metric", "pass@1, greedy decoding (Table 2)")),
        ),
        (
            "mbpp",
            (41.4, 47.0, 55.0, 62.4, 44.4, 49.4, 57.0, 62.2, 47.6, 49.0, 56.2, 65.6),
            (("Shots", "3-shot"), ("Metric", "pass@1, greedy decoding (Table 2)")),
        ),
    ),
)

LLAMA3_SCORES = _rows(
    LLAMA3_CARD,
    ("llama-3-8b", "llama-3-70b"),
    (
        ("mmlu", (66.6, 79.5), (SHOT5, ("Table", "Base pretrained models"))),
        ("agieval", (45.9, 63.0), (("Shots", "3-5 shot"), ("Subset", "AGIEval English"))),
        ("winogrande", (76.1, 83.1), (SHOT5, ("Table", "Base pretrained models"))),
        ("bbh", (61.1, 81.3), (("Shots", "3-shot"), ("Prompting", "CoT"))),
        ("arc-challenge", (78.6, 93.0), (("Shots", "25-shot"), ("Table", "Base pretrained models"))),
        ("triviaqa", (78.5, 89.7), (SHOT5, ("Subset", "TriviaQA-Wiki"))),
        ("boolq", (75.7, 79.0), (SHOT0, ("Table", "Base pretrained models"))),
        ("drop", (58.4, 79.7), (("Shots", "3-shot"), ("Metric", "F1"))),
    ),
) + _rows(
    LLAMA3_CARD,
    ("llama-3-8b-instruct", "llama-3-70b-instruct"),
    (
        ("mmlu", (68.4, 82.0), (SHOT5, ("Table", "Instruction tuned models"))),
        ("humaneval", (62.2, 81.7), (SHOT0, ("Table", "Instruction tuned models"))),
        ("gsm8k", (79.6, 93.0), (("Shots", "8-shot"), ("Prompting", "CoT"))),
        ("math", (30.0, 50.4), (("Shots", "4-shot"), ("Prompting", "CoT"))),
    ),
)

LLAMA31_SCORES = _rows(
    LLAMA31_CARD,
    ("llama-3-1-8b", "llama-3-1-70b", "llama-3-1-405b"),
    (
        ("mmlu", (66.7, 79.3, 85.2), (SHOT5, ("Metric", "macro_avg/acc_char"))),
        ("mmlu-pro", (37.1, 53.8, 61.6), (SHOT5, ("Prompting", "CoT"), ("Metric", "macro_avg/acc_char"))),
        ("agieval", (47.8, 64.6, 71.6), (("Shots", "3-5 shot"), ("Subset", "AGIEval English"))),
        ("winogrande", (60.5, 83.3, 86.7), (SHOT5, ("Metric", "acc_char"))),
        ("bbh", (64.2, 81.6, 85.9), (("Shots", "3-shot"), ("Prompting", "CoT"))),
        ("arc-challenge", (79.7, 92.9, 96.1), (("Shots", "25-shot"), ("Metric", "acc_char"))),
        ("triviaqa", (77.6, 89.8, 91.8), (SHOT5, ("Subset", "TriviaQA-Wiki"))),
        ("boolq", (75.0, 79.4, 80.0), (SHOT0, ("Metric", "acc_char"))),
        ("drop", (59.5, 79.6, 84.8), (("Shots", "3-shot"), ("Metric", "F1"))),
    ),
) + _rows(
    LLAMA31_CARD,
    ("llama-3-1-8b-instruct", "llama-3-1-70b-instruct", "llama-3-1-405b-instruct"),
    (
        ("mmlu-pro", (48.3, 66.4, 73.3), (SHOT5, ("Prompting", "CoT"))),
        ("ifeval", (80.4, 87.5, 88.6), (("Table", "Instruction tuned models"),)),
        ("arc-challenge", (83.4, 94.8, 96.9), (SHOT0, ("Metric", "acc"))),
        ("humaneval", (72.6, 80.5, 89.0), (SHOT0, ("Metric", "pass@1"))),
        ("gsm8k", (84.5, 95.1, 96.8), (("Shots", "8-shot"), ("Prompting", "CoT"), ("Metric", "em_maj1@1"))),
        ("math", (51.9, 68.0, 73.8), (SHOT0, ("Prompting", "CoT"), ("Metric", "final_em"))),
        ("mgsm", (68.9, 86.9, 91.6), (SHOT0, ("Prompting", "CoT"))),
    ),
) + tuple(
    _s(model, "mmlu", value, LLAMA31_CARD, SHOT5, ("Metric", "macro_avg/acc"), ("Also reported", f"{cot} (0-shot CoT)"))
    for model, value, cot in (
        ("llama-3-1-8b-instruct", 69.4, "73.0"),
        ("llama-3-1-70b-instruct", 83.6, "86.0"),
        ("llama-3-1-405b-instruct", 87.3, "88.6"),
    )
)
LLAMA32_SCORES = _rows(
    LLAMA32_CARD,
    ("llama-3-2-1b", "llama-3-2-3b"),
    (
        ("mmlu", (32.2, 58.0), (SHOT5, ("Table", "Base pretrained models"))),
        ("agieval", (23.3, 39.2), (("Shots", "3-5 shot"), ("Subset", "AGIEval English"))),
        ("arc-challenge", (32.8, 69.1), (("Shots", "25-shot"), ("Metric", "acc_char"))),
        ("drop", (28.0, 45.2), (("Shots", "3-shot"), ("Metric", "F1"))),
    ),
) + _rows(
    LLAMA32_CARD,
    ("llama-3-2-1b-instruct", "llama-3-2-3b-instruct"),
    (
        ("mmlu", (49.3, 63.4), (SHOT5, ("Precision", "bf16 (instruction tuned table)"))),
        ("ifeval", (59.5, 77.4), (SHOT0, ("Metric", "Average of prompt/instruction accuracy, loose and strict"))),
        ("gsm8k", (44.4, 77.7), (("Shots", "8-shot"), ("Prompting", "CoT"))),
        ("math", (30.6, 48.0), (SHOT0, ("Prompting", "CoT"))),
        ("arc-challenge", (59.4, 78.6), (SHOT0, ("Precision", "bf16 (instruction tuned table)"))),
        ("hellaswag", (41.2, 69.8), (SHOT0, ("Precision", "bf16 (instruction tuned table)"))),
        ("mgsm", (24.5, 58.2), (SHOT0, ("Prompting", "CoT"))),
    ),
) + _rows(
    LLAMA32_VISION_CARD,
    ("llama-3-2-11b-vision", "llama-3-2-90b-vision"),
    (
        ("textvqa", (73.1, 73.5), (SHOT0, ("Split", "val"), ("Metric", "Relaxed accuracy"))),
        ("docvqa", (62.3, 70.7), (SHOT0, ("Split", "val, unseen"), ("Metric", "ANLS"))),
        ("mmmu", (41.7, 49.3), (SHOT0, ("Split", "val"))),
        ("chartqa", (39.4, 54.2), (SHOT0, ("Split", "test"))),
        ("ai2d", (62.4, 75.3), (SHOT0, ("Split", "test"))),
    ),
) + _rows(
    LLAMA32_VISION_CARD,
    ("llama-3-2-11b-vision-instruct", "llama-3-2-90b-vision-instruct"),
    (
        ("mmmu", (50.7, 60.3), (SHOT0, ("Split", "val"), ("Prompting", "CoT"))),
        ("mathvista", (51.5, 57.3), (SHOT0, ("Split", "testmini"))),
        ("chartqa", (83.4, 85.5), (SHOT0, ("Split", "test"), ("Prompting", "CoT"))),
        ("ai2d", (91.1, 92.3), (SHOT0, ("Split", "test"))),
        ("docvqa", (88.4, 90.1), (SHOT0, ("Split", "test"), ("Metric", "ANLS"))),
        ("mmlu", (73.0, 86.0), (SHOT0, ("Prompting", "CoT"))),
        ("math", (51.9, 68.0), (SHOT0, ("Prompting", "CoT"))),
        ("mgsm", (68.9, 86.9), (SHOT0, ("Prompting", "CoT"))),
    ),
) + (
    _s("llama-3-2-11b-vision-instruct", "mmmu-pro", 33.0, LLAMA32_VISION_CARD, SHOT0, ("Variant", "Standard, 10 options, test"), ("Also reported", "23.7 (Vision, test)")),
    _s("llama-3-2-90b-vision-instruct", "mmmu-pro", 45.2, LLAMA32_VISION_CARD, SHOT0, ("Variant", "Standard, 10 options, test"), ("Also reported", "33.8 (Vision, test)")),
)

LLAMA33_SCORES = _rows(
    LLAMA33_CARD,
    ("llama-3-3-70b-instruct",),
    (
        ("mmlu", (86.0,), (SHOT0, ("Prompting", "CoT"))),
        ("mmlu-pro", (68.9,), (SHOT5, ("Prompting", "CoT"))),
        ("ifeval", (92.1,), (("Table", "Instruction tuned models"),)),
        ("gpqa-diamond", (50.5,), (SHOT0, ("Prompting", "CoT"))),
        ("humaneval", (88.4,), (SHOT0, ("Metric", "pass@1"))),
        ("math", (77.0,), (SHOT0, ("Prompting", "CoT"), ("Metric", "sympy_intersection_score"))),
        ("mgsm", (91.1,), (SHOT0, ("Metric", "em"))),
    ),
)

LLAMA4_SCORES = _rows(
    LLAMA4_CARD,
    ("llama-4-scout-17b-16e", "llama-4-maverick-17b-128e"),
    (
        ("mmlu", (79.6, 85.5), (SHOT5, ("Table", "Pre-trained models"))),
        ("mmlu-pro", (58.2, 62.9), (SHOT5, ("Table", "Pre-trained models"))),
        ("math", (50.3, 61.2), (("Shots", "4-shot"), ("Metric", "em_maj1@1"), ("Table", "Pre-trained models"))),
        ("mbpp", (67.8, 77.6), (("Shots", "3-shot"), ("Metric", "pass@1"), ("Table", "Pre-trained models"))),
        ("chartqa", (83.4, 85.3), (SHOT0, ("Metric", "relaxed_accuracy"), ("Table", "Pre-trained models"))),
        ("docvqa", (89.4, 91.6), (SHOT0, ("Metric", "ANLS"), ("Table", "Pre-trained models"))),
    ),
) + _rows(
    LLAMA4_CARD,
    ("llama-4-scout", "llama-4-maverick"),
    (
        ("mmmu", (69.4, 73.4), (SHOT0, ("Table", "Instruction tuned models"))),
        ("mmmu-pro", (52.2, 59.6), (SHOT0, ("Table", "Instruction tuned models"))),
        ("mathvista", (70.7, 73.7), (SHOT0, ("Table", "Instruction tuned models"))),
        ("chartqa", (88.8, 90.0), (SHOT0, ("Metric", "relaxed_accuracy"))),
        ("docvqa", (94.4, 94.4), (SHOT0, ("Split", "test"), ("Metric", "ANLS"))),
        ("livecodebench", (32.8, 43.4), (SHOT0, ("Window", "10/01/2024-02/01/2025"), ("Metric", "pass@1"))),
        ("mmlu-pro", (74.3, 80.5), (SHOT0, ("Metric", "macro_avg/acc"))),
        ("gpqa-diamond", (57.2, 69.8), (SHOT0, ("Table", "Instruction tuned models"))),
        ("mgsm", (90.6, 92.3), (SHOT0, ("Metric", "average/em"))),
    ),
)

CWM_SCORES = (
    _s("cwm", "swe-bench-verified", 65.8, CWM_PUB, ("Metric", "pass@1"), ("Setup", "With test-time scaling")),
    _s("cwm", "livecodebench", 68.6, CWM_PUB, ("Metric", "pass@1")),
    _s("cwm", "math-500", 96.6, CWM_PUB, ("Metric", "pass@1")),
    _s("cwm", "aime-2024", 76.0, CWM_PUB, ("Metric", "pass@1")),
)

MOBILELLM_SCORES = _rows(
    MOBILELLM_HF,
    ("mobilellm-125m", "mobilellm-350m", "mobilellm-600m", "mobilellm-1b"),
    tuple(
        (bench, values, (SHOT0, ("Table", "Zero-shot common sense reasoning")))
        for bench, values in (
            ("arc-challenge", (27.1, 33.5, 35.8, 39.0)),
            ("boolq", (60.2, 62.4, 61.0, 66.7)),
            ("piqa", (65.3, 68.6, 72.3, 74.4)),
            ("hellaswag", (38.9, 49.6, 55.9, 61.4)),
            ("winogrande", (53.1, 57.6, 58.6, 62.3)),
        )
    ),
)

R1_BASE = ("mobilellm-r1-140m-base", "mobilellm-r1-360m-base", "mobilellm-r1-950m-base")
R1_FINAL = ("mobilellm-r1-140m", "mobilellm-r1-360m", "mobilellm-r1-950m")
R15 = ("mobilellm-r1-5-140m", "mobilellm-r1-5-360m", "mobilellm-r1-5-950m")
AIME_SETUP = (SHOT0, ("Metric", "pass@1, average of 64 runs"))
LCB_SETUP = (("Version", "LiveCodeBench v6"), ("Metric", "0-shot pass@1, average of 16 runs"))
MOBILELLM_R_SCORES = (
    _rows(
        MOBILELLM_R1_HF,
        R1_BASE,
        (
            ("math-500", (4.6, 13.4, 26.8), (("Shots", "4-shot"), ("Metric", "em"))),
            ("gsm8k", (16.3, 39.4, 61.6), (("Shots", "8-shot"), ("Metric", "em"))),
            ("mbpp", (5.4, 20.8, 39.2), (("Shots", "3-shot"), ("Metric", "pass@1"))),
            ("humaneval", (15.9, 32.9, 46.3), (SHOT0, ("Metric", "pass@1"))),
            ("mmlu", (None, 26.8, 47.4), (SHOT5, ("Metric", "accuracy"))),
        ),
    )
    + _rows(
        MOBILELLM_R1_HF,
        R1_FINAL,
        (
            ("math-500", (6.2, 28.4, 74.0), (SHOT0, ("Metric", "pass@1"))),
            ("gsm8k", (4.1, 24.5, 67.5), (SHOT0, ("Metric", "pass@1"))),
            ("aime-2024", (None, None, 15.5), AIME_SETUP),
            ("aime-2025", (None, None, 16.3), AIME_SETUP),
            ("livecodebench", (1.7, 5.1, 19.9), LCB_SETUP),
        ),
    )
    + _rows(
        MOBILELLM_R15_HF,
        R15,
        (
            ("math-500", (16.0, 63.4, 86.6), (SHOT0, ("Metric", "pass@1"))),
            ("gsm8k", (8.3, 52.8, 82.6), (SHOT0, ("Metric", "pass@1"))),
            ("aime-2024", (None, 4.1, 39.9), AIME_SETUP),
            ("aime-2025", (None, 10.6, 31.1), AIME_SETUP),
            ("livecodebench", (1.5, 8.6, 29.1), LCB_SETUP),
        ),
    )
    + _rows(
        MOBILELLM_R2_HF,
        ("mobilellm-r2-2-5b-base",),
        (
            ("math-500", (45.0,), (("Shots", "4-shot"), ("Metric", "em"))),
            ("gsm8k", (88.9,), (("Shots", "8-shot"), ("Metric", "em"))),
            ("mbpp", (54.2,), (("Shots", "3-shot"), ("Metric", "pass@1"))),
            ("humaneval", (43.9,), (SHOT0, ("Metric", "pass@1"))),
            ("mmlu", (54.4,), (SHOT5, ("Metric", "accuracy"))),
        ),
    )
    + _rows(
        MOBILELLM_R2_HF,
        ("mobilellm-r2-2-5b",),
        (
            ("aime-2024", (59.4,), (("Metric", "avg@16"), ("Table", "Post-trained model"))),
            ("aime-2025", (49.0,), (("Metric", "avg@16"), ("Table", "Post-trained model"))),
            ("math-500", (91.0,), (("Table", "Post-trained model"),)),
            ("gsm8k", (91.9,), (("Table", "Post-trained model"),)),
            ("mmlu", (56.5,), (("Table", "Post-trained model"),)),
            ("gpqa-diamond", (45.2,), (("Table", "Post-trained model"),)),
            ("humaneval", (69.5,), (("Table", "Post-trained model"),)),
            ("mbpp", (49.6,), (("Table", "Post-trained model"),)),
            ("livecodebench", (47.3,), (("Version", "LiveCodeBench v6"), ("Table", "Post-trained model"))),
            ("swe-bench-verified", (30.9,), (("Table", "Post-trained model, agentic"),)),
            ("aider-polyglot", (6.5,), (("Table", "Post-trained model, out-of-distribution"),)),
        ),
    )
)

MUSE_SCORES = (
    _s("muse-spark-1-1", "toolathlon-verified", 75.6, MUSE_SPARK_11_PAGE, ("Row label", "Personal tool use")),
    _s("muse-spark-1-1", "osworld-verified", 80.8, MUSE_SPARK_11_PAGE, ("Row label", "Agentic computer use")),
    _s("muse-spark-1-1", "hle-tools", 62.1, MUSE_SPARK_11_PAGE, ("Tools", "With tools (multidisciplinary reasoning)")),
    _s("muse-spark-1-1", "terminal-bench-2-1", 80.0, MUSE_SPARK_11_PAGE, ("Row label", "Agentic terminal coding")),
    _s("muse-spark-1-1", "swe-bench-pro", 61.5, MUSE_SPARK_11_PAGE, ("Row label", "Diverse software engineering")),
    _s("muse-spark-1-1", "deep-swe-1-1", 53.3, MUSE_SPARK_11_PAGE, ("Row label", "Long-horizon agentic coding")),
    _s("muse-spark-1-1", "charxiv", 88.4, MUSE_SPARK_11_PAGE, ("Variant", "CharXiv Reasoning (chart QA)")),
    _s("muse-glimmer-30b", "osworld-verified", 65.9, MUSE_GLIMMER_HF, ("Reasoning", "High reasoning")),
    _s("muse-glimmer-30b", "swe-bench-pro", 51.2, MUSE_GLIMMER_HF, ("Reasoning", "High reasoning")),
    _s("muse-glimmer-30b", "swe-bench-verified", 76.0, MUSE_GLIMMER_HF, ("Reasoning", "High reasoning")),
    _s("muse-glimmer-30b", "terminal-bench-2-1", 51.7, MUSE_GLIMMER_HF, ("Reasoning", "High reasoning"), ("Harness", "Terminus 2")),
    _s("muse-glimmer-30b", "charxiv", 78.8, MUSE_GLIMMER_HF, ("Reasoning", "High reasoning"), ("Variant", "CharXiv Reasoning")),
    _s("muse-glimmer-30b", "mmmu-pro", 74.0, MUSE_GLIMMER_HF, ("Reasoning", "High reasoning")),
    _s("muse-spark-open", "osworld-verified", 80.4, MUSE_SPARK_OPEN_HF, ("Reasoning effort", "xhigh")),
    _s("muse-spark-open", "toolathlon-verified", 72.8, MUSE_SPARK_OPEN_HF, ("Reasoning effort", "xhigh")),
    _s("muse-spark-open", "hle-tools", 61.0, MUSE_SPARK_OPEN_HF, ("Reasoning effort", "xhigh"), ("Tools", "With tools")),
    _s("muse-spark-open", "gpqa-diamond", 89.0, MUSE_SPARK_OPEN_HF, ("Reasoning effort", "xhigh")),
    _s("muse-spark-open", "deep-swe-1-1", 60.0, MUSE_SPARK_OPEN_HF, ("Reasoning effort", "xhigh"), ("Harness", "Preferred harness")),
    _s("muse-spark-open", "terminal-bench-2-1", 76.4, MUSE_SPARK_OPEN_HF, ("Reasoning effort", "xhigh"), ("Harness", "Terminus 2 agent")),
    _s("muse-spark-open", "babyvision-tools", 80.2, MUSE_SPARK_OPEN_HF, ("Reasoning effort", "xhigh"), ("Tools", "With tools")),
)

SCORES: tuple[BenchmarkScore, ...] = (
    *LLAMA1_SCORES,
    *LLAMA2_SCORES,
    *CODE_LLAMA_SCORES,
    *LLAMA3_SCORES,
    *LLAMA31_SCORES,
    *LLAMA32_SCORES,
    *LLAMA33_SCORES,
    *LLAMA4_SCORES,
    *CWM_SCORES,
    *MOBILELLM_SCORES,
    *MOBILELLM_R_SCORES,
    *MUSE_SCORES,
)

BENCHMARKS = ()
