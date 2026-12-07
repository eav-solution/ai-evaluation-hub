"""Google model history since 2022-11-30 (stage module; see history/__init__.py).

PaLM 2 / Codey on Vertex AI and Gemini API models, excluding the Gemma open-weight family
and image, audio, video, speech, embedding and Live-API-only models.
"""

from datetime import date

from app.model_benchmarks.builders import (
    not_reported_pricing,
    reported_pricing,
    source,
)
from app.model_benchmarks.history.benchmarks import (
    GK,
    PROVIDER_SETUP,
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

FRONTIER = ModelTier.FRONTIER
MID = ModelTier.MID_RANGE
LITE = ModelTier.LITE

T = Modality.TEXT
I = Modality.IMAGE  # noqa: E741
A = Modality.AUDIO
V = Modality.VIDEO
P = Modality.PDF
TEXT = (T,)
TIAV = (T, I, A, V)
TIAVP = (T, I, A, V, P)


def _src(title: str, publisher: str, url: str, published_at: date | None) -> SourceReference:
    return source(title, publisher, "google", url, published_at, verified_at=STAGE_DATE)


# --- Sources ----------------------------------------------------------------------------------
VERTEX_RELNOTES = _src(
    "Generative AI on Vertex AI release notes archive", "Google Cloud",
    "https://docs.cloud.google.com/vertex-ai/generative-ai/docs/release-notes-archive", None,
)
VERTEX_VERSIONS = _src(
    "Model versions and lifecycle", "Google Cloud",
    "https://docs.cloud.google.com/vertex-ai/generative-ai/docs/learn/model-versions", None,
)
GEMINI_CHANGELOG = _src(
    "Gemini API release notes", "Google", "https://aistudio.google.com/docs/changelog", None
)
GEMINI_PRICING = _src(
    "Gemini Developer API pricing", "Google", "https://aistudio.google.com/docs/pricing", None
)
G1_DEVELOPERS = _src(
    "It's time for developers and enterprises to build with Gemini Pro", "Google",
    "https://blog.google/technology/ai/gemini-api-developers-cloud/", date(2023, 12, 13),
)
G1_REPORT = _src(
    "Gemini: A Family of Highly Capable Multimodal Models (arXiv 2312.11805v5)", "Google",
    "https://arxiv.org/html/2312.11805v5", date(2023, 12, 19),
)
G1_ULTRA_VERTEX = _src(
    "Gemini on Vertex AI expands", "Google Cloud",
    "https://cloud.google.com/blog/products/ai-machine-learning/gemini-on-vertex-ai-expands",
    date(2024, 2, 16),
)
G15_IO = _src(
    "Gemini 1.5 Pro updates, 1.5 Flash debut and 2 new Gemma models", "Google",
    "https://blog.google/technology/developers/gemini-gemma-developer-updates-may-2024/",
    date(2024, 5, 14),
)
G15_REPORT = _src(
    "Gemini 1.5: Unlocking multimodal understanding across millions of tokens of context "
    "(arXiv 2403.05530v5)",
    "Google", "https://arxiv.org/html/2403.05530v5", date(2024, 3, 8),
)
G15_002 = _src(
    "Updated production-ready Gemini models, reduced 1.5 Pro pricing, increased rate limits, "
    "and more",
    "Google",
    "https://developers.googleblog.com/en/updated-production-ready-gemini-models-reduced-15-pro-"
    "pricing-increased-rate-limits-and-more/",
    date(2024, 9, 24),
)
G15_FLASH_8B = _src(
    "Gemini 1.5 Flash-8B is now production ready", "Google",
    "https://developers.googleblog.com/en/gemini-15-flash-8b-is-now-generally-available-for-use/",
    date(2024, 10, 3),
)
G20_DEVELOPERS_DEC = _src(
    "The next chapter of the Gemini era for developers", "Google",
    "https://developers.googleblog.com/en/the-next-chapter-of-the-gemini-era-for-developers/",
    date(2024, 12, 11),
)
G20_FEB = _src(
    "Gemini 2.0 is now available to everyone", "Google",
    "https://blog.google/technology/google-deepmind/gemini-model-updates-february-2025/",
    date(2025, 2, 5),
)
G20_FLASH_FAMILY = _src(
    "Start building with Gemini 2.0 Flash and Flash-Lite", "Google",
    "https://developers.googleblog.com/en/start-building-with-the-gemini-2-0-flash-family/",
    date(2025, 2, 25),
)
G20_FLASH_CARD = _src(
    "Gemini 2.0 Flash model card", "Google DeepMind",
    "https://storage.googleapis.com/deepmind-media/Model-Cards/Gemini-2-0-Flash-Model-Card.pdf",
    date(2025, 4, 15),
)
G20_FLASH_PAGE = _src(
    "Gemini 2.0 Flash model page", "Google", "https://aistudio.google.com/docs/models/gemini-2.0-flash",
    None,
)
G20_FLASH_LITE_PAGE = _src(
    "Gemini 2.0 Flash-Lite model page", "Google",
    "https://aistudio.google.com/docs/models/gemini-2.0-flash-lite", None,
)
G25_PRO_EXP = _src(
    "Gemini 2.5: Our most intelligent AI model", "Google",
    "https://blog.google/technology/google-deepmind/gemini-model-thinking-updates-march-2025/",
    date(2025, 3, 25),
)
G25_PRO_BILLING = _src(
    "Start building with Gemini 2.5 Pro", "Google",
    "https://blog.google/products-and-platforms/products/gemini/gemini-preview-model-billing-update/",
    date(2025, 4, 4),
)
G25_PRO_IO = _src(
    "Gemini 2.5 Pro Preview: even better coding performance", "Google",
    "https://developers.googleblog.com/en/gemini-2-5-pro-io-improved-coding-performance/",
    date(2025, 5, 6),
)
G25_GA = _src(
    "Gemini 2.5: Updates to our family of thinking models", "Google",
    "https://developers.googleblog.com/en/gemini-2-5-thinking-model-updates/", date(2025, 6, 17),
)
G25_REPORT = _src(
    "Gemini 2.5: Pushing the Frontier with Advanced Reasoning, Multimodality, Long Context, and Next "
    "Generation Agentic Capabilities (arXiv 2507.06261v6)",
    "Google", "https://arxiv.org/html/2507.06261v6", date(2025, 7, 7),
)
G25_PRO_PAGE = _src(
    "Gemini 2.5 Pro model page", "Google", "https://aistudio.google.com/docs/models/gemini-2.5-pro", None
)
G25_FLASH_PAGE = _src(
    "Gemini 2.5 Flash model page", "Google", "https://aistudio.google.com/docs/models/gemini-2.5-flash",
    None,
)
G25_FLASH_LITE_PAGE = _src(
    "Gemini 2.5 Flash-Lite model page", "Google",
    "https://aistudio.google.com/docs/models/gemini-2.5-flash-lite", None,
)
G25_FLASH_CARD = _src(
    "Gemini 2.5 Flash - Model Card", "Google DeepMind",
    "https://storage.googleapis.com/deepmind-media/Model-Cards/Gemini-2-5-Flash-Model-Card.pdf",
    None,
)
G25_FLASH_LITE_CARD = _src(
    "Gemini 2.5 Flash-Lite model card", "Google DeepMind",
    "https://storage.googleapis.com/deepmind-media/Model-Cards/Gemini-2-5-Flash-Lite-Model-Card.pdf",
    date(2025, 9, 26),
)
G25_FLASH_LITE_GA = _src(
    "Gemini 2.5 Flash-Lite is now stable and generally available", "Google",
    "https://developers.googleblog.com/en/gemini-25-flash-lite-is-now-stable-and-generally-available/",
    date(2025, 7, 22),
)
G25_SEPTEMBER = _src(
    "Continuing to bring you our latest models, with an improved Gemini 2.5 Flash and Flash-Lite "
    "release",
    "Google",
    "https://developers.googleblog.com/en/continuing-to-bring-you-our-latest-models-with-an-improved-"
    "gemini-2-5-flash-and-flash-lite-release/",
    date(2025, 9, 25),
)
G25_COMPUTER_USE_BLOG = _src(
    "Introducing the Gemini 2.5 Computer Use model", "Google",
    "https://blog.google/technology/google-deepmind/gemini-computer-use-model/", date(2025, 10, 7),
)
G25_COMPUTER_USE_PAGE = _src(
    "Gemini 2.5 Computer Use Preview model page", "Google",
    "https://aistudio.google.com/docs/models/gemini-2.5-computer-use-preview-10-2025", None,
)
ROBOTICS_ER_15_PAGE = _src(
    "Gemini Robotics-ER 1.5 model page", "Google",
    "https://aistudio.google.com/docs/models/gemini-robotics-er-1.5-preview", None,
)
ROBOTICS_ER_16_PAGE = _src(
    "Gemini Robotics-ER 1.6 model page", "Google",
    "https://aistudio.google.com/docs/models/gemini-robotics-er-1.6-preview", None,
)
ROBOTICS_ER_16_CARD = _src(
    "Gemini Robotics-ER 1.6 model card", "Google DeepMind",
    "https://deepmind.google/models/model-cards/gemini-robotics-er-1-6/", date(2026, 4, 20),
)
ROBOTICS_ER_2_CARD = _src(
    "Gemini Robotics-ER 2 model card", "Google DeepMind",
    "https://deepmind.google/models/model-cards/gemini-robotics-er-2/", date(2026, 7, 30),
)
G3_LAUNCH = _src(
    "A new era of intelligence with Gemini 3", "Google", "https://blog.google/products/gemini/gemini-3/",
    date(2025, 11, 18),
)
G3_DEVELOPERS = _src(
    "Gemini 3 for developers: New reasoning, agentic capabilities", "Google",
    "https://blog.google/technology/developers/gemini-3-developers/", date(2025, 11, 18),
)
G3_PRO_PAGE = _src(
    "Gemini 3 Pro Preview model page", "Google",
    "https://aistudio.google.com/docs/models/gemini-3-pro-preview", None,
)
G3_FLASH_LAUNCH = _src(
    "Introducing Gemini 3 Flash", "Google", "https://blog.google/products/gemini/gemini-3-flash/",
    date(2025, 12, 17),
)
G3_FLASH_PAGE = _src(
    "Gemini 3 Flash Preview model page", "Google",
    "https://aistudio.google.com/docs/models/gemini-3-flash-preview", None,
)
G31_PRO_CARD = _src(
    "Gemini 3.1 Pro model card", "Google DeepMind",
    "https://deepmind.google/models/model-cards/gemini-3-1-pro/", date(2026, 2, 19),
)
G31_FLASH_LITE_CARD = _src(
    "Gemini 3.1 Flash-Lite model card", "Google DeepMind",
    "https://deepmind.google/models/model-cards/gemini-3-1-flash-lite/", date(2026, 3, 3),
)
G35_FLASH_CARD = _src(
    "Gemini 3.5 Flash model card", "Google DeepMind",
    "https://deepmind.google/models/model-cards/gemini-3-5-flash/", date(2026, 5, 19),
)
G35_FLASH_LITE_CARD = _src(
    "Gemini 3.5 Flash-Lite model card", "Google DeepMind",
    "https://deepmind.google/models/model-cards/gemini-3-5-flash-lite/", date(2026, 7, 21),
)
G36_FLASH_CARD = _src(
    "Gemini 3.6 Flash model card", "Google DeepMind",
    "https://deepmind.google/models/model-cards/gemini-3-6-flash/", date(2026, 7, 21),
)
G37_FLASH_LAUNCH = _src(
    "Gemini 3.7 Flash: our most intelligent workhorse model", "Google",
    "https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-3-7-flash/",
    date(2026, 8, 13),
)
G37_FLASH_CARD = _src(
    "Gemini 3.7 Flash model card", "Google DeepMind",
    "https://deepmind.google/models/model-cards/gemini-3-7-flash/", date(2026, 8, 13),
)
G38_FLASH_LAUNCH = _src(
    "Introducing Gemini 3.8 Flash and 3.8 Flash Cyber", "Google",
    "https://blog.google/innovation-and-ai/models-and-research/gemini-models/3-8-flash-and-3-8-flash-cyber/",
    date(2026, 9, 2),
)
G38_FLASH_CARD = _src(
    "Gemini 3.8 Flash model card", "Google DeepMind",
    "https://deepmind.google/models/model-cards/gemini-3-8-flash/", date(2026, 9, 2),
)
G4_ARGON_LAUNCH = _src(
    "Gemini 4 Argon: Built to solve your hardest problems", "Google",
    "https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-4-argon/",
    date(2026, 10, 13),
)
G4_ARGON_CARD = _src(
    "Gemini 4 Argon model card", "Google DeepMind",
    "https://deepmind.google/models/model-cards/gemini-4-argon/", date(2026, 10, 13),
)

# --- Pricing notes ----------------------------------------------------------------------------
NO_SNAPSHOT = "the archived pricing page could not be retrieved (web.archive.org refused)"
PALM_PER_CHARACTER = (
    "Vertex AI priced PaLM 2 and Codey per 1,000 characters; the launch per-character price is "
    f"not reported here because {NO_SNAPSHOT}."
)
EXPERIMENTAL = "Experimental Gemini API model; the release note gives no price."


def _note(pricing: ModelPricing, note: str) -> ModelPricing:
    return pricing.model_copy(update={"note": note})


def _model(
    model_id: str,
    display_name: str,
    api_model_id: str | None,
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
        provider_id="google",
        tier=tier,
        tier_reason=tier_reason,
        release_date=release_date,
        context_window_tokens=context_window_tokens,
        input_modalities=input_modalities,
        output_modalities=TEXT,
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=pricing,
        specification_source=specification_source,
        verified_at=STAGE_DATE,
        archived_at=STAGE_DATE,
    )


def _palm(model_id, display_name, api_model_id, tier, tier_reason, released, context=None, note=None):
    return _model(
        model_id, display_name, api_model_id, tier, tier_reason, released, context, TEXT,
        not_reported_pricing(VERTEX_RELNOTES, note or PALM_PER_CHARACTER), VERTEX_RELNOTES,
    )


MODELS: tuple[ModelRecord, ...] = (
    # --- PaLM 2 and Codey on Vertex AI (2023) -----------------------------------------------
    _palm(
        "text-bison", "PaLM 2 for Text (text-bison)", "text-bison", FRONTIER,
        "Google's PaLM 2 text model on Vertex AI at release (preview May 10, 2023, GA June 7, 2023), "
        "its top generally available text model until text-unicorn.",
        date(2023, 5, 10),
        note=PALM_PER_CHARACTER
        + " Release notes record a cut to $0.0005 per 1,000 input and output characters on "
        "September 1, 2023.",
    ),
    _palm(
        "chat-bison", "PaLM 2 for Chat (chat-bison)", "chat-bison", FRONTIER,
        "Google's PaLM 2 chat model on Vertex AI at release (preview May 10, 2023, GA July 10, 2023).",
        date(2023, 5, 10),
    ),
    _palm(
        "code-bison", "Codey for Code Generation (code-bison)", "code-bison", FRONTIER,
        "Bison-size Codey code-generation model at release (Codey APIs GA June 29, 2023).",
        date(2023, 6, 29), 6144,
    ),
    _palm(
        "codechat-bison", "Codey for Code Chat (codechat-bison)", "codechat-bison", FRONTIER,
        "Bison-size Codey code-chat model at release (Codey APIs GA June 29, 2023).",
        date(2023, 6, 29), 6144,
    ),
    _palm(
        "code-gecko", "Codey for Code Completion (code-gecko)", "code-gecko", LITE,
        "Small Gecko-size code-completion model at release (Codey APIs GA June 29, 2023; the "
        "lifecycle page lists May 2023).",
        date(2023, 6, 29),
    ),
    _palm(
        "text-unicorn", "PaLM 2 for Text (text-unicorn)", "text-unicorn", FRONTIER,
        "Largest PaLM 2 for Text size at release (GA November 30, 2023), positioned above text-bison "
        "for complex reasoning tasks.",
        date(2023, 11, 30),
    ),
    _palm(
        "text-bison-002", "PaLM 2 for Text (text-bison@002)", "text-bison@002", MID,
        "Second stable text-bison version at release (December 6, 2023), below text-unicorn in the "
        "PaLM 2 lineup.",
        date(2023, 12, 6),
    ),
    _palm(
        "chat-bison-002", "PaLM 2 for Chat (chat-bison@002)", "chat-bison@002", MID,
        "Second stable chat-bison version at release (December 6, 2023), below text-unicorn in the "
        "PaLM 2 lineup.",
        date(2023, 12, 6),
    ),
    _palm(
        "code-bison-002", "Codey for Code Generation (code-bison@002)", "code-bison@002", MID,
        "Second stable code-bison version at release (December 6, 2023), a week before Gemini Pro.",
        date(2023, 12, 6),
    ),
    _palm(
        "codechat-bison-002", "Codey for Code Chat (codechat-bison@002)", "codechat-bison@002", MID,
        "Second stable codechat-bison version at release (December 6, 2023), a week before Gemini Pro.",
        date(2023, 12, 6),
    ),
    # --- Gemini 1.0 ----------------------------------------------------------------------------
    _model(
        "gemini-1-0-pro-001", "Gemini 1.0 Pro 001", "gemini-1.0-pro-001", MID,
        "Middle tier of the Gemini 1.0 family (Ultra, Pro, Nano) at release; launched December 13, "
        "2023 as gemini-pro in the Gemini API and Vertex AI preview; Vertex lists gemini-1.0-pro-001 "
        "GA on February 15, 2024.",
        date(2023, 12, 13), 32_000, TEXT,
        not_reported_pricing(
            G1_DEVELOPERS,
            "Free within limits at launch; the post says a charge per 1,000 characters or per image "
            "follows general availability, with figures shown only in an image.",
        ),
        G1_DEVELOPERS,
    ),
    _model(
        "gemini-1-0-pro-vision-001", "Gemini 1.0 Pro Vision 001", "gemini-1.0-pro-vision-001", MID,
        "Gemini Pro's text-and-image endpoint at release (gemini-pro-vision, December 13, 2023); "
        "Vertex lists gemini-1.0-pro-vision-001 GA on February 15, 2024.",
        date(2023, 12, 13), None, (T, I),
        not_reported_pricing(
            G1_DEVELOPERS,
            "Free within limits at launch; the post says a charge per 1,000 characters or per image "
            "follows general availability, with figures shown only in an image.",
        ),
        G1_DEVELOPERS,
    ),
    _model(
        "gemini-1-0-pro-002", "Gemini 1.0 Pro 002", "gemini-1.0-pro-002", MID,
        "Updated Gemini 1.0 Pro version at release (Vertex AI, April 9, 2024), below Gemini 1.0 Ultra "
        "and the Gemini 1.5 Pro preview.",
        date(2024, 4, 9), None, TEXT,
        not_reported_pricing(VERTEX_VERSIONS, f"Vertex AI per-character pricing; {NO_SNAPSHOT}."),
        VERTEX_VERSIONS,
    ),
    _model(
        "gemini-1-0-ultra", "Gemini 1.0 Ultra", None, FRONTIER,
        "Google's most capable model for complex tasks at release; generally available on Vertex AI "
        "to allowlisted customers from February 2024 (no public model id was given).",
        date(2024, 2, 16), None, (T, I),
        not_reported_pricing(G1_ULTRA_VERTEX, "Allowlist-only access; the announcement gives no price."),
        G1_ULTRA_VERTEX,
    ),
    # --- Gemini 1.5 ----------------------------------------------------------------------------
    _model(
        "gemini-1-5-pro-001", "Gemini 1.5 Pro 001", "gemini-1.5-pro-001", FRONTIER,
        "Google's most capable generally available Gemini model at release (GA May 23, 2024; "
        "previewed from May 14, 2024).",
        date(2024, 5, 23), 1_000_000, TIAV,
        not_reported_pricing(G15_IO, f"The announcement links to the price pages without figures; {NO_SNAPSHOT}."),
        G15_IO,
    ),
    _model(
        "gemini-1-5-flash-001", "Gemini 1.5 Flash 001", "gemini-1.5-flash-001", MID,
        "Lighter, faster companion to Gemini 1.5 Pro at release (GA May 23, 2024).",
        date(2024, 5, 23), 1_000_000, TIAV,
        not_reported_pricing(G15_IO, f"The announcement links to the price pages without figures; {NO_SNAPSHOT}."),
        G15_IO,
    ),
    _model(
        "gemini-1-5-pro-exp-0801", "Gemini 1.5 Pro Experimental 0801", "gemini-1.5-pro-exp-0801",
        FRONTIER, "Experimental version of Gemini 1.5 Pro, Google's top model line at release (August 1, 2024).",
        date(2024, 8, 1), None, TIAV, not_reported_pricing(GEMINI_CHANGELOG, EXPERIMENTAL), GEMINI_CHANGELOG,
    ),
    _model(
        "gemini-1-5-pro-exp-0827", "Gemini 1.5 Pro Experimental 0827", "gemini-1.5-pro-exp-0827",
        FRONTIER, "Experimental version of Gemini 1.5 Pro, Google's top model line at release (August 27, 2024).",
        date(2024, 8, 27), None, TIAV, not_reported_pricing(GEMINI_CHANGELOG, EXPERIMENTAL), GEMINI_CHANGELOG,
    ),
    _model(
        "gemini-1-5-flash-exp-0827", "Gemini 1.5 Flash Experimental 0827", "gemini-1.5-flash-exp-0827",
        MID, "Experimental version of Gemini 1.5 Flash, the mid tier at release (August 27, 2024).",
        date(2024, 8, 27), None, TIAV, not_reported_pricing(GEMINI_CHANGELOG, EXPERIMENTAL), GEMINI_CHANGELOG,
    ),
    _model(
        "gemini-1-5-flash-8b-exp-0827", "Gemini 1.5 Flash-8B Experimental 0827",
        "gemini-1.5-flash-8b-exp-0827", LITE,
        "Experimental Flash-8B, Google's smallest Gemini API model line at release (August 27, 2024).",
        date(2024, 8, 27), None, (T, A), not_reported_pricing(GEMINI_CHANGELOG, EXPERIMENTAL), GEMINI_CHANGELOG,
    ),
    _model(
        "gemini-1-5-flash-8b-exp-0924", "Gemini 1.5 Flash-8B Experimental 0924",
        "gemini-1.5-flash-8b-exp-0924", LITE,
        "Experimental Flash-8B update at release (September 24, 2024), replacing the 0827 experiment.",
        date(2024, 9, 24), None, (T, A), not_reported_pricing(GEMINI_CHANGELOG, EXPERIMENTAL), GEMINI_CHANGELOG,
    ),
    _model(
        "gemini-1-5-pro-002", "Gemini 1.5 Pro 002", "gemini-1.5-pro-002", FRONTIER,
        "Updated production Gemini 1.5 Pro at release (September 24, 2024), Google's top GA model then.",
        date(2024, 9, 24), 2_000_000, TIAV,
        not_reported_pricing(
            G15_002,
            "Dollar prices appear only in an image; the post announces 64% lower input and 52% lower "
            "output prices for prompts under 128K tokens effective October 1, 2024.",
        ),
        G25_REPORT,
    ),
    _model(
        "gemini-1-5-flash-002", "Gemini 1.5 Flash 002", "gemini-1.5-flash-002", MID,
        "Updated production Gemini 1.5 Flash at release (September 24, 2024), below 1.5 Pro.",
        date(2024, 9, 24), 1_000_000, TIAV,
        not_reported_pricing(G15_002, "The post gives no Flash dollar prices in text (pricing shown in an image)."),
        G25_REPORT,
    ),
    _model(
        "gemini-1-5-flash-8b-001", "Gemini 1.5 Flash-8B 001", "gemini-1.5-flash-8b-001", LITE,
        "Stable version of Google's smallest Gemini API model at release (October 3, 2024); the post "
        "uses the alias gemini-1.5-flash-8b.",
        date(2024, 10, 3), None, (T, A),
        reported_pricing(
            G15_FLASH_8B, 0.0375, 0.01, 0.15,
            "Gemini API price per 1 million tokens for prompts under 128K tokens",
        ),
        G15_FLASH_8B,
    ),
    # --- Gemini 2.0 ----------------------------------------------------------------------------
    _model(
        "gemini-2-0-flash-exp", "Gemini 2.0 Flash Experimental", "gemini-2.0-flash-exp", MID,
        "Experimental first Gemini 2.0 model at release (December 11, 2024), a Flash-tier model; "
        "image and speech output were limited to early-access testers.",
        date(2024, 12, 11), 1_048_576, TIAV,
        not_reported_pricing(G20_DEVELOPERS_DEC, "Experimental phase; the post gives no price."),
        G20_FLASH_PAGE,
    ),
    _model(
        "gemini-2-0-flash-001", "Gemini 2.0 Flash 001", "gemini-2.0-flash-001", MID,
        "Generally available Gemini 2.0 Flash at release (February 5, 2025), below 2.0 Pro "
        "Experimental; also served as gemini-2.0-flash.",
        date(2025, 2, 5), 1_048_576, TIAV,
        not_reported_pricing(
            G20_FLASH_FAMILY,
            "The February 25, 2025 post states $0.10 per 1 million input tokens in Google AI Studio "
            "but gives no output price in text.",
        ),
        G20_FLASH_PAGE,
    ),
    _model(
        "gemini-2-0-flash-lite-preview-02-05", "Gemini 2.0 Flash-Lite Preview 02-05",
        "gemini-2.0-flash-lite-preview-02-05", LITE,
        "Google's most cost-efficient Gemini 2.0 model at release (public preview February 5, 2025).",
        date(2025, 2, 5), 1_000_000, TIAV,
        not_reported_pricing(G20_FEB, "The announcement says it costs the same as 1.5 Flash; no figures in text."),
        G20_FEB,
    ),
    _model(
        "gemini-2-0-flash-lite-001", "Gemini 2.0 Flash-Lite 001", "gemini-2.0-flash-lite-001", LITE,
        "Generally available Gemini 2.0 Flash-Lite, Google's most cost-efficient model at release "
        "(February 25, 2025); also served as gemini-2.0-flash-lite.",
        date(2025, 2, 25), 1_048_576, TIAV,
        not_reported_pricing(G20_FLASH_FAMILY, "The launch post gives no Flash-Lite price in text."),
        G20_FLASH_LITE_PAGE,
    ),
    _model(
        "gemini-2-0-pro-exp-02-05", "Gemini 2.0 Pro Experimental 02-05", "gemini-2.0-pro-exp-02-05",
        FRONTIER,
        "Google's best model for coding and complex prompts at release (experimental, February 5, "
        "2025); the announcement states multimodal input with text output.",
        date(2025, 2, 5), 2_000_000, TEXT,
        not_reported_pricing(G20_FEB, "Experimental model; the announcement gives no price."),
        G20_FEB,
    ),
    # --- Gemini 2.5 ----------------------------------------------------------------------------
    _model(
        "gemini-2-5-pro-exp-03-25", "Gemini 2.5 Pro Experimental 03-25", "gemini-2.5-pro-exp-03-25",
        FRONTIER, "Google's most intelligent model at release (experimental, March 25, 2025).",
        date(2025, 3, 25), 1_000_000, TIAV,
        not_reported_pricing(G25_PRO_EXP, "Experimental; the post says pricing would follow in the coming weeks."),
        G25_PRO_EXP,
    ),
    _model(
        "gemini-2-5-pro-preview-03-25", "Gemini 2.5 Pro Preview 03-25", "gemini-2.5-pro-preview-03-25",
        FRONTIER, "Billed preview of Google's flagship Gemini 2.5 Pro at release (April 4, 2025).",
        date(2025, 4, 4), None, TIAV,
        not_reported_pricing(G25_PRO_BILLING, "The billing post shows prices only in an image."),
        G25_PRO_EXP,
    ),
    _model(
        "gemini-2-5-flash-preview-04-17", "Gemini 2.5 Flash Preview 04-17",
        "gemini-2.5-flash-preview-04-17", MID,
        "Price-performance Flash model with adaptive thinking at release (preview April 17, 2025), "
        "below 2.5 Pro.",
        date(2025, 4, 17), None, TIAV,
        not_reported_pricing(
            G25_GA,
            "The April 17, 2025 post shows prices only in an image. The June 17, 2025 post says the stable "
            "price is up from $0.15 input and down from $3.50 output per 1 million tokens and that the "
            "preview launched with separate thinking and non-thinking prices, without saying which output "
            "price $3.50 was.",
        ),
        G25_FLASH_CARD,
    ),
    _model(
        "gemini-2-5-pro-preview-05-06", "Gemini 2.5 Pro Preview 05-06", "gemini-2.5-pro-preview-05-06",
        FRONTIER, "New version of Google's most powerful model at release (May 6, 2025).",
        date(2025, 5, 6), None, TIAV,
        not_reported_pricing(G25_PRO_IO, "The post says it keeps the 03-25 price but gives no figure."),
        G25_PRO_EXP,
    ),
    _model(
        "gemini-2-5-flash-preview-05-20", "Gemini 2.5 Flash Preview 05-20",
        "gemini-2.5-flash-preview-05-20", MID, "Updated Gemini 2.5 Flash preview at release (May 20, 2025), below 2.5 Pro.",
        date(2025, 5, 20), None, TIAV,
        not_reported_pricing(GEMINI_CHANGELOG, "No first-party page retrieved states this preview's price."),
        G25_FLASH_CARD,
    ),
    _model(
        "gemini-2-5-pro-preview-06-05", "Gemini 2.5 Pro Preview 06-05", "gemini-2.5-pro-preview-06-05",
        FRONTIER, "Google's most powerful model at release (preview June 5, 2025), with adaptive thinking.",
        date(2025, 6, 5), None, TIAV,
        not_reported_pricing(G25_GA, "The June 17, 2025 post says the price point stayed the same; no figure given."),
        G25_PRO_EXP,
    ),
    _model(
        "gemini-2-5-pro", "Gemini 2.5 Pro", "gemini-2.5-pro", FRONTIER,
        "Stable version of Google's most powerful model at release (June 17, 2025).",
        date(2025, 6, 17), 1_048_576, TIAVP,
        not_reported_pricing(G25_GA, "The GA post keeps the preview price point but gives no figure in text."),
        G25_PRO_PAGE,
    ),
    _model(
        "gemini-2-5-flash", "Gemini 2.5 Flash", "gemini-2.5-flash", MID,
        "Stable Gemini 2.5 Flash at release (June 17, 2025), between 2.5 Pro and 2.5 Flash-Lite.",
        date(2025, 6, 17), 1_048_576, TIAV,
        _note(
            reported_pricing(G25_GA, 0.30, None, 2.50, "Standard Gemini API price per 1 million tokens"),
            "Single price regardless of thinking or prompt size; up from $0.15 input and down from "
            "$3.50 output of the preview pricing.",
        ),
        G25_FLASH_PAGE,
    ),
    _model(
        "gemini-2-5-flash-lite-preview-06-17", "Gemini 2.5 Flash-Lite Preview 06-17",
        "gemini-2.5-flash-lite-preview-06-17", LITE,
        "Lowest-latency, lowest-cost Gemini 2.5 model at release (preview June 17, 2025).",
        date(2025, 6, 17), 1_000_000, TIAV,
        not_reported_pricing(
            G25_GA,
            "The June 17, 2025 post gives no figures; the July 22, 2025 GA post says audio input was cut "
            "40% from the preview.",
        ),
        G25_FLASH_LITE_CARD,
    ),
    _model(
        "gemini-2-5-flash-lite", "Gemini 2.5 Flash-Lite", "gemini-2.5-flash-lite", LITE,
        "Fastest, lowest-cost Gemini 2.5 model at release (GA July 22, 2025).",
        date(2025, 7, 22), 1_048_576, TIAVP,
        _note(
            reported_pricing(G25_FLASH_LITE_GA, 0.10, None, 0.40, "Standard Gemini API price per 1 million tokens"),
            "Audio input price not stated in the launch post (cut 40% from the preview).",
        ),
        G25_FLASH_LITE_PAGE,
    ),
    _model(
        "gemini-2-5-flash-preview-09-2025", "Gemini 2.5 Flash Preview 09-2025",
        "gemini-2.5-flash-preview-09-2025", MID,
        "Improved Gemini 2.5 Flash preview at release (September 25, 2025); the gemini-flash-latest "
        "alias pointed at the newest Flash.",
        date(2025, 9, 25), 1_000_000, TIAV,
        not_reported_pricing(G25_SEPTEMBER, "The release post gives no price."),
        G25_FLASH_CARD,
    ),
    _model(
        "gemini-2-5-flash-lite-preview-09-2025", "Gemini 2.5 Flash-Lite Preview 09-2025",
        "gemini-2.5-flash-lite-preview-09-2025", LITE,
        "Improved Gemini 2.5 Flash-Lite preview at release (September 25, 2025); the "
        "gemini-flash-lite-latest alias pointed at the newest Flash-Lite.",
        date(2025, 9, 25), 1_000_000, TIAV,
        not_reported_pricing(G25_SEPTEMBER, "The release post gives no price."),
        G25_FLASH_LITE_CARD,
    ),
    _model(
        "gemini-2-5-computer-use-preview-10-2025", "Gemini 2.5 Computer Use Preview 10-2025",
        "gemini-2.5-computer-use-preview-10-2025", FRONTIER,
        "Specialized UI-control model built on Gemini 2.5 Pro, Google's flagship, at release (public "
        "preview October 7, 2025); output is the next action as a function call.",
        date(2025, 10, 7), 128_000, (T, I),
        not_reported_pricing(G25_COMPUTER_USE_BLOG, "The announcement gives no price."),
        G25_COMPUTER_USE_PAGE,
    ),
    _model(
        "gemini-robotics-er-1-5-preview", "Gemini Robotics-ER 1.5 Preview", "gemini-robotics-er-1.5-preview",
        MID,
        "Specialized embodied-reasoning model for robotics at release (preview September 25, 2025), "
        "not Google's flagship general model.",
        date(2025, 9, 25), 1_048_576, TIAV,
        not_reported_pricing(ROBOTICS_ER_15_PAGE, "The model page gives no price."),
        ROBOTICS_ER_15_PAGE,
    ),
    # --- Gemini 3 and later --------------------------------------------------------------------
    _model(
        "gemini-3-pro-preview", "Gemini 3 Pro Preview", "gemini-3-pro-preview", FRONTIER,
        "Google's most intelligent model at release (preview November 18, 2025).",
        date(2025, 11, 18), 1_048_576, TIAVP,
        reported_pricing(
            G3_DEVELOPERS, 2.0, None, 12.0,
            "Preview price per 1 million tokens for prompts of 200K tokens or less "
            "(the post gives no price above 200K)",
        ),
        G3_PRO_PAGE,
    ),
    _model(
        "gemini-3-flash-preview", "Gemini 3 Flash Preview", "gemini-3-flash-preview", MID,
        "Frontier-class Flash model below Gemini 3 Pro at release (preview December 17, 2025).",
        date(2025, 12, 17), 1_048_576, TIAVP,
        _note(
            reported_pricing(G3_FLASH_LAUNCH, 0.50, None, 3.0, "Price per 1 million tokens, text input"),
            "Audio input is $1 per 1 million tokens.",
        ),
        G3_FLASH_PAGE,
    ),
    _model(
        "gemini-robotics-er-1-6-preview", "Gemini Robotics-ER 1.6 Preview", "gemini-robotics-er-1.6-preview",
        MID,
        "Embodied-reasoning model based on Gemini 3.0 Flash at release (preview April 14, 2026), not "
        "Google's flagship general model.",
        date(2026, 4, 14), 131_072, TIAV,
        not_reported_pricing(ROBOTICS_ER_16_CARD, "The model card and model page give no price."),
        ROBOTICS_ER_16_PAGE,
    ),
    _model(
        "gemini-3-5-flash-lite", "Gemini 3.5 Flash-Lite", "gemini-3.5-flash-lite", LITE,
        "Fastest, most cost-effective Gemini 3.5 model at release (July 21, 2026).",
        date(2026, 7, 21), 1_000_000, TIAV,
        reported_pricing(G35_FLASH_LITE_CARD, 0.30, None, 2.50, "Price per 1 million tokens, no caching"),
        G35_FLASH_LITE_CARD,
    ),
    _model(
        "gemini-3-6-flash", "Gemini 3.6 Flash", "gemini-3.6-flash", MID,
        "Google's workhorse Flash model at release (July 21, 2026), below Gemini 3.1 Pro.",
        date(2026, 7, 21), 1_000_000, TIAV,
        _note(
            reported_pricing(G36_FLASH_CARD, 1.50, None, 7.50, "Price per 1 million tokens, no caching"),
            "The Gemini 3.7 Flash model card later lists an introductory $0.75 input / $3.75 output "
            "through December 31, 2026.",
        ),
        G36_FLASH_CARD,
    ),
    _model(
        "gemini-robotics-er-2-preview", "Gemini Robotics-ER 2 Preview", "gemini-robotics-er-2-preview", MID,
        "Embodied-reasoning model for robotics at release (preview July 30, 2026), not Google's "
        "flagship general model; a gemini-robotics-er-2-streaming-preview endpoint launched alongside.",
        date(2026, 7, 30), 128_000, TIAV,
        not_reported_pricing(
            GEMINI_PRICING,
            "The model card gives no price; the current pricing page lists an introductory $1.00 input / "
            "$5.00 output per 1 million tokens through December 31, 2026, then $2.00 / $10.00, without "
            "stating it is the launch price.",
        ),
        ROBOTICS_ER_2_CARD,
    ),
    _model(
        "gemini-3-7-flash", "Gemini 3.7 Flash", "gemini-3.7-flash", MID,
        "Google's most intelligent workhorse Flash model at release (August 13, 2026).",
        date(2026, 8, 13), 1_000_000, TIAV,
        _note(
            reported_pricing(G37_FLASH_LAUNCH, 0.75, None, 3.75, "Introductory price per 1 million tokens"),
            "Introductory price through December 31, 2026; $1.50 input / $7.50 output from January 1, 2027.",
        ),
        G37_FLASH_CARD,
    ),
    _model(
        "gemini-3-8-flash", "Gemini 3.8 Flash", "gemini-3.8-flash", MID,
        "Google's most intelligent workhorse Flash model at release (September 2, 2026); an "
        "allowlisted 3.8 Flash Cyber variant was offered to trusted defenders.",
        date(2026, 9, 2), 1_000_000, TIAV,
        _note(
            reported_pricing(G38_FLASH_LAUNCH, 0.75, None, 3.75, "Introductory price per 1 million tokens"),
            "Introductory price through December 31, 2026; $1.50 input / $7.50 output from January 1, 2027.",
        ),
        G38_FLASH_CARD,
    ),
    _model(
        "gemini-4-argon", "Gemini 4 Argon", "gemini-4-argon", FRONTIER,
        "Google's latest frontier model at release (globally available October 13, 2026); the context "
        "window is a unified 1M input-plus-output token limit.",
        date(2026, 10, 13), 1_000_000, TIAV,
        _note(
            reported_pricing(G4_ARGON_LAUNCH, 2.0, None, 10.0, "Introductory price per 1 million tokens"),
            "Introductory price through November 30, 2026 (cached input 95% off); $4 input / $20 output "
            "afterwards.",
        ),
        G4_ARGON_CARD,
    ),
)


# --- Benchmarks not in history/benchmarks.py or catalog.py ------------------------------------
BENCHMARKS = (
    _benchmark(
        "facts-grounding",
        "FACTS Grounding",
        GK,
        "FACTS Grounding, long-form responses grounded in a supplied document",
        PROVIDER_SETUP,
        _info(
            "Whether a model writes long-form answers that stay factually consistent with a document "
            "given in the prompt while still fulfilling the user's request.",
            "FACTS Grounding prompts, each pairing a user request with a document of up to 32k tokens.",
            "Automated judge models first disqualify responses that fail the request, then rate the rest "
            "as fully grounded or not; the score is the grounded share across several judges, as a "
            "percentage.",
            "Higher scores indicate answers that stay closer to the supplied source material.",
            ("Reported on the public FACTS Grounding leaderboard set; judge setup is recorded per score.",),
            ("Scores depend on the judge models used.",),
        ),
        _paper(
            "The FACTS Grounding Leaderboard: Benchmarking LLMs' Ability to Ground Responses to "
            "Long-Form Input",
            "Jacovi et al.",
            "https://arxiv.org/abs/2501.03200",
            date(2025, 1, 6),
        ),
    ),
    _benchmark(
        "global-mmlu-lite",
        "Global MMLU (Lite)",
        GK,
        "Global MMLU (Lite), human-translated MMLU subset with culturally sensitive and agnostic questions",
        PROVIDER_SETUP,
        _info(
            "Multilingual general knowledge: MMLU questions translated into many languages, split into "
            "culturally sensitive and culturally agnostic subsets.",
            "Global MMLU covers 42 languages; the Lite version used by Google has 200 culturally sensitive "
            "and 200 culturally agnostic questions per language in 15 human-translated languages.",
            "Multiple-choice accuracy reported as a percentage, averaged across languages.",
            "Higher scores indicate stronger multilingual knowledge and reasoning; random chance is 25%.",
            ("Language set and prompting are recorded per score.",),
            ("The Lite subset is small, so per-language scores are noisy.", "Translated from MMLU, so "
             "MMLU contamination concerns carry over."),
        ),
        _paper(
            "Global MMLU: Understanding and Addressing Cultural and Linguistic Biases in Multilingual "
            "Evaluation",
            "Singh et al.",
            "https://arxiv.org/abs/2412.03304",
            date(2024, 12, 4),
        ),
    ),
)


def _score(model_id: str, benchmark_id: str, value: float, src: SourceReference,
           *setup: tuple[str, str]) -> BenchmarkScore:
    return BenchmarkScore(
        model_id=model_id,
        benchmark_id=benchmark_id,
        value=value,
        setup=tuple(SetupDetail(label=label, value=detail) for label, detail in setup),
        source=src,
    )


def _also(value: str) -> tuple[str, str]:
    return ("Also reported", value)


R1 = ("Source table", "Gemini 1.0 report, Table 2 (text) / Table 7 (image)")
R15 = ("Source table", "Gemini 1.5 report v5, Table 11 (text) / Table 18 (image); May 2024 1.5 models")
R25 = ("Source table", "Gemini 2.5 report, Table 3 (Table 2 maps names to API ids); pass@1, single attempt")
R25V = ("Source table", "Gemini 2.5 report, Table 6 (video understanding)")
C20 = ("Source table", "Gemini 2.0 Flash model card evaluation table")
C25F = ("Source table", "Gemini 2.5 Flash model card evaluation table (thinking)")
C25FL = ("Source table", "Gemini 2.5 Flash-Lite model card evaluation table; first column non-thinking")
LCB_2025 = ("Window", "LiveCodeBench v5, UI 1/1/2025-5/1/2025")
LCB_C25F = ("Window", "LiveCodeBench v5, UI 10/1/2024-2/1/2025")
NO_TOOLS = ("Tools", "No tools")
EARLY_HLE = ("Dataset", "Earlier HLE dataset version")

SCORES: tuple[BenchmarkScore, ...] = (
    # --- Gemini 1.0 (Gemini 1.0 report; MGSM from the Gemini 1.5 report) ----------------------
    _score("gemini-1-0-pro-001", "mmlu", 79.13, G1_REPORT, ("Prompting", "CoT@8"), R1,
           _also("71.8 (5-shot, Gemini 1.5 report)")),
    _score("gemini-1-0-pro-001", "gsm8k", 86.5, G1_REPORT, ("Prompting", "Maj1@32"), R1,
           _also("77.9 (11-shot, Gemini 1.5 report)")),
    _score("gemini-1-0-pro-001", "math", 32.6, G1_REPORT, ("Shots", "4-shot"), R1),
    _score("gemini-1-0-pro-001", "bbh", 75.0, G1_REPORT, ("Shots", "3-shot"), R1),
    _score("gemini-1-0-pro-001", "humaneval", 67.7, G1_REPORT, ("Shots", "0-shot, post-trained API model"), R1),
    _score("gemini-1-0-pro-001", "drop", 74.1, G1_REPORT, ("Shots", "Variable shots"), R1),
    _score("gemini-1-0-pro-001", "hellaswag", 84.7, G1_REPORT, ("Shots", "10-shot, validation"), R1),
    _score("gemini-1-0-pro-001", "mgsm", 63.5, G15_REPORT, ("Shots", "8-shot, post-trained"), R15),
    _score("gemini-1-0-ultra", "mmlu", 90.04, G1_REPORT, ("Prompting", "CoT@32"), R1,
           _also("83.7 (5-shot, Gemini 1.5 report)")),
    _score("gemini-1-0-ultra", "gsm8k", 94.4, G1_REPORT, ("Prompting", "Maj1@32"), R1,
           _also("88.9 (11-shot, Gemini 1.5 report)")),
    _score("gemini-1-0-ultra", "math", 53.2, G1_REPORT, ("Shots", "4-shot"), R1),
    _score("gemini-1-0-ultra", "bbh", 83.6, G1_REPORT, ("Shots", "3-shot"), R1),
    _score("gemini-1-0-ultra", "humaneval", 74.4, G1_REPORT, ("Shots", "0-shot, post-trained API model"), R1),
    _score("gemini-1-0-ultra", "drop", 82.4, G1_REPORT, ("Shots", "Variable shots"), R1),
    _score("gemini-1-0-ultra", "hellaswag", 87.8, G1_REPORT, ("Shots", "10-shot, validation"), R1),
    _score("gemini-1-0-ultra", "mgsm", 79.0, G15_REPORT, ("Shots", "8-shot, post-trained"), R15),
    _score("gemini-1-0-ultra", "mmmu", 59.4, G1_REPORT, ("Split", "val, pass@1"), R1, _also("62.4 (Maj1@32)")),
    _score("gemini-1-0-ultra", "textvqa", 82.3, G1_REPORT, ("Split", "val, pixel only"), R1),
    _score("gemini-1-0-ultra", "docvqa", 90.9, G1_REPORT, ("Split", "test, pixel only"), R1,
           _also("92.4 (Gemini 1.5 report)")),
    _score("gemini-1-0-ultra", "chartqa", 80.8, G1_REPORT, ("Split", "test, pixel only"), R1),
    _score("gemini-1-0-ultra", "mathvista", 53.0, G1_REPORT, ("Split", "testmini"), R1),
    _score("gemini-1-0-ultra", "ai2d", 79.5, G1_REPORT, ("Split", "test, pixel only"), R1,
           _also("87.7 (Gemini 1.5 report)")),
    # --- Gemini 1.5 001 (Gemini 1.5 report v5) --------------------------------------------------
    _score("gemini-1-5-pro-001", "math", 67.7, G15_REPORT, ("Shots", "4-shot Minerva prompt"), R15,
           _also("77.9 (maj@64, pretrained)")),
    _score("gemini-1-5-pro-001", "gsm8k", 90.8, G15_REPORT, ("Shots", "11-shot"), R15),
    _score("gemini-1-5-pro-001", "bbh", 89.2, G15_REPORT, ("Shots", "3-shot"), R15),
    _score("gemini-1-5-pro-001", "drop", 74.9, G15_REPORT, ("Shots", "Variable shots"), R15),
    _score("gemini-1-5-pro-001", "mmlu", 85.9, G15_REPORT, ("Shots", "5-shot"), R15,
           _also("91.7 (maj@32, pretrained)")),
    _score("gemini-1-5-pro-001", "hellaswag", 93.3, G15_REPORT, ("Shots", "10-shot"), R15),
    _score("gemini-1-5-pro-001", "humaneval", 84.1, G15_REPORT, ("Shots", "0-shot"), R15),
    _score("gemini-1-5-pro-001", "mgsm", 87.5, G15_REPORT, ("Shots", "8-shot"), R15),
    _score("gemini-1-5-pro-001", "mmmu", 62.2, G15_REPORT, ("Split", "val, 0-shot"), R15),
    _score("gemini-1-5-pro-001", "mathvista", 63.9, G15_REPORT, ("Split", "testmini, 0-shot"), R15),
    _score("gemini-1-5-pro-001", "ai2d", 94.4, G15_REPORT, ("Split", "test, 0-shot"), R15),
    _score("gemini-1-5-pro-001", "chartqa", 87.2, G15_REPORT, ("Split", "test, 0-shot"), R15),
    _score("gemini-1-5-pro-001", "docvqa", 93.1, G15_REPORT, ("Split", "test, ANLS"), R15),
    _score("gemini-1-5-pro-001", "textvqa", 78.7, G15_REPORT, ("Split", "val, 0-shot"), R15),
    _score("gemini-1-5-flash-001", "math", 54.9, G15_REPORT, ("Shots", "4-shot Minerva prompt"), R15),
    _score("gemini-1-5-flash-001", "gsm8k", 86.2, G15_REPORT, ("Shots", "11-shot"), R15),
    _score("gemini-1-5-flash-001", "bbh", 85.5, G15_REPORT, ("Shots", "3-shot"), R15),
    _score("gemini-1-5-flash-001", "drop", 78.4, G15_REPORT, ("Shots", "Variable shots"), R15),
    _score("gemini-1-5-flash-001", "mmlu", 78.9, G15_REPORT, ("Shots", "5-shot"), R15),
    _score("gemini-1-5-flash-001", "hellaswag", 86.5, G15_REPORT, ("Shots", "10-shot"), R15),
    _score("gemini-1-5-flash-001", "humaneval", 74.3, G15_REPORT, ("Shots", "0-shot"), R15),
    _score("gemini-1-5-flash-001", "mgsm", 82.6, G15_REPORT, ("Shots", "8-shot"), R15),
    _score("gemini-1-5-flash-001", "mmmu", 56.1, G15_REPORT, ("Split", "val, 0-shot"), R15),
    _score("gemini-1-5-flash-001", "mathvista", 58.4, G15_REPORT, ("Split", "testmini, 0-shot"), R15),
    _score("gemini-1-5-flash-001", "ai2d", 91.7, G15_REPORT, ("Split", "test, 0-shot"), R15),
    _score("gemini-1-5-flash-001", "chartqa", 85.4, G15_REPORT, ("Split", "test, 0-shot"), R15),
    _score("gemini-1-5-flash-001", "docvqa", 89.9, G15_REPORT, ("Split", "test, ANLS"), R15),
    _score("gemini-1-5-flash-001", "textvqa", 78.7, G15_REPORT, ("Split", "val, 0-shot"), R15),
    # --- Gemini 1.5 002 and 2.0 Flash-Lite 001 (Gemini 2.5 report) ----------------------------
    _score("gemini-1-5-pro-002", "livecodebench", 29.7, G25_REPORT, R25),
    _score("gemini-1-5-pro-002", "aider-polyglot", 16.9, G25_REPORT, R25),
    _score("gemini-1-5-pro-002", "swe-bench-verified", 22.3, G25_REPORT, R25, _also("34.2 (multiple attempts)")),
    _score("gemini-1-5-pro-002", "gpqa-diamond", 58.1, G25_REPORT, R25),
    _score("gemini-1-5-pro-002", "hle", 4.6, G25_REPORT, R25, NO_TOOLS),
    _score("gemini-1-5-pro-002", "simpleqa", 24.9, G25_REPORT, R25),
    _score("gemini-1-5-pro-002", "facts-grounding", 80.0, G25_REPORT, R25),
    _score("gemini-1-5-pro-002", "global-mmlu-lite", 80.8, G25_REPORT, R25),
    _score("gemini-1-5-pro-002", "aime-2025", 17.5, G25_REPORT, R25),
    _score("gemini-1-5-pro-002", "mmmu", 67.7, G25_REPORT, R25),
    _score("gemini-1-5-pro-002", "video-mme", 73.2, G25_REPORT, R25V, ("Input", "Audio + visual"),
           _also("79.8 (audio + visual + subtitles)")),
    _score("gemini-1-5-flash-002", "livecodebench", 30.3, G25_REPORT, R25),
    _score("gemini-1-5-flash-002", "aider-polyglot", 2.8, G25_REPORT, R25),
    _score("gemini-1-5-flash-002", "swe-bench-verified", 9.6, G25_REPORT, R25, _also("19.7 (multiple attempts)")),
    _score("gemini-1-5-flash-002", "gpqa-diamond", 50.0, G25_REPORT, R25),
    _score("gemini-1-5-flash-002", "simpleqa", 8.6, G25_REPORT, R25),
    _score("gemini-1-5-flash-002", "facts-grounding", 82.9, G25_REPORT, R25),
    _score("gemini-1-5-flash-002", "global-mmlu-lite", 72.5, G25_REPORT, R25),
    _score("gemini-1-5-flash-002", "aime-2025", 14.7, G25_REPORT, R25),
    _score("gemini-1-5-flash-002", "mmmu", 58.3, G25_REPORT, R25),
    _score("gemini-1-5-flash-002", "video-mme", 70.4, G25_REPORT, R25V, ("Input", "Audio + visual"),
           _also("77.3 (audio + visual + subtitles)")),
    _score("gemini-2-0-flash-lite-001", "livecodebench", 29.1, G25_REPORT, R25),
    _score("gemini-2-0-flash-lite-001", "aider-polyglot", 10.5, G25_REPORT, R25),
    _score("gemini-2-0-flash-lite-001", "swe-bench-verified", 12.5, G25_REPORT, R25, _also("23.1 (multiple attempts)")),
    _score("gemini-2-0-flash-lite-001", "gpqa-diamond", 50.5, G25_REPORT, R25),
    _score("gemini-2-0-flash-lite-001", "hle", 4.6, G25_REPORT, R25, NO_TOOLS, EARLY_HLE),
    _score("gemini-2-0-flash-lite-001", "simpleqa", 16.5, G25_REPORT, R25),
    _score("gemini-2-0-flash-lite-001", "facts-grounding", 82.4, G25_REPORT, R25),
    _score("gemini-2-0-flash-lite-001", "global-mmlu-lite", 78.0, G25_REPORT, R25),
    _score("gemini-2-0-flash-lite-001", "aime-2025", 23.8, G25_REPORT, R25),
    _score("gemini-2-0-flash-lite-001", "mmmu", 65.1, G25_REPORT, R25),
    _score("gemini-2-0-flash-lite-001", "video-mme", 62.1, G25_REPORT, R25V, ("Input", "Audio + visual"),
           _also("72.5 (audio + visual + subtitles)")),
    # --- Gemini 2.0 Flash 001 and Flash-Lite Preview (2.0 Flash model card; extras from 2.5 report)
    _score("gemini-2-0-flash-001", "mmlu-pro", 77.6, G20_FLASH_CARD, C20),
    _score("gemini-2-0-flash-001", "livecodebench", 34.5, G20_FLASH_CARD, C20,
           ("Window", "LiveCodeBench v5, UI 10/01/2024-02/01/2025"), _also("29.1 (Gemini 2.5 report)")),
    _score("gemini-2-0-flash-001", "gpqa-diamond", 60.1, G20_FLASH_CARD, C20, _also("65.2 (Gemini 2.5 report)")),
    _score("gemini-2-0-flash-001", "simpleqa", 29.9, G20_FLASH_CARD, C20, ("Search", "No search")),
    _score("gemini-2-0-flash-001", "facts-grounding", 84.6, G20_FLASH_CARD, C20),
    _score("gemini-2-0-flash-001", "global-mmlu-lite", 83.4, G20_FLASH_CARD, C20),
    _score("gemini-2-0-flash-001", "math", 90.9, G20_FLASH_CARD, C20),
    _score("gemini-2-0-flash-001", "mmmu", 71.7, G20_FLASH_CARD, C20, _also("69.3 (Gemini 2.5 report)")),
    _score("gemini-2-0-flash-001", "aider-polyglot", 21.3, G25_REPORT, R25),
    _score("gemini-2-0-flash-001", "swe-bench-verified", 21.4, G25_REPORT, R25, _also("34.2 (multiple attempts)")),
    _score("gemini-2-0-flash-001", "hle", 5.1, G25_REPORT, R25, NO_TOOLS, EARLY_HLE),
    _score("gemini-2-0-flash-001", "aime-2025", 29.7, G25_REPORT, R25),
    _score("gemini-2-0-flash-001", "video-mme", 72.8, G25_REPORT, R25V, ("Input", "Audio + visual"),
           _also("78.8 (audio + visual + subtitles)")),
    _score("gemini-2-0-flash-lite-preview-02-05", "mmlu-pro", 71.6, G20_FLASH_CARD, C20),
    _score("gemini-2-0-flash-lite-preview-02-05", "livecodebench", 28.9, G20_FLASH_CARD, C20,
           ("Window", "LiveCodeBench v5, UI 10/01/2024-02/01/2025")),
    _score("gemini-2-0-flash-lite-preview-02-05", "gpqa-diamond", 51.5, G20_FLASH_CARD, C20),
    _score("gemini-2-0-flash-lite-preview-02-05", "simpleqa", 21.7, G20_FLASH_CARD, C20, ("Search", "No search")),
    _score("gemini-2-0-flash-lite-preview-02-05", "facts-grounding", 83.6, G20_FLASH_CARD, C20),
    _score("gemini-2-0-flash-lite-preview-02-05", "global-mmlu-lite", 78.2, G20_FLASH_CARD, C20),
    _score("gemini-2-0-flash-lite-preview-02-05", "math", 86.8, G20_FLASH_CARD, C20),
    _score("gemini-2-0-flash-lite-preview-02-05", "mmmu", 68.0, G20_FLASH_CARD, C20),
    _score("gemini-2-0-flash-exp", "swe-bench-verified", 51.8, G20_DEVELOPERS_DEC,
           ("Harness", "Research agent setup with code execution tools")),
    # --- Gemini 2.5 previews ------------------------------------------------------------------
    _score("gemini-2-5-pro-exp-03-25", "hle", 18.8, G25_PRO_EXP, NO_TOOLS),
    _score("gemini-2-5-pro-exp-03-25", "swe-bench-verified", 63.8, G25_PRO_EXP, ("Harness", "Custom agent setup")),
    _score("gemini-2-5-pro-preview-05-06", "video-mme", 84.8, G25_PRO_IO, ("Evaluation", "Stated in release post")),
    _score("gemini-2-5-flash-preview-04-17", "hle", 12.1, G25_FLASH_CARD, C25F, NO_TOOLS),
    _score("gemini-2-5-flash-preview-04-17", "gpqa-diamond", 78.3, G25_FLASH_CARD, C25F, ("Attempts", "Single attempt (pass@1)")),
    _score("gemini-2-5-flash-preview-04-17", "aime-2025", 78.0, G25_FLASH_CARD, C25F, ("Attempts", "Single attempt (pass@1)")),
    _score("gemini-2-5-flash-preview-04-17", "livecodebench", 63.5, G25_FLASH_CARD, C25F, LCB_C25F),
    _score("gemini-2-5-flash-preview-04-17", "aider-polyglot", 51.1, G25_FLASH_CARD, C25F, ("Format", "whole"),
           _also("44.2 (diff)")),
    _score("gemini-2-5-flash-preview-04-17", "simpleqa", 29.7, G25_FLASH_CARD, C25F),
    _score("gemini-2-5-flash-preview-04-17", "mmmu", 76.7, G25_FLASH_CARD, C25F, ("Attempts", "Single attempt (pass@1)")),
    _score("gemini-2-5-flash-preview-04-17", "global-mmlu-lite", 88.4, G25_FLASH_CARD, C25F),
    # --- Gemini 2.5 GA (Gemini 2.5 report; extras from the 3.1 Flash-Lite card) ---------------
    _score("gemini-2-5-pro", "livecodebench", 74.2, G25_REPORT, R25),
    _score("gemini-2-5-pro", "aider-polyglot", 82.2, G25_REPORT, R25),
    _score("gemini-2-5-pro", "swe-bench-verified", 59.6, G25_REPORT, R25, _also("67.2 (multiple attempts)")),
    _score("gemini-2-5-pro", "gpqa-diamond", 86.4, G25_REPORT, R25),
    _score("gemini-2-5-pro", "hle", 21.6, G25_REPORT, R25, NO_TOOLS),
    _score("gemini-2-5-pro", "simpleqa", 54.0, G25_REPORT, R25),
    _score("gemini-2-5-pro", "facts-grounding", 87.8, G25_REPORT, R25),
    _score("gemini-2-5-pro", "global-mmlu-lite", 89.2, G25_REPORT, R25),
    _score("gemini-2-5-pro", "aime-2025", 88.0, G25_REPORT, R25),
    _score("gemini-2-5-pro", "mmmu", 82.0, G25_REPORT, R25),
    _score("gemini-2-5-pro", "video-mme", 84.3, G25_REPORT, R25V, ("Input", "Audio + visual"),
           _also("86.9 (audio + visual + subtitles)")),
    _score("gemini-2-5-flash", "livecodebench", 59.3, G25_REPORT, R25, _also("63.9 (2.5 Flash model card)")),
    _score("gemini-2-5-flash", "aider-polyglot", 56.7, G25_REPORT, R25, _also("61.9 whole (2.5 Flash model card)")),
    _score("gemini-2-5-flash", "swe-bench-verified", 48.9, G25_REPORT, R25, _also("60.3 (multiple attempts)")),
    _score("gemini-2-5-flash", "gpqa-diamond", 82.8, G25_REPORT, R25),
    _score("gemini-2-5-flash", "hle", 11.0, G25_REPORT, R25, NO_TOOLS),
    _score("gemini-2-5-flash", "simpleqa", 26.9, G25_REPORT, R25),
    _score("gemini-2-5-flash", "facts-grounding", 85.3, G25_REPORT, R25),
    _score("gemini-2-5-flash", "global-mmlu-lite", 88.4, G25_REPORT, R25),
    _score("gemini-2-5-flash", "aime-2025", 72.0, G25_REPORT, R25),
    _score("gemini-2-5-flash", "mmmu", 79.7, G25_REPORT, R25),
    _score("gemini-2-5-flash", "video-mme", 75.5, G25_REPORT, R25V, ("Input", "Audio + visual"),
           _also("81.5 (audio + visual + subtitles)")),
    _score("gemini-2-5-flash", "mmmu-pro", 66.7, G31_FLASH_LITE_CARD, ("Thinking", "Dynamic"), NO_TOOLS),
    _score("gemini-2-5-flash", "charxiv", 63.7, G31_FLASH_LITE_CARD, ("Thinking", "Dynamic"), ("Split", "CharXiv Reasoning")),
    _score("gemini-2-5-flash-lite", "hle", 6.9, G31_FLASH_LITE_CARD, ("Thinking", "Dynamic"), NO_TOOLS),
    _score("gemini-2-5-flash-lite", "gpqa-diamond", 66.7, G31_FLASH_LITE_CARD, ("Thinking", "Dynamic"), NO_TOOLS),
    _score("gemini-2-5-flash-lite", "mmmu-pro", 51.0, G31_FLASH_LITE_CARD, ("Thinking", "Dynamic"), NO_TOOLS),
    _score("gemini-2-5-flash-lite", "charxiv", 55.5, G31_FLASH_LITE_CARD, ("Thinking", "Dynamic"), ("Split", "CharXiv Reasoning")),
    _score("gemini-2-5-flash-lite", "livecodebench", 34.3, G31_FLASH_LITE_CARD, ("Thinking", "Dynamic"), LCB_2025),
    # --- Gemini 2.5 Flash-Lite preview 06-17 and September 2025 previews -----------------------
    _score("gemini-2-5-flash-lite-preview-06-17", "hle", 5.1, G25_FLASH_LITE_CARD, C25FL, NO_TOOLS, _also("6.9 (thinking)")),
    _score("gemini-2-5-flash-lite-preview-06-17", "gpqa-diamond", 64.6, G25_FLASH_LITE_CARD, C25FL, _also("66.7 (thinking)")),
    _score("gemini-2-5-flash-lite-preview-06-17", "aime-2025", 49.8, G25_FLASH_LITE_CARD, C25FL, _also("63.1 (thinking)")),
    _score("gemini-2-5-flash-lite-preview-06-17", "livecodebench", 33.7, G25_FLASH_LITE_CARD, C25FL, LCB_2025,
           _also("34.3 (thinking)")),
    _score("gemini-2-5-flash-lite-preview-06-17", "aider-polyglot", 26.7, G25_FLASH_LITE_CARD, C25FL, ("Format", "whole"),
           _also("27.1 whole (thinking)")),
    _score("gemini-2-5-flash-lite-preview-06-17", "swe-bench-verified", 31.6, G25_FLASH_LITE_CARD, C25FL,
           ("Attempts", "Single attempt"), _also("27.6 (thinking); multiple attempts 42.6 / 44.9 (thinking)")),
    _score("gemini-2-5-flash-lite-preview-06-17", "simpleqa", 10.7, G25_FLASH_LITE_CARD, C25FL, _also("13.0 (thinking)")),
    _score("gemini-2-5-flash-lite-preview-06-17", "facts-grounding", 84.1, G25_FLASH_LITE_CARD, C25FL,
           _also("86.8 (thinking)")),
    _score("gemini-2-5-flash-lite-preview-06-17", "mmmu", 72.9, G25_FLASH_LITE_CARD, C25FL, _also("72.9 (thinking)")),
    _score("gemini-2-5-flash-lite-preview-06-17", "global-mmlu-lite", 81.1, G25_FLASH_LITE_CARD, C25FL,
           _also("84.5 (thinking)")),
    _score("gemini-2-5-flash-lite-preview-09-2025", "hle", 6.4, G25_FLASH_LITE_CARD, C25FL, NO_TOOLS, _also("7.3 (thinking)")),
    _score("gemini-2-5-flash-lite-preview-09-2025", "gpqa-diamond", 70.2, G25_FLASH_LITE_CARD, C25FL,
           _also("71.7 (thinking)")),
    _score("gemini-2-5-flash-lite-preview-09-2025", "aime-2025", 50.1, G25_FLASH_LITE_CARD, C25FL, _also("48.2 (thinking)")),
    _score("gemini-2-5-flash-lite-preview-09-2025", "livecodebench", 52.1, G25_FLASH_LITE_CARD, C25FL, LCB_2025,
           _also("58.4 (thinking)")),
    _score("gemini-2-5-flash-lite-preview-09-2025", "swe-bench-verified", 41.3, G25_FLASH_LITE_CARD, C25FL,
           ("Attempts", "Single attempt"), _also("38.9 (thinking)")),
    _score("gemini-2-5-flash-lite-preview-09-2025", "facts-grounding", 86.9, G25_FLASH_LITE_CARD, C25FL,
           _also("87.5 (thinking)")),
    _score("gemini-2-5-flash-lite-preview-09-2025", "mmmu", 74.0, G25_FLASH_LITE_CARD, C25FL, _also("72.0 (thinking)")),
    _score("gemini-2-5-flash-lite-preview-09-2025", "global-mmlu-lite", 82.9, G25_FLASH_LITE_CARD, C25FL,
           _also("84.9 (thinking)")),
    _score("gemini-2-5-flash-preview-09-2025", "hle", 13.2, G25_FLASH_CARD, C25F, NO_TOOLS),
    _score("gemini-2-5-flash-preview-09-2025", "gpqa-diamond", 80.8, G25_FLASH_CARD, C25F, ("Attempts", "Single attempt (pass@1)")),
    _score("gemini-2-5-flash-preview-09-2025", "aime-2025", 75.6, G25_FLASH_CARD, C25F, ("Attempts", "Single attempt (pass@1)")),
    _score("gemini-2-5-flash-preview-09-2025", "livecodebench", 71.7, G25_FLASH_CARD, C25F, LCB_C25F),
    _score("gemini-2-5-flash-preview-09-2025", "simpleqa", 25.3, G25_FLASH_CARD, C25F),
    _score("gemini-2-5-flash-preview-09-2025", "facts-grounding", 87.5, G25_FLASH_CARD, C25F),
    _score("gemini-2-5-flash-preview-09-2025", "mmmu", 80.3, G25_FLASH_CARD, C25F, ("Attempts", "Single attempt (pass@1)")),
    _score("gemini-2-5-flash-preview-09-2025", "global-mmlu-lite", 87.9, G25_FLASH_CARD, C25F),
    _score("gemini-2-5-flash-preview-09-2025", "swe-bench-verified", 54.0, G25_SEPTEMBER,
           ("Evaluation", "Agentic tool use; up from 48.9% for the previous release")),
    # --- Gemini 3 previews --------------------------------------------------------------------
    _score("gemini-3-pro-preview", "hle", 37.5, G3_LAUNCH, NO_TOOLS),
    _score("gemini-3-pro-preview", "gpqa-diamond", 91.9, G3_LAUNCH, ("Evaluation", "Stated in launch post")),
    _score("gemini-3-pro-preview", "mmmu-pro", 81.0, G3_LAUNCH, ("Evaluation", "Stated in launch post as 81%")),
    _score("gemini-3-pro-preview", "swe-bench-verified", 76.2, G3_LAUNCH, ("Evaluation", "Stated in launch post")),
    _score("gemini-3-pro-preview", "swe-bench-pro", 43.3, G31_PRO_CARD, ("Attempts", "Single attempt"),
           ("Thinking", "High")),
    _score("gemini-3-pro-preview", "browsecomp", 59.2, G31_PRO_CARD, ("Tools", "Search + Python + Browse"),
           ("Thinking", "High")),
    _score("gemini-3-flash-preview", "gpqa-diamond", 90.4, G3_FLASH_LAUNCH, ("Evaluation", "Stated in launch post")),
    _score("gemini-3-flash-preview", "hle", 33.7, G3_FLASH_LAUNCH, NO_TOOLS),
    _score("gemini-3-flash-preview", "mmmu-pro", 81.2, G3_FLASH_LAUNCH, ("Evaluation", "Stated in launch post")),
    _score("gemini-3-flash-preview", "swe-bench-verified", 78.0, G3_FLASH_LAUNCH, ("Evaluation", "Stated in launch post as 78%")),
    _score("gemini-3-flash-preview", "terminal-bench-2-1", 58.0, G35_FLASH_CARD, ("Harness", "Terminus-2")),
    _score("gemini-3-flash-preview", "swe-bench-pro", 49.6, G35_FLASH_CARD, ("Attempts", "Single attempt")),
    _score("gemini-3-flash-preview", "osworld-verified", 65.1, G35_FLASH_CARD, ("Evaluation", "Agentic computer use")),
    _score("gemini-3-flash-preview", "charxiv", 80.3, G35_FLASH_CARD, NO_TOOLS, ("Split", "CharXiv Reasoning")),
    # --- 2026 releases ------------------------------------------------------------------------
    _score("gemini-3-5-flash-lite", "swe-bench-pro", 54.2, G35_FLASH_LITE_CARD, ("Split", "Public")),
    _score("gemini-3-5-flash-lite", "terminal-bench-2-1", 54.0, G35_FLASH_LITE_CARD, ("Harness", "Terminus-2")),
    _score("gemini-3-5-flash-lite", "osworld-verified", 74.0, G35_FLASH_LITE_CARD, ("Evaluation", "Agentic computer use")),
    _score("gemini-3-5-flash-lite", "charxiv", 74.5, G35_FLASH_LITE_CARD, NO_TOOLS, ("Split", "CharXiv Reasoning"),
           _also("76.5 (with tools)")),
    _score("gemini-3-6-flash", "swe-bench-pro", 58.7, G36_FLASH_CARD, ("Split", "Public")),
    _score("gemini-3-6-flash", "deep-swe-1-1", 49.0, G36_FLASH_CARD, ("Evaluation", "Long-horizon software engineering")),
    _score("gemini-3-6-flash", "terminal-bench-2-1", 78.0, G36_FLASH_CARD, ("Harness", "Terminus-2")),
    _score("gemini-3-6-flash", "osworld-verified", 83.0, G36_FLASH_CARD, ("Evaluation", "Agentic computer use")),
    _score("gemini-3-6-flash", "charxiv", 85.2, G36_FLASH_CARD, NO_TOOLS, ("Split", "CharXiv Reasoning"),
           _also("89.4 (with tools)")),
    _score("gemini-3-7-flash", "deep-swe-1-1", 65.3, G37_FLASH_CARD, ("Evaluation", "Long-horizon software engineering")),
    _score("gemini-3-7-flash", "terminal-bench-2-1", 85.8, G37_FLASH_CARD, ("Evaluation", "Agentic terminal coding")),
    _score("gemini-3-7-flash", "terminal-bench-3-0", 14.9, G37_FLASH_CARD, ("Evaluation", "General agent capabilities")),
    _score("gemini-3-7-flash", "terminal-bench-4-0", 11.2, G38_FLASH_CARD,
           ("Evaluation", "Gemini 3.8 Flash model card, Gemini 3.7 Flash column")),
    _score("gemini-3-7-flash", "charxiv", 84.5, G37_FLASH_CARD, NO_TOOLS, ("Split", "CharXiv Reasoning"),
           _also("88.7 (with tools)")),
    _score("gemini-3-8-flash", "deep-swe-1-1", 73.7, G38_FLASH_CARD, ("Evaluation", "Long-horizon software engineering")),
    _score("gemini-3-8-flash", "terminal-bench-2-1", 89.4, G38_FLASH_CARD, ("Evaluation", "Agentic terminal coding")),
    _score("gemini-3-8-flash", "terminal-bench-4-0", 19.1, G38_FLASH_CARD, ("Evaluation", "General agent capabilities")),
    _score("gemini-3-8-flash", "charxiv", 86.2, G38_FLASH_CARD, NO_TOOLS, ("Split", "CharXiv Reasoning")),
    _score("gemini-4-argon", "deep-swe-1-1", 77.9, G4_ARGON_CARD, ("Evaluation", "Model card table, as of October 2026")),
    _score("gemini-4-argon", "terminal-bench-4-0", 57.4, G4_ARGON_CARD, ("Evaluation", "Model card table, as of October 2026")),
    _score("gemini-4-argon", "terminal-bench-science-0-1", 57.6, G4_ARGON_CARD,
           ("Evaluation", "Model card table, as of October 2026")),
    _score("gemini-4-argon", "chartography", 71.6, G4_ARGON_CARD, ("Evaluation", "Model card table, as of October 2026")),
    # --- Legacy benchmark scores for Google's archived catalog models -------------------------
    _score("gemini-3-1-flash-lite", "livecodebench", 72.0, G31_FLASH_LITE_CARD, ("Thinking", "High"), LCB_2025),
)
