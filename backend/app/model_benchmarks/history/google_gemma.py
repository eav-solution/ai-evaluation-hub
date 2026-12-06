"""Google Gemma open-weight model history since 2022-11-30 (stage module; see history/__init__.py).

Covers the Gemma family and Google's own Gemma variants (CodeGemma, RecurrentGemma, PaliGemma,
DataGemma, Gemma-APS, TxGemma, MedGemma, T5Gemma, VaultGemma, FunctionGemma, TranslateGemma,
DiffusionGemma). Safety classifiers (ShieldGemma), embedding models (EmbeddingGemma), interpretability
suites (Gemma Scope), quantized/reformatted repos and multi-token-prediction drafters are not records.
"""

from datetime import date

from app.model_benchmarks.builders import not_applicable_pricing, not_reported_pricing, source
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
LITE = ModelTier.LITE
MID = ModelTier.MID_RANGE


def _src(title: str, url: str, published_at: date | None, publisher: str = "Google") -> SourceReference:
    return source(title, publisher, "google", url, published_at, verified_at=STAGE_DATE)


# --- Sources (all fetched 2026-12-06) ------------------------------------------------------------
RELEASES = _src("Gemma releases", "https://gemma.ai/models/releases/", None)
G1_CARD = _src("Gemma (1st generation) model card", "https://gemma.ai/models/gemma-1/", date(2024, 2, 21))
G1_HF = _src("google/gemma-7b model card", "https://huggingface.co/google/gemma-7b", date(2024, 2, 21))
G11_HF = _src("google/gemma-1.1-7b-it model card", "https://huggingface.co/google/gemma-1.1-7b-it", date(2024, 4, 5))
CG_HF = _src("google/codegemma-7b model card", "https://huggingface.co/google/codegemma-7b", date(2024, 4, 9))
CG11_HF = _src(
    "google/codegemma-1.1-7b-it model card", "https://huggingface.co/google/codegemma-1.1-7b-it", date(2024, 5, 3)
)
CG_REPORT = _src(
    "CodeGemma technical report (arXiv:2406.11409v2)", "https://arxiv.org/html/2406.11409", date(2024, 6, 19)
)
RG2_HF = _src("google/recurrentgemma-2b model card", "https://huggingface.co/google/recurrentgemma-2b", date(2024, 4, 9))
RG9_HF = _src("google/recurrentgemma-9b model card", "https://huggingface.co/google/recurrentgemma-9b", date(2024, 6, 11))
PG1_CARD = _src("PaliGemma model card", "https://gemma.ai/models/paligemma/model-card-v1/", date(2024, 5, 14))
PG2_CARD = _src("PaliGemma 2 model card", "https://gemma.ai/models/paligemma/model-card-v2/", date(2024, 12, 5))
G2_CARD = _src("Gemma 2 model card", "https://gemma.ai/models/gemma-2/", date(2024, 6, 27))
G2_REPORT = _src(
    "Gemma 2: Improving Open Language Models at a Practical Size (arXiv:2408.00118)",
    "https://arxiv.org/html/2408.00118",
    None,
    "Google DeepMind",
)
G2_JPN_HF = _src("google/gemma-2-2b-jpn-it model card", "https://huggingface.co/google/gemma-2-2b-jpn-it", date(2024, 10, 3))
GEMMA_APS = _src("Gemma APS", "https://gemma.ai/models/gemma-aps/", date(2024, 10, 15))
G3_CARD = _src("Gemma 3 model card", "https://gemma.ai/models/gemma-3/", date(2025, 3, 10))
TX_BLOG = _src(
    "Introducing TxGemma: Open models to improve therapeutics development",
    "https://developers.googleblog.com/en/introducing-txgemma-open-models-improving-therapeutics-development/",
    date(2025, 3, 25),
)
TX_HF = _src("google/txgemma-27b-chat model card", "https://huggingface.co/google/txgemma-27b-chat", date(2025, 3, 25))
MG_HF = _src("google/medgemma-27b-it model card", "https://huggingface.co/google/medgemma-27b-it", date(2025, 7, 9))
G3N_CARD = _src("Gemma 3n model card", "https://gemma.ai/models/gemma-3n/model-card/", date(2025, 6, 26))
T5G_HF = _src(
    "google/t5gemma-9b-9b-ul2-it model card", "https://huggingface.co/google/t5gemma-9b-9b-ul2-it", date(2025, 7, 9)
)
VAULT_HF = _src("google/vaultgemma-1b model card", "https://huggingface.co/google/vaultgemma-1b", date(2025, 9, 13))
FUNC_CARD = _src("FunctionGemma model card", "https://gemma.ai/models/functiongemma/model-card/", date(2025, 12, 18))
T5G2_HF = _src("google/t5gemma-2-4b-4b model card", "https://huggingface.co/google/t5gemma-2-4b-4b", date(2025, 12, 18))
MG15_HF = _src(
    "google/medgemma-1.5-4b-it model card", "https://huggingface.co/google/medgemma-1.5-4b-it", date(2026, 1, 13)
)
TRANSLATE_HF = _src(
    "google/translategemma-27b-it model card", "https://huggingface.co/google/translategemma-27b-it", date(2026, 1, 15)
)
G4_CARD = _src("Gemma 4 model card", "https://gemma.ai/models/gemma-4/model-card/", date(2026, 3, 31))
GEMMA_ON_GEMINI_API = _src("Run Gemma with the Gemini API", "https://gemma.ai/deployment/gemini-api/", None)
GEMINI_API_PRICING = _src("Gemini Developer API pricing", "https://aistudio.google.com/docs/pricing", None)
DIFF_BLOG = _src(
    "DiffusionGemma: 4x faster text generation",
    "https://blog.google/innovation-and-ai/technology/developers-tools/diffusion-gemma-faster-text-generation/",
    date(2026, 6, 10),
)
DIFF_HF = _src(
    "google/diffusiongemma-26B-A4B-it model card",
    "https://huggingface.co/google/diffusiongemma-26B-A4B-it",
    date(2026, 6, 10),
)
MG2_HF = _src(
    "google/medgemma-2-26B-A4B-it model card", "https://huggingface.co/google/medgemma-2-26B-A4B-it", date(2026, 12, 3)
)

def _hf(repo: str) -> SourceReference:
    """The checkpoint's own Google Hugging Face card (used where the family card does not name it)."""
    return _src(f"google/{repo} model card", f"https://huggingface.co/google/{repo}", None)


WEIGHTS_NOTE ="Google publishes official open weights (Hugging Face, Kaggle); no Google token price applies."


def _tier_reason(tier: ModelTier, month: str, what: str) -> str:
    label = "Mid-range" if tier is MID else "Lite"
    position = (
        "one of the largest open Gemma sizes, still below Google's Gemini API lineup"
        if tier is MID
        else "a small open-weight model below Google's Gemini API lineup"
    )
    return f"{label} at release ({month}): {what}; {position}."


def _weights(
    model_id: str,
    name: str,
    released: date,
    context: int | None,
    inputs: tuple[Modality, ...],
    spec: SourceReference,
    what: str,
    tier: ModelTier = LITE,
) -> ModelRecord:
    return ModelRecord(
        id=model_id,
        display_name=name,
        provider_id="google",
        tier=tier,
        tier_reason=_tier_reason(tier, released.strftime("%B %Y"), what),
        release_date=released,
        context_window_tokens=context,
        input_modalities=inputs,
        output_modalities=T,
        weights_status=WeightsStatus.OPEN_WEIGHT,
        availability=Availability.OFFICIAL_WEIGHTS,
        pricing=not_applicable_pricing(spec, WEIGHTS_NOTE),
        specification_source=spec,
        verified_at=STAGE_DATE,
        archived_at=STAGE_DATE,
    )


def _api_and_weights(
    model_id: str,
    name: str,
    api_id: str,
    released: date,
    context: int,
    inputs: tuple[Modality, ...],
    spec: SourceReference,
    what: str,
    tier: ModelTier,
) -> ModelRecord:
    return ModelRecord(
        id=model_id,
        display_name=name,
        api_model_id=api_id,
        provider_id="google",
        tier=tier,
        tier_reason=_tier_reason(tier, released.strftime("%B %Y"), what),
        release_date=released,
        context_window_tokens=context,
        input_modalities=inputs,
        output_modalities=T,
        weights_status=WeightsStatus.OPEN_WEIGHT,
        availability=Availability.OFFICIAL_API_AND_WEIGHTS,
        pricing=not_reported_pricing(
            GEMINI_API_PRICING,
            "The Gemini API pricing page lists Gemma 4 as 'Free of charge' on the free tier and 'Not available' "
            "on the paid tier (read 2026-12-06); no dated per-token launch price was found.",
        ),
        specification_source=spec,
        verified_at=STAGE_DATE,
        archived_at=STAGE_DATE,
    )


# --- Release dates (Gemma releases page unless noted) ---------------------------------------------
D_G1 = date(2024, 2, 21)
D_G11 = date(2024, 4, 5)
D_CG_RG = date(2024, 4, 9)
D_CG11 = date(2024, 5, 3)
D_PG1 = date(2024, 5, 14)
D_RG9 = date(2024, 6, 11)
D_G2 = date(2024, 6, 27)
D_G2_2B = date(2024, 7, 31)
D_DATAGEMMA = date(2024, 9, 12)
D_JPN = date(2024, 10, 3)
D_APS = date(2024, 10, 15)
D_PG2 = date(2024, 12, 5)
D_PG2_MIX = date(2025, 2, 19)
D_G3 = date(2025, 3, 10)
D_TX = date(2025, 3, 25)  # TxGemma launch blog
D_MG = date(2025, 5, 20)
D_G3N = date(2025, 6, 26)
D_T5G = date(2025, 7, 9)  # T5Gemma and MedGemma 27B multimodal
D_G3_270M = date(2025, 8, 14)
D_VAULT = date(2025, 9, 13)
D_FUNC_T5G2 = date(2025, 12, 18)
D_MG15 = date(2026, 1, 13)
D_TRANSLATE = date(2026, 1, 15)
D_G4 = date(2026, 3, 31)
D_G4_12B = date(2026, 6, 3)
D_DIFF = date(2026, 6, 10)  # DiffusionGemma launch blog
D_MG2 = date(2026, 12, 3)  # MedGemma 2 model card "Initial release"

_T5G_SIZES = (("s-s", "S-S"), ("b-b", "B-B"), ("l-l", "L-L"), ("ml-ml", "ML-ML"), ("xl-xl", "XL-XL"),
              ("2b-2b", "2B-2B"), ("9b-2b", "9B-2B"), ("9b-9b", "9B-9B"))
_T5G_OBJECTIVES = (("prefixlm", "PrefixLM"), ("ul2", "UL2"))

MODELS: tuple[ModelRecord, ...] = (
    # Gemma (1st generation)
    _weights("gemma-2b", "Gemma 2B", D_G1, 8192, T, G1_HF, "first-generation Gemma 2B pretrained model"),
    _weights("gemma-2b-it", "Gemma 2B IT", D_G1, 8192, T, G1_HF, "first-generation Gemma 2B instruction-tuned model"),
    _weights("gemma-7b", "Gemma 7B", D_G1, 8192, T, G1_HF, "largest first-generation Gemma pretrained model"),
    _weights("gemma-7b-it", "Gemma 7B IT", D_G1, 8192, T, G1_HF, "largest first-generation Gemma instruction-tuned model"),
    _weights("gemma-1-1-2b-it", "Gemma 1.1 2B IT", D_G11, None, T, G11_HF, "updated Gemma 2B instruction-tuned model"),
    _weights("gemma-1-1-7b-it", "Gemma 1.1 7B IT", D_G11, None, T, G11_HF, "updated Gemma 7B instruction-tuned model"),
    # CodeGemma
    _weights("codegemma-2b", "CodeGemma 2B", D_CG_RG, None, T, CG_HF, "Gemma-based 2B pretrained code-completion model"),
    _weights("codegemma-7b", "CodeGemma 7B", D_CG_RG, None, T, CG_HF, "Gemma-based 7B pretrained code model"),
    _weights("codegemma-7b-it", "CodeGemma 7B IT", D_CG_RG, None, T, CG_HF, "Gemma-based 7B instruction-tuned code model"),
    _weights("codegemma-1-1-2b", "CodeGemma 1.1 2B", D_CG11, None, T, CG11_HF, "updated CodeGemma 2B code-completion model"),
    _weights("codegemma-1-1-7b-it", "CodeGemma 1.1 7B IT", D_CG11, None, T, CG11_HF, "updated CodeGemma 7B instruction-tuned model"),
    # RecurrentGemma
    _weights("recurrentgemma-2b", "RecurrentGemma 2B", D_CG_RG, None, T, RG2_HF, "Griffin-architecture 2B pretrained research model"),
    _weights("recurrentgemma-2b-it", "RecurrentGemma 2B IT", D_CG_RG, None, T, RG2_HF, "Griffin-architecture 2B instruction-tuned research model"),
    _weights("recurrentgemma-9b", "RecurrentGemma 9B", D_RG9, None, T, RG9_HF, "Griffin-architecture 9B pretrained research model"),
    _weights("recurrentgemma-9b-it", "RecurrentGemma 9B IT", D_RG9, None, T, RG9_HF, "Griffin-architecture 9B instruction-tuned research model"),
    # PaliGemma
    *(
        _weights(f"paligemma-3b-pt-{res}", f"PaliGemma 3B PT {res}", D_PG1, None, TI, PG1_CARD,
                 f"3B vision-language pretrained checkpoint at {res}px")
        for res in (224, 448, 896)
    ),
    *(
        _weights(f"paligemma-3b-mix-{res}", f"PaliGemma 3B Mix {res}", D_PG1, None, TI, PG1_CARD,
                 f"3B vision-language checkpoint fine-tuned on a mixture of transfer tasks at {res}px")
        for res in (224, 448)
    ),
    # Gemma 2
    _weights("gemma-2-2b", "Gemma 2 2B", D_G2_2B, 8192, T, G2_REPORT, "smallest Gemma 2 pretrained model"),
    _weights("gemma-2-2b-it", "Gemma 2 2B IT", D_G2_2B, 8192, T, G2_REPORT, "smallest Gemma 2 instruction-tuned model"),
    _weights("gemma-2-9b", "Gemma 2 9B", D_G2, 8192, T, G2_REPORT, "Gemma 2 9B pretrained model"),
    _weights("gemma-2-9b-it", "Gemma 2 9B IT", D_G2, 8192, T, G2_REPORT, "Gemma 2 9B instruction-tuned model"),
    _weights("gemma-2-27b", "Gemma 2 27B", D_G2, 8192, T, G2_REPORT, "largest Gemma 2 pretrained model", MID),
    _weights("gemma-2-27b-it", "Gemma 2 27B IT", D_G2, 8192, T, G2_REPORT, "largest Gemma 2 instruction-tuned model", MID),
    _weights("gemma-2-2b-jpn-it", "Gemma 2 JPN 2B IT", D_JPN, None, T, G2_JPN_HF, "Gemma 2 2B fine-tuned on Japanese text"),
    # DataGemma and Gemma-APS
    _weights("datagemma-rag-27b-it", "DataGemma RAG 27B IT", D_DATAGEMMA, None, T, _hf("datagemma-rag-27b-it"),
             "Gemma 2 variant for retrieval-augmented generation over Data Commons", MID),
    _weights("datagemma-rig-27b-it", "DataGemma RIG 27B IT", D_DATAGEMMA, None, T, _hf("datagemma-rig-27b-it"),
             "Gemma 2 variant for retrieval-interleaved generation over Data Commons", MID),
    _weights("gemma-2b-aps-it", "Gemma-APS 2B IT", D_APS, None, T, GEMMA_APS, "Gemma variant for abstractive proposition segmentation"),
    _weights("gemma-7b-aps-it", "Gemma-APS 7B IT", D_APS, None, T, GEMMA_APS, "Gemma variant for abstractive proposition segmentation"),
    # PaliGemma 2
    *(
        _weights(f"paligemma2-{size}-pt-{res}", f"PaliGemma 2 {size.upper()} PT {res}", D_PG2, None, TI,
                 _hf(f"paligemma2-{size}-pt-{res}") if res == 896 else PG2_CARD,
                 f"PaliGemma 2 {size.upper()} vision-language pretrained checkpoint at {res}px",
                 MID if size == "28b" else LITE)
        for size in ("3b", "10b", "28b")
        for res in (224, 448, 896)
    ),
    *(
        _weights(f"paligemma2-{size}-mix-{res}", f"PaliGemma 2 {size.upper()} Mix {res}", D_PG2_MIX, None, TI,
                 _hf(f"paligemma2-{size}-mix-{res}"),
                 f"PaliGemma 2 {size.upper()} checkpoint fine-tuned on a mixture of transfer tasks at {res}px",
                 MID if size == "28b" else LITE)
        for size in ("3b", "10b", "28b")
        for res in (224, 448)
    ),
    # Gemma 3 (1B and 270M are text-only per the Gemma models overview; 4B+ take images)
    _weights("gemma-3-1b-pt", "Gemma 3 1B PT", D_G3, 32_000, T, G3_CARD, "text-only Gemma 3 1B pretrained model"),
    _weights("gemma-3-1b-it", "Gemma 3 1B IT", D_G3, 32_000, T, G3_CARD, "text-only Gemma 3 1B instruction-tuned model"),
    _weights("gemma-3-4b-pt", "Gemma 3 4B PT", D_G3, 128_000, TI, G3_CARD, "multimodal Gemma 3 4B pretrained model"),
    _weights("gemma-3-4b-it", "Gemma 3 4B IT", D_G3, 128_000, TI, G3_CARD, "multimodal Gemma 3 4B instruction-tuned model"),
    _weights("gemma-3-12b-pt", "Gemma 3 12B PT", D_G3, 128_000, TI, G3_CARD, "multimodal Gemma 3 12B pretrained model"),
    _weights("gemma-3-12b-it", "Gemma 3 12B IT", D_G3, 128_000, TI, G3_CARD, "multimodal Gemma 3 12B instruction-tuned model"),
    _weights("gemma-3-27b-pt", "Gemma 3 27B PT", D_G3, 128_000, TI, G3_CARD, "largest Gemma 3 pretrained model", MID),
    _weights("gemma-3-27b-it", "Gemma 3 27B IT", D_G3, 128_000, TI, G3_CARD, "largest Gemma 3 instruction-tuned model", MID),
    _weights("gemma-3-270m", "Gemma 3 270M", D_G3_270M, 32_000, T, G3_CARD, "text-only Gemma 3 270M pretrained model"),
    _weights("gemma-3-270m-it", "Gemma 3 270M IT", D_G3_270M, 32_000, T, G3_CARD, "text-only Gemma 3 270M instruction-tuned model"),
    # TxGemma
    _weights("txgemma-2b-predict", "TxGemma 2B Predict", D_TX, None, T, TX_BLOG, "Gemma 2-based therapeutic property prediction model"),
    _weights("txgemma-9b-predict", "TxGemma 9B Predict", D_TX, None, T, TX_BLOG, "Gemma 2-based therapeutic property prediction model"),
    _weights("txgemma-9b-chat", "TxGemma 9B Chat", D_TX, None, T, TX_BLOG, "Gemma 2-based conversational therapeutics model"),
    _weights("txgemma-27b-predict", "TxGemma 27B Predict", D_TX, None, T, TX_HF,
             "Gemma 2-based therapeutic property prediction model", MID),
    _weights("txgemma-27b-chat", "TxGemma 27B Chat", D_TX, None, T, TX_HF, "Gemma 2-based conversational therapeutics model", MID),
    # MedGemma
    _weights("medgemma-4b-pt", "MedGemma 4B PT", D_MG, 128_000, TI, MG_HF, "Gemma 3-based medical text and image pretrained model"),
    _weights("medgemma-4b-it", "MedGemma 4B IT", D_MG, 128_000, TI, MG_HF, "Gemma 3-based medical text and image instruction-tuned model"),
    _weights("medgemma-27b-text-it", "MedGemma 27B Text IT", D_MG, 128_000, T, MG_HF,
             "Gemma 3-based medical text-only instruction-tuned model", MID),
    _weights("medgemma-27b-it", "MedGemma 27B IT", D_T5G, 128_000, TI, MG_HF,
             "Gemma 3-based medical multimodal instruction-tuned model", MID),
    _weights("medgemma-1-5-4b-it", "MedGemma 1.5 4B IT", D_MG15, 128_000, TI, MG15_HF,
             "updated MedGemma 4B multimodal instruction-tuned model"),
    _weights("medgemma-2-e4b-it", "MedGemma 2 E4B IT", D_MG2, 128_000, TIAV, MG2_HF,
             "Gemma 4-based medical reasoning model for edge deployment"),
    _weights("medgemma-2-26b-a4b-it", "MedGemma 2 26B A4B IT", D_MG2, 128_000, TIV, MG2_HF,
             "Gemma 4-based medical reasoning mixture-of-experts model (card says up to 256K, validated at 128K)", MID),
    # Gemma 3n
    _weights("gemma-3n-e2b", "Gemma 3n E2B", D_G3N, 32_000, TIAV, G3N_CARD, "on-device Gemma 3n E2B pretrained model"),
    _weights("gemma-3n-e2b-it", "Gemma 3n E2B IT", D_G3N, 32_000, TIAV, G3N_CARD, "on-device Gemma 3n E2B instruction-tuned model"),
    _weights("gemma-3n-e4b", "Gemma 3n E4B", D_G3N, 32_000, TIAV, G3N_CARD, "on-device Gemma 3n E4B pretrained model"),
    _weights("gemma-3n-e4b-it", "Gemma 3n E4B IT", D_G3N, 32_000, TIAV, G3N_CARD, "on-device Gemma 3n E4B instruction-tuned model"),
    # T5Gemma (encoder-decoder; PrefixLM and UL2 adaptations, pretrained and instruction-tuned)
    *(
        _weights(f"t5gemma-{size}-{obj}{suffix}", f"T5Gemma {size_name} {obj_name}{name_suffix}", D_T5G, None, T, T5G_HF,
                 f"T5Gemma {size_name} encoder-decoder model adapted with {obj_name}"
                 f"{', instruction-tuned' if suffix else ', pretrained'}")
        for size, size_name in _T5G_SIZES
        for obj, obj_name in _T5G_OBJECTIVES
        for suffix, name_suffix in (("", ""), ("-it", " IT"))
    ),
    # VaultGemma, FunctionGemma, T5Gemma 2
    _weights("vaultgemma-1b", "VaultGemma 1B", D_VAULT, 1024, T, VAULT_HF, "1B pretrained model trained with differential privacy"),
    _weights("functiongemma-270m-it", "FunctionGemma 270M IT", D_FUNC_T5G2, 32_000, T, FUNC_CARD,
             "Gemma 3 270M-based base model for function-calling fine-tunes"),
    *(
        _weights(f"t5gemma-2-{size}", f"T5Gemma 2 {name}", D_FUNC_T5G2, 128_000, TI, T5G2_HF,
                 f"T5Gemma 2 {name} multimodal encoder-decoder pretrained model")
        for size, name in (("270m-270m", "270M-270M"), ("1b-1b", "1B-1B"), ("4b-4b", "4B-4B"))
    ),
    # TranslateGemma
    _weights("translategemma-4b-it", "TranslateGemma 4B IT", D_TRANSLATE, 2_000, TI, TRANSLATE_HF,
             "Gemma 3-based translation model"),
    _weights("translategemma-12b-it", "TranslateGemma 12B IT", D_TRANSLATE, 2_000, TI, TRANSLATE_HF,
             "Gemma 3-based translation model"),
    _weights("translategemma-27b-it", "TranslateGemma 27B IT", D_TRANSLATE, 2_000, TI, TRANSLATE_HF,
             "Gemma 3-based translation model", MID),
    # Gemma 4 (the Gemini API hosts gemma-4-31b-it and gemma-4-26b-a4b-it)
    _weights("gemma-4-e2b", "Gemma 4 E2B", D_G4, 128_000, TIAV, G4_CARD, "small Gemma 4 E2B pretrained model"),
    _weights("gemma-4-e2b-it", "Gemma 4 E2B IT", D_G4, 128_000, TIAV, G4_CARD, "small Gemma 4 E2B instruction-tuned model"),
    _weights("gemma-4-e4b", "Gemma 4 E4B", D_G4, 128_000, TIAV, G4_CARD, "small Gemma 4 E4B pretrained model"),
    _weights("gemma-4-e4b-it", "Gemma 4 E4B IT", D_G4, 128_000, TIAV, G4_CARD, "small Gemma 4 E4B instruction-tuned model"),
    _weights("gemma-4-12b", "Gemma 4 12B", D_G4_12B, 256_000, TIAV, G4_CARD, "encoder-free Gemma 4 12B Unified pretrained model"),
    _weights("gemma-4-12b-it", "Gemma 4 12B IT", D_G4_12B, 256_000, TIAV, G4_CARD,
             "encoder-free Gemma 4 12B Unified instruction-tuned model"),
    _weights("gemma-4-26b-a4b", "Gemma 4 26B A4B", D_G4, 256_000, TIV, G4_CARD,
             "Gemma 4 mixture-of-experts pretrained model", MID),
    _api_and_weights("gemma-4-26b-a4b-it", "Gemma 4 26B A4B IT", "gemma-4-26b-a4b-it", D_G4, 256_000, TIV, G4_CARD,
                     "Gemma 4 mixture-of-experts instruction-tuned model, also hosted on the Gemini API", MID),
    _weights("gemma-4-31b", "Gemma 4 31B", D_G4, 256_000, TIV, G4_CARD, "largest Gemma 4 dense pretrained model", MID),
    _api_and_weights("gemma-4-31b-it", "Gemma 4 31B IT", "gemma-4-31b-it", D_G4, 256_000, TIV, G4_CARD,
                     "largest Gemma 4 dense instruction-tuned model, also hosted on the Gemini API", MID),
    _weights("diffusiongemma-26b-a4b-it", "DiffusionGemma 26B A4B IT", D_DIFF, 256_000, TIV, DIFF_HF,
             "experimental text-diffusion model built on the Gemma 4 26B A4B architecture", MID),
)


# --- Scores --------------------------------------------------------------------------------------
def _setup(*pairs: tuple[str, str]) -> tuple[SetupDetail, ...]:
    return tuple(SetupDetail(label=label, value=value) for label, value in pairs)


def _score(model_id: str, benchmark_id: str, value: float, src: SourceReference, *pairs: tuple[str, str]) -> BenchmarkScore:
    return BenchmarkScore(model_id=model_id, benchmark_id=benchmark_id, value=value, setup=_setup(*pairs), source=src)


def _table(
    model_ids: tuple[str, ...],
    rows: tuple[tuple[str, tuple[tuple[str, str], ...], tuple[float | None, ...]], ...],
    src: SourceReference,
) -> tuple[BenchmarkScore, ...]:
    """One score per (model, row); `None` cells are skipped."""
    return tuple(
        _score(model_id, benchmark_id, value, src, *setup)
        for benchmark_id, setup, values in rows
        for model_id, value in zip(model_ids, values, strict=True)
        if value is not None
    )


def _shots(value: str) -> tuple[tuple[str, str], ...]:
    return (("Shots", value),)


NOT_STATED = _shots("Not stated on the model card")
PT_TABLE = ("Table", "Pre-trained model results")

# Gemma 1 and RecurrentGemma model cards share one pretrained benchmark layout.
_G1_ROWS = (
    ("mmlu", (("Shots", "5-shot, top-1"),)),
    ("hellaswag", _shots("0-shot")),
    ("piqa", _shots("0-shot")),
    ("boolq", _shots("0-shot")),
    ("winogrande", (("Metric", "Partial score"),)),
    ("arc-challenge", NOT_STATED),
    ("triviaqa", _shots("5-shot")),
    ("natural-questions", _shots("5-shot")),
    ("humaneval", (("Metric", "pass@1"),)),
    ("mbpp", _shots("3-shot")),
    ("gsm8k", (("Metric", "maj@1"),)),
    ("math", _shots("4-shot")),
    ("agieval", NOT_STATED),
)


def _g1_layout(model_id: str, values: tuple[float, ...], src: SourceReference) -> tuple[BenchmarkScore, ...]:
    return tuple(
        _score(model_id, bench, value, src, *setup) for (bench, setup), value in zip(_G1_ROWS, values, strict=True)
    )


_G2_REPORT_2B = "Gemma 2 report Table 13: "
G2_IT = ("Table", "Gemma 2 report Table 17, pre-trained vs instruction-tuned")
G3_IT = ("Variant", "Instruction-tuned results table")
G3_PT = ("Variant", "Pre-trained results table")
G4_IT = ("Variant", "Instruction-tuned; shots and thinking mode not stated on the model card")
G3N_IT = ("Variant", "Instruction-tuned results table")
G3N_PT = ("Variant", "Pre-trained results table")

G3_IT_IDS = ("gemma-3-1b-it", "gemma-3-4b-it", "gemma-3-12b-it", "gemma-3-27b-it")
G3_PT_IDS = ("gemma-3-1b-pt", "gemma-3-4b-pt", "gemma-3-12b-pt", "gemma-3-27b-pt")
G4_IT_IDS = ("gemma-4-31b-it", "gemma-4-26b-a4b-it", "gemma-4-12b-it", "gemma-4-e4b-it", "gemma-4-e2b-it")

# T5Gemma model card (PT): columns 2B-2B, 9B-2B, 9B-9B, S-S, B-B, L-L, ML-ML, XL-XL; cells are PrefixLM/UL2.
_T5G_COLUMNS = ("2b-2b", "9b-2b", "9b-9b", "s-s", "b-b", "l-l", "ml-ml", "xl-xl")
_T5G_ROWS = (
    ("mmlu", "5-shot, top-1", ((46.8, 50.4), (60.3, 64.8), (71.3, 72.1), (24.7, 25.2), (24.8, 25.7), (27.3, 27.5), (27.3, 29.1), (34.8, 36.6))),
    ("hellaswag", "10-shot", ((74.9, 74.0), (75.7, 74.3), (81.0, 82.5), (30.9, 30.5), (40.5, 38.6), (57.3, 54.9), (65.4, 64.5), (68.9, 69.0))),
    ("piqa", "0-shot", ((79.0, 78.8), (78.3, 78.2), (81.1, 82.4), (62.8, 61.5), (67.0, 66.2), (71.2, 70.9), (74.3, 75.5), (76.2, 78.0))),
    ("boolq", "0-shot", ((75.6, 77.5), (84.6, 85.1), (85.6, 87.0), (53.1, 61.1), (52.3, 49.6), (62.2, 62.3), (62.6, 61.7), (69.9, 68.0))),
    ("winogrande", "partial score", ((69.5, 69.8), (68.1, 58.8), (78.7, 78.2), (52.0, 50.0), (53.9, 51.6), (58.1, 56.7), (64.6, 62.4), (64.7, 65.1))),
    ("arc-challenge", "25-shot", ((52.0, 53.5), (59.9, 59.6), (65.0, 66.5), (23.0, 23.4), (25.1, 25.7), (32.7, 31.5), (41.4, 40.4), (46.5, 45.9))),
    ("triviaqa", "5-shot", ((51.2, 51.1), (66.2, 58.3), (75.2, 73.3), (3.2, 3.3), (7.2, 5.9), (19.4, 15.9), (33.2, 25.4), (41.0, 34.3))),
    ("natural-questions", "5-shot", ((28.4, 28.3), (37.1, 33.9), (43.1, 44.0), (7.1, 7.7), (10.8, 10.9), (15.6, 15.3), (21.5, 19.6), (23.7, 21.8))),
    ("humaneval", "pass@1", ((27.4, 28.0), (33.5, 22.0), (40.2, 37.2), (0.6, 0.0), (3.7, 1.8), (12.8, 8.5), (17.1, 15.9), (23.2, 19.5))),
    ("mbpp", "3-shot", ((37.4, 36.4), (43.4, 38.6), (55.6, 55.2), (1.4, 0.0), (4.6, 3.4), (15.0, 11.8), (27.0, 24.6), (30.0, 28.0))),
    ("gsm8k", "5-shot, maj@1", ((41.7, 35.8), (48.7, 39.7), (72.8, 74.0), (2.0, 0.8), (2.2, 1.5), (6.6, 4.1), (13.7, 17.5), (25.8, 22.4))),
    ("math-500", "4-shot", ((24.2, 20.4), (23.6, 18.4), (37.8, 39.2), (1.0, 1.2), (1.8, 2.4), (5.0, 4.8), (11.0, 12.0), (15.6, 12.4))),
    ("agieval", "3-5-shot", ((35.0, 37.0), (43.6, 45.7), (53.1, 56.4), (20.8, 21.4), (21.8, 21.3), (22.5, 23.0), (23.4, 24.5), (28.0, 27.4))),
)
T5G_SCORES = tuple(
    _score(f"t5gemma-{column}-{objective}", bench, pair[index], T5G_HF, ("Setup", setup), PT_TABLE)
    for bench, setup, pairs in _T5G_ROWS
    for column, pair in zip(_T5G_COLUMNS, pairs, strict=True)
    for index, objective in enumerate(("prefixlm", "ul2"))
)

SCORES: tuple[BenchmarkScore, ...] = (
    # Gemma 1 pretrained (model card)
    *_g1_layout("gemma-2b", (42.3, 71.4, 77.3, 69.4, 65.4, 42.1, 53.2, 12.5, 22.0, 29.2, 17.7, 11.8, 24.2), G1_CARD),
    *_g1_layout("gemma-7b", (64.3, 81.2, 81.2, 83.2, 72.3, 53.2, 63.4, 23.0, 32.3, 44.4, 46.4, 24.3, 41.7), G1_CARD),
    # RecurrentGemma pretrained (model cards)
    *_g1_layout("recurrentgemma-2b", (38.4, 71.0, 78.5, 71.3, 67.8, 42.3, 52.5, 11.5, 21.3, 28.8, 13.4, 11.0, 23.8), RG2_HF),
    *_g1_layout("recurrentgemma-9b", (60.5, 80.4, 81.3, 80.3, 73.6, 52.0, 70.5, 21.7, 31.1, 42.0, 42.6, 23.8, 39.3), RG9_HF),
    # CodeGemma (model cards; metric not stated there) and CodeGemma report Table 5 (math)
    *_table(
        ("codegemma-2b", "codegemma-7b", "codegemma-7b-it"),
        (
            ("humaneval", (("Metric", "Pass rate as listed on the model card; shots not stated"),), (31.1, 44.5, 56.1)),
            ("mbpp", (("Metric", "Pass rate as listed on the model card; shots not stated"),), (43.6, 56.2, 54.2)),
        ),
        CG_HF,
    ),
    _score("codegemma-1-1-2b", "humaneval", 37.8, CG11_HF, ("Metric", "Pass rate as listed on the model card; shots not stated")),
    _score("codegemma-1-1-2b", "mbpp", 49.2, CG11_HF, ("Metric", "Pass rate as listed on the model card; shots not stated")),
    _score("codegemma-1-1-7b-it", "humaneval", 60.4, CG11_HF, ("Metric", "Pass rate as listed on the model card; shots not stated")),
    _score(
        "codegemma-1-1-7b-it", "mbpp", 55.6, CG11_HF,
        ("Metric", "Pass rate as listed on the model card; shots not stated"),
        ("Also reported", "55.2 (CodeGemma report Table 3)"),
    ),
    *_table(
        ("codegemma-7b", "codegemma-7b-it", "codegemma-1-1-7b-it"),
        (
            ("gsm8k", (("Table", "CodeGemma report Table 5, 7B math results; shots not stated"),), (44.2, 41.2, 47.3)),
            ("math", (("Table", "CodeGemma report Table 5, 7B math results; shots not stated"),), (19.9, 20.9, 22.3)),
        ),
        CG_REPORT,
    ),
    # Gemma 2 pretrained (model card); 2B also appears with slightly different values in report Table 13
    *_table(
        ("gemma-2-9b", "gemma-2-27b"),
        (
            ("mmlu", _shots("5-shot, top-1"), (71.3, 75.2)),
            ("hellaswag", _shots("10-shot"), (81.9, 86.4)),
            ("piqa", _shots("0-shot"), (81.7, 83.2)),
            ("boolq", _shots("0-shot"), (84.2, 84.8)),
            ("winogrande", (("Metric", "Partial score"),), (80.6, 83.7)),
            ("arc-challenge", _shots("25-shot"), (68.4, 71.4)),
            ("triviaqa", _shots("5-shot"), (76.6, 83.7)),
            ("natural-questions", _shots("5-shot"), (29.2, 34.5)),
            ("humaneval", (("Metric", "pass@1"),), (40.2, 51.8)),
            ("mbpp", _shots("3-shot"), (52.4, 62.6)),
            ("gsm8k", _shots("5-shot, maj@1"), (68.6, 74.0)),
            ("math", _shots("4-shot"), (36.6, 42.3)),
            ("agieval", _shots("3-5-shot"), (52.8, 55.1)),
        ),
        G2_CARD,
    ),
    _score("gemma-2-9b", "drop", 69.4, G2_CARD, ("Shots", "3-shot, F1")),
    _score("gemma-2-27b", "drop", 72.2, G2_CARD, ("Shots", "3-shot, F1"), ("Also reported", "74.2 (Gemma 2 report Table 13)")),
    *(
        _score("gemma-2-2b", bench, value, G2_CARD, setup, ("Also reported", f"{_G2_REPORT_2B}{also}"))
        for bench, value, setup, also in (
            ("mmlu", 51.3, ("Shots", "5-shot, top-1"), "52.2"),
            ("hellaswag", 73.0, ("Shots", "10-shot"), "72.9"),
            ("piqa", 77.8, ("Shots", "0-shot"), "78.4"),
            ("boolq", 72.5, ("Shots", "0-shot"), "72.7"),
            ("winogrande", 70.9, ("Metric", "Partial score"), "71.3 (5-shot)"),
            ("arc-challenge", 55.4, ("Shots", "25-shot"), "55.7"),
            ("triviaqa", 59.4, ("Shots", "5-shot"), "60.4"),
            ("natural-questions", 16.7, ("Shots", "5-shot"), "17.1"),
            ("humaneval", 17.7, ("Metric", "pass@1"), "20.1"),
            ("mbpp", 29.6, ("Shots", "3-shot"), "30.2"),
            ("gsm8k", 23.9, ("Shots", "5-shot, maj@1"), "24.3"),
            ("math", 15.0, ("Shots", "4-shot"), "16.0"),
            ("agieval", 30.6, ("Shots", "3-5-shot"), "31.5"),
            ("drop", 52.0, ("Shots", "3-shot, F1"), "51.2"),
        )
    ),
    *_table(
        ("gemma-2-2b", "gemma-2-9b", "gemma-2-27b"),
        (("bbh", (("Shots", "3-shot, CoT"), ("Table", "Gemma 2 report Table 13")), (41.9, 68.2, 74.9)),),
        G2_REPORT,
    ),
    *_table(
        ("gemma-2-2b-it", "gemma-2-9b-it", "gemma-2-27b-it"),
        (
            ("mmlu", (G2_IT,), (56.1, 72.3, 76.2)),
            ("mbpp", (G2_IT,), (36.6, 59.2, 67.4)),
        ),
        G2_REPORT,
    ),
    # Gemma 3 (model card)
    *_table(
        G3_IT_IDS,
        (
            ("gpqa-diamond", (("Shots", "0-shot"), G3_IT), (19.2, 30.8, 40.9, 42.4)),
            ("simpleqa", (("Shots", "0-shot"), G3_IT), (2.2, 4.0, 6.3, 10.0)),
            ("bbh", (("Shots", "0-shot"), G3_IT), (39.1, 72.2, 85.7, 87.6)),
            ("ifeval", (("Shots", "0-shot"), G3_IT), (80.2, 90.2, 88.9, 90.4)),
            ("mmlu-pro", (("Shots", "0-shot"), G3_IT), (14.7, 43.6, 60.6, 67.5)),
            ("livecodebench", (("Shots", "0-shot"), G3_IT), (1.9, 12.6, 24.6, 29.7)),
            ("math", (("Shots", "0-shot"), G3_IT), (48.0, 75.6, 83.8, 89.0)),
            ("mbpp", (("Shots", "3-shot"), G3_IT), (35.2, 63.2, 73.0, 74.4)),
            ("humaneval", (("Shots", "0-shot"), G3_IT), (41.5, 71.3, 85.4, 87.8)),
            ("gsm8k", (("Shots", "0-shot"), G3_IT), (62.8, 89.2, 94.4, 95.9)),
        ),
        G3_CARD,
    ),
    *_table(
        G3_IT_IDS[1:],
        (
            ("mmmu", (("Split", "val"), G3_IT), (48.8, 59.6, 64.9)),
            ("docvqa", (("Split", "Not stated on the model card"), G3_IT), (75.8, 87.1, 86.6)),
            ("textvqa", (("Split", "Not stated on the model card"), G3_IT), (57.8, 67.7, 65.1)),
            ("ai2d", (("Split", "Not stated on the model card"), G3_IT), (74.8, 84.2, 84.5)),
            ("chartqa", (("Split", "Not stated on the model card"), G3_IT), (68.8, 75.7, 78.0)),
            ("mathvista", (("Split", "testmini"), G3_IT), (50.0, 62.9, 67.6)),
        ),
        G3_CARD,
    ),
    *_table(
        G3_PT_IDS,
        (
            ("hellaswag", (("Shots", "10-shot"), G3_PT), (62.3, 77.2, 84.2, 85.6)),
            ("boolq", (("Shots", "0-shot"), G3_PT), (63.2, 72.3, 78.8, 82.4)),
            ("piqa", (("Shots", "0-shot"), G3_PT), (73.8, 79.6, 81.8, 83.3)),
            ("triviaqa", (("Shots", "5-shot"), G3_PT), (39.8, 65.8, 78.2, 85.5)),
            ("natural-questions", (("Shots", "5-shot"), G3_PT), (9.48, 20.0, 31.4, 36.1)),
            ("arc-challenge", (("Shots", "25-shot"), G3_PT), (38.4, 56.2, 68.9, 70.6)),
            ("winogrande", (("Shots", "5-shot"), G3_PT), (58.2, 64.7, 74.3, 78.8)),
            ("bbh", (("Shots", "few-shot"), G3_PT), (28.4, 50.9, 72.6, 77.7)),
            ("drop", (("Shots", "1-shot"), G3_PT), (42.4, 60.1, 72.2, 77.2)),
            ("mgsm", (("Shots", "Not stated on the model card"), G3_PT), (2.04, 34.7, 64.3, 74.3)),
        ),
        G3_CARD,
    ),
    *_table(
        G3_PT_IDS[1:],
        (
            ("mmlu", (("Shots", "5-shot"), G3_PT), (59.6, 74.5, 78.6)),
            ("mmlu-pro", (("Shots", "5-shot, CoT"), G3_PT), (29.2, 45.3, 52.2)),
            ("agieval", (("Shots", "3-5-shot"), G3_PT), (42.1, 57.4, 66.2)),
            ("math", (("Shots", "4-shot"), G3_PT), (24.2, 43.3, 50.0)),
            ("gsm8k", (("Shots", "8-shot"), G3_PT), (38.4, 71.0, 82.6)),
            ("mbpp", (("Shots", "3-shot"), G3_PT), (46.0, 60.4, 65.6)),
            ("humaneval", (("Shots", "0-shot"), G3_PT), (36.0, 45.7, 48.8)),
            ("mmmu", (("Split", "pt"), G3_PT), (39.2, 50.3, 56.1)),
            ("docvqa", (("Split", "val"), G3_PT), (72.8, 82.3, 85.6)),
            ("textvqa", (("Split", "val"), G3_PT), (58.9, 66.5, 68.6)),
            ("ai2d", (("Split", "Not stated on the model card"), G3_PT), (63.2, 75.2, 79.0)),
            ("chartqa", (("Split", "Not stated on the model card"), G3_PT), (63.6, 74.7, 76.3)),
        ),
        G3_CARD,
    ),
    *_table(
        ("gemma-3-270m",),
        (
            ("hellaswag", (("Shots", "10-shot"), G3_PT), (40.9,)),
            ("boolq", (("Shots", "0-shot"), G3_PT), (61.4,)),
            ("piqa", (("Shots", "0-shot"), G3_PT), (67.7,)),
            ("triviaqa", (("Shots", "5-shot"), G3_PT), (15.4,)),
            ("arc-challenge", (("Shots", "25-shot"), G3_PT), (29.0,)),
            ("winogrande", (("Shots", "5-shot"), G3_PT), (52.0,)),
        ),
        G3_CARD,
    ),
    *_table(
        ("gemma-3-270m-it",),
        (
            ("hellaswag", (("Shots", "0-shot"), G3_IT), (37.7,)),
            ("piqa", (("Shots", "0-shot"), G3_IT), (66.2,)),
            ("arc-challenge", (("Shots", "0-shot"), G3_IT), (28.2,)),
            ("winogrande", (("Shots", "0-shot"), G3_IT), (52.3,)),
            ("bbh", (("Shots", "few-shot"), G3_IT), (26.7,)),
            ("ifeval", (("Shots", "0-shot"), G3_IT), (51.2,)),
        ),
        G3_CARD,
    ),
    # Gemma 3n (model card)
    *_table(
        ("gemma-3n-e2b", "gemma-3n-e4b"),
        (
            ("hellaswag", (("Shots", "10-shot"), G3N_PT), (72.2, 78.6)),
            ("boolq", (("Shots", "0-shot"), G3N_PT), (76.4, 81.6)),
            ("piqa", (("Shots", "0-shot"), G3N_PT), (78.9, 81.0)),
            ("triviaqa", (("Shots", "5-shot"), G3N_PT), (60.8, 70.2)),
            ("natural-questions", (("Shots", "5-shot"), G3N_PT), (15.5, 20.9)),
            ("arc-challenge", (("Shots", "25-shot"), G3N_PT), (51.7, 61.6)),
            ("winogrande", (("Shots", "5-shot"), G3N_PT), (66.8, 71.7)),
            ("bbh", (("Shots", "few-shot"), G3N_PT), (44.3, 52.9)),
            ("drop", (("Shots", "1-shot, token F1"), G3N_PT), (53.9, 60.8)),
        ),
        G3N_CARD,
    ),
    *_table(
        ("gemma-3n-e2b-it", "gemma-3n-e4b-it"),
        (
            ("mgsm", (("Shots", "0-shot"), G3N_IT), (53.1, 60.7)),
            ("gpqa-diamond", (("Shots", "0-shot"), ("Metric", "RelaxedAccuracy/accuracy"), G3N_IT), (24.8, 23.7)),
            ("aime-2025", (("Shots", "0-shot"), G3N_IT), (6.7, 11.6)),
            ("mmlu", (("Shots", "0-shot"), G3N_IT), (60.1, 64.9)),
            ("mbpp", (("Shots", "3-shot"), ("Metric", "pass@1"), G3N_IT), (56.6, 63.6)),
            ("humaneval", (("Shots", "0-shot"), ("Metric", "pass@1"), G3N_IT), (66.5, 75.0)),
            ("mmlu-pro", (("Shots", "0-shot"), G3N_IT), (40.5, 50.6)),
        ),
        G3N_CARD,
    ),
    *(
        _score(model_id, "livecodebench", value, G3N_CARD, ("Version", "LiveCodeBench v5, 0-shot, pass@1"), G3N_IT,
               ("Also reported", "13.2 (LiveCodeBench, 0-shot, pass@1)"))
        for model_id, value in (("gemma-3n-e2b-it", 18.6), ("gemma-3n-e4b-it", 25.7))
    ),
    # T5Gemma (model card, pretrained PrefixLM and UL2 checkpoints)
    *T5G_SCORES,
    # T5Gemma 2 (model card, pretrained)
    *_table(
        ("t5gemma-2-270m-270m", "t5gemma-2-1b-1b", "t5gemma-2-4b-4b"),
        (
            ("hellaswag", (("Shots", "10-shot"), PT_TABLE), (41.1, 62.9, 77.4)),
            ("boolq", (("Shots", "0-shot"), PT_TABLE), (57.4, 68.5, 79.3)),
            ("piqa", (("Shots", "0-shot"), PT_TABLE), (66.5, 74.3, 79.2)),
            ("triviaqa", (("Shots", "5-shot"), PT_TABLE), (14.8, 29.0, 53.1)),
            ("natural-questions", (("Shots", "5-shot"), PT_TABLE), (3.0, 8.9, 17.2)),
            ("arc-challenge", (("Shots", "25-shot"), PT_TABLE), (27.9, 41.0, 56.1)),
            ("winogrande", (("Shots", "5-shot"), PT_TABLE), (53.9, 60.8, 71.6)),
            ("bbh", (("Shots", "few-shot"), PT_TABLE), (22.9, 28.5, 43.7)),
            ("drop", (("Shots", "1-shot"), PT_TABLE), (39.4, 51.2, 66.7)),
            ("mmlu-pro", (("Shots", "5-shot, CoT"), PT_TABLE), (10.6, 16.1, 33.2)),
            ("agieval", (("Shots", "3-5-shot"), PT_TABLE), (20.9, 23.8, 41.1)),
            ("math", (("Shots", "4-shot"), PT_TABLE), (1.5, 4.5, 21.2)),
            ("gsm8k", (("Shots", "8-shot"), PT_TABLE), (1.7, 9.1, 44.0)),
            ("mbpp", (("Shots", "3-shot"), PT_TABLE), (5.6, 25.2, 44.8)),
            ("humaneval", (("Shots", "0-shot"), PT_TABLE), (4.3, 15.2, 30.5)),
            ("mgsm", (("Shots", "Not stated on the model card"), PT_TABLE), (1.8, 8.9, 42.1)),
            ("mmmu", (("Split", "pt"), PT_TABLE), (22.7, 28.4, 39.4)),
            ("docvqa", (("Split", "val"), PT_TABLE), (41.6, 66.6, 74.7)),
            ("textvqa", (("Split", "val"), PT_TABLE), (34.1, 53.1, 58.4)),
            ("ai2d", (("Split", "Not stated on the model card"), PT_TABLE), (26.5, 44.8, 61.6)),
            ("chartqa", (("Split", "Not stated on the model card"), PT_TABLE), (29.2, 50.2, 66.0)),
        ),
        T5G2_HF,
    ),
    *(
        _score(model_id, "ruler", v32, T5G2_HF, ("Context length", "32K"), PT_TABLE, ("Also reported", f"{v128} (RULER 128K)"))
        for model_id, v32, v128 in (
            ("t5gemma-2-270m-270m", 57.3, 25.5),
            ("t5gemma-2-1b-1b", 69.2, 35.1),
            ("t5gemma-2-4b-4b", 81.7, 57.6),
        )
    ),
    # VaultGemma (model card, pretrained)
    *_table(
        ("vaultgemma-1b",),
        (
            ("hellaswag", (("Shots", "10-shot"), PT_TABLE), (39.09,)),
            ("boolq", (("Shots", "0-shot"), PT_TABLE), (62.04,)),
            ("piqa", (("Shots", "0-shot"), PT_TABLE), (68.00,)),
            ("triviaqa", (("Shots", "5-shot"), PT_TABLE), (11.24,)),
            ("arc-challenge", (("Shots", "25-shot"), PT_TABLE), (26.45,)),
        ),
        VAULT_HF,
    ),
    # Gemma 4 (model card, instruction-tuned)
    *_table(
        G4_IT_IDS,
        (
            ("mmlu-pro", (G4_IT,), (85.2, 82.6, 77.2, 69.4, 60.0)),
            ("aime-2026", (G4_IT, ("Tools", "No tools")), (89.2, 88.3, 77.5, 42.5, 37.5)),
            ("livecodebench", (G4_IT, ("Version", "LiveCodeBench v6")), (80.0, 77.1, 72.0, 52.0, 44.0)),
            ("gpqa-diamond", (G4_IT,), (84.3, 82.3, 78.8, 58.6, 43.4)),
            ("hle", (G4_IT, ("Tools", "No tools")), (19.5, 8.7, 5.2, None, None)),
            ("hle-tools", (G4_IT, ("Tools", "With search")), (26.5, 17.2, None, None, None)),
            ("mmmu-pro", (G4_IT,), (76.9, 73.8, 69.1, 52.6, 44.2)),
        ),
        G4_CARD,
    ),
    # DiffusionGemma (model card, instruction-tuned, Entropy Bound sampler)
    *_table(
        ("diffusiongemma-26b-a4b-it",),
        (
            ("mmlu-pro", (("Sampler", "Entropy Bound"),), (77.6,)),
            ("aime-2026", (("Sampler", "Entropy Bound"), ("Tools", "No tools")), (69.1,)),
            ("livecodebench", (("Sampler", "Entropy Bound"), ("Version", "LiveCodeBench v6")), (69.1,)),
            ("gpqa-diamond", (("Sampler", "Entropy Bound"),), (73.2,)),
            ("hle", (("Sampler", "Entropy Bound"), ("Tools", "No tools")), (11.0,)),
            ("hle-tools", (("Sampler", "Entropy Bound"), ("Tools", "With search")), (11.9,)),
            ("mmmu-pro", (("Sampler", "Entropy Bound"),), (54.3,)),
        ),
        DIFF_HF,
    ),
)

BENCHMARKS = ()
