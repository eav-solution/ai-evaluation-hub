"""OpenAI model history since 2022-11-30 (stage module; see history/__init__.py).

Scope of this file: models released 2022-11-30 .. 2024-12-31.
"""

from datetime import date

from app.model_benchmarks.builders import (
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


def _src(title: str, url: str, published_at: date | None) -> SourceReference:
    return source(title, "OpenAI", "openai", url, published_at, verified_at=STAGE_DATE)


def _doc(slug: str) -> SourceReference:
    return _src(f"{slug} model page", f"https://developers.openai.com/api/docs/models/{slug}", None)


GPT4_RESEARCH = _src("GPT-4", "https://openai.com/index/gpt-4-research/", date(2023, 3, 14))
GPT4_REPORT = _src("GPT-4 Technical Report", "https://arxiv.org/abs/2303.08774", date(2023, 3, 15))
CHATGPT_API = _src(
    "Introducing ChatGPT and Whisper APIs",
    "https://openai.com/index/introducing-chatgpt-and-whisper-apis/",
    None,
)
FUNCTION_CALLING = _src(
    "Function calling and other API updates",
    "https://openai.com/index/function-calling-and-other-api-updates/",
    date(2023, 6, 13),
)
FINE_TUNING = _src(
    "GPT-3.5 Turbo fine-tuning and API updates",
    "https://openai.com/index/gpt-3-5-turbo-fine-tuning-and-api-updates/",
    date(2023, 8, 22),
)
DEVDAY = _src(
    "New models and developer products announced at DevDay",
    "https://openai.com/index/new-models-and-developer-products-announced-at-devday/",
    date(2023, 11, 6),
)
JAN_2024 = _src(
    "New embedding models and API updates",
    "https://openai.com/index/new-embedding-models-and-api-updates/",
    date(2024, 1, 25),
)
CHANGELOG = _src("OpenAI API changelog", "https://developers.openai.com/api/docs/changelog", None)
HELLO_GPT4O = _src("Hello GPT-4o", "https://openai.com/index/hello-gpt-4o/", date(2024, 5, 13))
GPT4O_MINI = _src(
    "GPT-4o mini: advancing cost-efficient intelligence",
    "https://openai.com/index/gpt-4o-mini-advancing-cost-efficient-intelligence/",
    date(2024, 7, 18),
)
STRUCTURED_OUTPUTS = _src(
    "Introducing Structured Outputs in the API",
    "https://openai.com/index/introducing-structured-outputs-in-the-api/",
    date(2024, 8, 6),
)
LEARNING_TO_REASON = _src(
    "Learning to reason with LLMs",
    "https://openai.com/index/learning-to-reason-with-llms/",
    date(2024, 9, 12),
)
O1_PREVIEW_LAUNCH = _src(
    "Introducing OpenAI o1-preview",
    "https://openai.com/index/introducing-openai-o1-preview/",
    date(2024, 9, 12),
)
O1_MINI_LAUNCH = _src(
    "OpenAI o1-mini",
    "https://openai.com/index/openai-o1-mini-advancing-cost-efficient-reasoning/",
    date(2024, 9, 12),
)
REALTIME_API = _src(
    "Introducing the Realtime API",
    "https://openai.com/index/introducing-the-realtime-api/",
    date(2024, 10, 1),
)
O1_DEVELOPERS = _src(
    "OpenAI o1 and new tools for developers",
    "https://openai.com/index/o1-and-new-tools-for-developers/",
    date(2024, 12, 17),
)

DOC_GPT35_TURBO = _doc("gpt-3.5-turbo")
DOC_GPT35_TURBO_16K_0613 = _doc("gpt-3.5-turbo-16k-0613")
DOC_BABBAGE_002 = _doc("babbage-002")
DOC_DAVINCI_002 = _doc("davinci-002")
DOC_GPT4 = _doc("gpt-4")
DOC_GPT4_TURBO_PREVIEW = _doc("gpt-4-turbo-preview")
DOC_GPT4_TURBO = _doc("gpt-4-turbo")
DOC_GPT4O = _doc("gpt-4o")
DOC_GPT4O_MINI = _doc("gpt-4o-mini")
DOC_O1_PREVIEW = _doc("o1-preview")
DOC_O1_MINI = _doc("o1-mini")
DOC_O1 = _doc("o1")
DOC_GPT4O_REALTIME = _doc("gpt-4o-realtime-preview")
DOC_GPT4O_AUDIO = _doc("gpt-4o-audio-preview")
DOC_GPT4O_MINI_REALTIME = _doc("gpt-4o-mini-realtime-preview")
DOC_GPT4O_MINI_AUDIO = _doc("gpt-4o-mini-audio-preview")

TEXT = (Modality.TEXT,)
TEXT_IMAGE = (Modality.TEXT, Modality.IMAGE)
TEXT_AUDIO = (Modality.TEXT, Modality.AUDIO)
PER_1K = "Launch price quoted per 1K tokens, multiplied by 1000 to per 1M (unit conversion only)."
DOCS_ONLY = "the docs model page lists {} per 1M tokens but does not say it is the launch price."


def _priced(src: SourceReference, inp: float, out: float, note: str) -> ModelPricing:
    return reported_pricing(src, inp, None, out).model_copy(update={"note": note})


def _audio_bands(
    src: SourceReference, text: tuple, audio: tuple, note: str
) -> ModelPricing:
    return reported_pricing_bands(
        src,
        (
            reported_band("text", "Text tokens", "Text tokens, direct API price per 1 million tokens", *text, is_base=True),
            reported_band("audio", "Audio tokens", "Audio tokens, direct API price per 1 million tokens", *audio),
        ),
    ).model_copy(update={"note": note})


def _model(
    model_id: str,
    name: str,
    api_id: str,
    tier: ModelTier,
    reason: str,
    released: date,
    context: int | None,
    inputs: tuple[Modality, ...],
    outputs: tuple[Modality, ...],
    pricing: ModelPricing,
    spec: SourceReference,
) -> ModelRecord:
    return ModelRecord(
        id=model_id,
        display_name=name,
        api_model_id=api_id,
        provider_id="openai",
        tier=tier,
        tier_reason=reason,
        release_date=released,
        context_window_tokens=context,
        input_modalities=inputs,
        output_modalities=outputs,
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=pricing,
        specification_source=spec,
        verified_at=STAGE_DATE,
        archived_at=STAGE_DATE,
    )


FRONTIER, MID, LITE = ModelTier.FRONTIER, ModelTier.MID_RANGE, ModelTier.LITE

MODELS: tuple[ModelRecord, ...] = (
    _model(
        "gpt-3-5-turbo-0301", "GPT-3.5 Turbo (0301)", "gpt-3.5-turbo-0301", MID,
        "Mid-range at release (March 2023): the ChatGPT model family offered in the API below GPT-4; "
        "the gpt-3.5-turbo alias tracked the recommended stable snapshot.",
        date(2023, 3, 1), None, TEXT, TEXT,
        _priced(CHATGPT_API, 2.0, 2.0, f"{PER_1K} One price, $0.002 per 1K tokens, for input and output. "
                "On 2023-06-13 gpt-3.5-turbo input fell to $0.0015 per 1K (Function calling post). "
                "Context: the Function calling post calls it only the standard 4k version, no exact figure."),
        CHATGPT_API,
    ),
    _model(
        "gpt-3-5-turbo-0613", "GPT-3.5 Turbo (0613)", "gpt-3.5-turbo-0613", MID,
        "Mid-range at release (June 2023): updated GPT-3.5 Turbo with function calling, below GPT-4; "
        "the gpt-3.5-turbo alias was upgraded to it on June 27, 2023.",
        date(2023, 6, 13), None, TEXT, TEXT,
        _priced(FUNCTION_CALLING, 1.5, 2.0, f"{PER_1K} $0.0015 input / $0.002 output per 1K for gpt-3.5-turbo. "
                "Context: the post says only 'the standard 4k version', no exact figure."),
        FUNCTION_CALLING,
    ),
    _model(
        "gpt-3-5-turbo-16k-0613", "GPT-3.5 Turbo 16K (0613)", "gpt-3.5-turbo-16k-0613", MID,
        "Mid-range at release (June 2023): 16K-context GPT-3.5 Turbo (alias gpt-3.5-turbo-16k), below GPT-4.",
        date(2023, 6, 13), 16_385, TEXT, TEXT,
        _priced(FUNCTION_CALLING, 3.0, 4.0, f"{PER_1K} $0.003 input / $0.004 output per 1K."),
        DOC_GPT35_TURBO_16K_0613,
    ),
    _model(
        "babbage-002", "babbage-002", "babbage-002", LITE,
        "Lite at release (August 2023): replacement GPT-3 base model (for ada and babbage) for the "
        "Completions API and fine-tuning, below GPT-3.5 Turbo and GPT-4.",
        date(2023, 8, 22), None, TEXT, TEXT,
        not_reported_pricing(FINE_TUNING, "The launch post gives no readable price for babbage-002; "
                             + DOCS_ONLY.format("$0.40 input / $0.40 output")),
        DOC_BABBAGE_002,
    ),
    _model(
        "davinci-002", "davinci-002", "davinci-002", LITE,
        "Lite at release (August 2023): replacement GPT-3 base model (for curie and davinci) for the "
        "Completions API and fine-tuning, below GPT-3.5 Turbo and GPT-4.",
        date(2023, 8, 22), None, TEXT, TEXT,
        not_reported_pricing(FINE_TUNING, "The launch post gives no readable price for davinci-002; "
                             + DOCS_ONLY.format("$2 input / $2 output")),
        DOC_DAVINCI_002,
    ),
    _model(
        "gpt-3-5-turbo-1106", "GPT-3.5 Turbo (1106)", "gpt-3.5-turbo-1106", MID,
        "Mid-range at release (November 2023): updated GPT-3.5 Turbo with a 16K default context, below GPT-4 Turbo.",
        date(2023, 11, 6), 16_385, TEXT, TEXT,
        _priced(DEVDAY, 1.0, 2.0, f"{PER_1K} $0.001 input / $0.002 output per 1K."),
        DOC_GPT35_TURBO,
    ),
    _model(
        "gpt-3-5-turbo-0125", "GPT-3.5 Turbo (0125)", "gpt-3.5-turbo-0125", MID,
        "Mid-range at release (February 2024): updated GPT-3.5 Turbo below GPT-4 Turbo; the gpt-3.5-turbo "
        "alias moved to it two weeks after launch.",
        date(2024, 2, 1), 16_385, TEXT, TEXT,
        _priced(JAN_2024, 0.5, 1.5, f"{PER_1K} $0.0005 input / $0.0015 output per 1K, announced 2024-01-25; "
                "the changelog dates the release 2024-02-01."),
        DOC_GPT35_TURBO,
    ),
    _model(
        "gpt-4-0314", "GPT-4 (0314)", "gpt-4-0314", FRONTIER,
        "Frontier at release (March 2023): OpenAI's flagship; the gpt-4 alias pointed to this pinned snapshot.",
        date(2023, 3, 14), 8_192, TEXT, TEXT,
        _priced(GPT4_RESEARCH, 30.0, 60.0, f"{PER_1K} $0.03 prompt / $0.06 completion per 1K."),
        GPT4_RESEARCH,
    ),
    _model(
        "gpt-4-32k-0314", "GPT-4 32K (0314)", "gpt-4-32k-0314", FRONTIER,
        "Frontier at release (March 2023): limited-access 32K-context GPT-4; the gpt-4-32k alias pointed "
        "to this pinned snapshot.",
        date(2023, 3, 14), 32_768, TEXT, TEXT,
        _priced(GPT4_RESEARCH, 60.0, 120.0, f"{PER_1K} $0.06 prompt / $0.12 completion per 1K."),
        GPT4_RESEARCH,
    ),
    _model(
        "gpt-4-0613", "GPT-4 (0613)", "gpt-4-0613", FRONTIER,
        "Frontier at release (June 2023): updated GPT-4 with function calling; the gpt-4 alias was upgraded "
        "to it on June 27, 2023.",
        date(2023, 6, 13), 8_192, TEXT, TEXT,
        not_reported_pricing(FUNCTION_CALLING, "The launch post states no price for gpt-4-0613; "
                             + DOCS_ONLY.format("$30 input / $60 output for gpt-4")),
        DOC_GPT4,
    ),
    _model(
        "gpt-4-32k-0613", "GPT-4 32K (0613)", "gpt-4-32k-0613", FRONTIER,
        "Frontier at release (June 2023): 32K-context version of gpt-4-0613; the gpt-4-32k alias was "
        "upgraded to it on June 27, 2023.",
        date(2023, 6, 13), None, TEXT, TEXT,
        not_reported_pricing(FUNCTION_CALLING, "The launch post states no price for gpt-4-32k-0613. "
                             "Context: described only as an extended context length."),
        FUNCTION_CALLING,
    ),
    _model(
        "gpt-4-1106-preview", "GPT-4 Turbo Preview (1106)", "gpt-4-1106-preview", FRONTIER,
        "Frontier at release (November 2023): GPT-4 Turbo preview, OpenAI's most capable model with a 128K context.",
        date(2023, 11, 6), 128_000, TEXT, TEXT,
        _priced(DEVDAY, 10.0, 30.0, f"{PER_1K} $0.01 input / $0.03 output per 1K."),
        DEVDAY,
    ),
    _model(
        "gpt-4-1106-vision-preview", "GPT-4 Turbo with Vision Preview (1106)", "gpt-4-1106-vision-preview", FRONTIER,
        "Frontier at release (November 2023): GPT-4 Turbo with image input, launched under the "
        "gpt-4-vision-preview alias.",
        date(2023, 11, 6), 128_000, TEXT_IMAGE, TEXT,
        not_reported_pricing(DEVDAY, "The launch post gives no separate token price for the vision preview; "
                             "it says image pricing depends on size, e.g. a 1080x1080 image costs $0.00765."),
        DEVDAY,
    ),
    _model(
        "gpt-4-0125-preview", "GPT-4 Turbo Preview (0125)", "gpt-4-0125-preview", FRONTIER,
        "Frontier at release (January 2024): updated GPT-4 Turbo preview; the new gpt-4-turbo-preview "
        "alias pointed to the latest preview.",
        date(2024, 1, 25), 128_000, TEXT, TEXT,
        not_reported_pricing(JAN_2024, "The launch post states no price for gpt-4-0125-preview; "
                             + DOCS_ONLY.format("$10 input / $30 output for gpt-4-turbo-preview")),
        JAN_2024,
    ),
    _model(
        "gpt-4-turbo-2024-04-09", "GPT-4 Turbo (2024-04-09)", "gpt-4-turbo-2024-04-09", FRONTIER,
        "Frontier at release (April 2024): generally available GPT-4 Turbo with vision; default snapshot "
        "of the gpt-4-turbo alias.",
        date(2024, 4, 9), 128_000, TEXT_IMAGE, TEXT,
        not_reported_pricing(CHANGELOG, "The release entry states no price; "
                             + DOCS_ONLY.format("$10 input / $30 output")),
        DOC_GPT4_TURBO,
    ),
    _model(
        "gpt-4o-2024-05-13", "GPT-4o (2024-05-13)", "gpt-4o-2024-05-13", FRONTIER,
        "Frontier at release (May 2024): GPT-4o, OpenAI's new flagship, offered in the API as a text and vision model.",
        date(2024, 5, 13), 128_000, TEXT_IMAGE, TEXT,
        not_reported_pricing(HELLO_GPT4O, "The launch post gives no dollar price, only 'half the price' of "
                             "GPT-4 Turbo."),
        DOC_GPT4O,
    ),
    _model(
        "gpt-4o-mini-2024-07-18", "GPT-4o mini (2024-07-18)", "gpt-4o-mini-2024-07-18", LITE,
        "Lite at release (July 2024): OpenAI's affordable small model for fast, lightweight tasks; the only "
        "snapshot of the gpt-4o-mini alias.",
        date(2024, 7, 18), 128_000, TEXT_IMAGE, TEXT,
        _priced(GPT4O_MINI, 0.15, 0.60, "15 cents per 1M input and 60 cents per 1M output tokens at launch."),
        DOC_GPT4O_MINI,
    ),
    _model(
        "gpt-4o-2024-08-06", "GPT-4o (2024-08-06)", "gpt-4o-2024-08-06", FRONTIER,
        "Frontier at release (August 2024): newest GPT-4o flagship snapshot with Structured Outputs; now the "
        "default snapshot of the gpt-4o alias.",
        date(2024, 8, 6), 128_000, TEXT_IMAGE, TEXT,
        _priced(STRUCTURED_OUTPUTS, 2.5, 10.0, "$2.50 per 1M input and $10.00 per 1M output tokens at launch."),
        DOC_GPT4O,
    ),
    _model(
        "o1-preview-2024-09-12", "o1-preview (2024-09-12)", "o1-preview-2024-09-12", FRONTIER,
        "Frontier at release (September 2024): first o1 reasoning model, for hard problems in science, coding "
        "and math; default snapshot of the o1-preview alias.",
        date(2024, 9, 12), 128_000, TEXT, TEXT,
        not_reported_pricing(O1_PREVIEW_LAUNCH, "The launch post states no price; "
                             + DOCS_ONLY.format("$15 input / $7.50 cached input / $60 output")),
        DOC_O1_PREVIEW,
    ),
    _model(
        "o1-mini-2024-09-12", "o1-mini (2024-09-12)", "o1-mini-2024-09-12", MID,
        "Mid-range at release (September 2024): cost-efficient reasoning model, 80% cheaper than o1-preview; "
        "default snapshot of the o1-mini alias.",
        date(2024, 9, 12), 128_000, TEXT, TEXT,
        not_reported_pricing(O1_MINI_LAUNCH, "The launch post gives no dollar price, only '80% cheaper' than "
                             "o1-preview; " + DOCS_ONLY.format("$1.10 input / $0.55 cached input / $4.40 output")),
        DOC_O1_MINI,
    ),
    _model(
        "gpt-4o-realtime-preview-2024-10-01", "GPT-4o Realtime Preview (2024-10-01)",
        "gpt-4o-realtime-preview-2024-10-01", FRONTIER,
        "Frontier at release (October 2024): GPT-4o speech-to-speech preview powering the Realtime API "
        "(alias gpt-4o-realtime-preview).",
        date(2024, 10, 1), None, TEXT_AUDIO, TEXT_AUDIO,
        _audio_bands(REALTIME_API, (5.0, None, 20.0), (100.0, None, 200.0),
                     "Launch prices. Cached input ($2.50 text, $20 audio per 1M) added 2024-10-30. Context: the "
                     "docs page gives 32,000 for the family without saying it applies to this snapshot."),
        DOC_GPT4O_REALTIME,
    ),
    _model(
        "gpt-4o-audio-preview-2024-10-01", "GPT-4o Audio Preview (2024-10-01)",
        "gpt-4o-audio-preview-2024-10-01", FRONTIER,
        "Frontier at release (October 2024): GPT-4o audio input and output in Chat Completions, same "
        "underlying model as the Realtime API (alias gpt-4o-audio-preview).",
        date(2024, 10, 17), None, TEXT_AUDIO, TEXT_AUDIO,
        _audio_bands(REALTIME_API, (5.0, None, 20.0), (100.0, None, 200.0),
                     "The Realtime API post says audio in Chat Completions is the same price as the Realtime "
                     "API. Context: the docs page gives 128,000 for the family without saying it applies to "
                     "this snapshot."),
        DOC_GPT4O_AUDIO,
    ),
    _model(
        "gpt-4o-2024-11-20", "GPT-4o (2024-11-20)", "gpt-4o-2024-11-20", FRONTIER,
        "Frontier at release (November 2024): newest snapshot of GPT-4o, OpenAI's flagship GPT model.",
        date(2024, 11, 20), 128_000, TEXT_IMAGE, TEXT,
        not_reported_pricing(CHANGELOG, "The release entry states no price; "
                             + DOCS_ONLY.format("$2.50 input / $1.25 cached input / $10 output for gpt-4o")),
        DOC_GPT4O,
    ),
    _model(
        "o1-2024-12-17", "o1 (2024-12-17)", "o1-2024-12-17", FRONTIER,
        "Frontier at release (December 2024): o1 reasoning model, successor to o1-preview; default snapshot "
        "of the o1 alias.",
        date(2024, 12, 17), 200_000, TEXT_IMAGE, TEXT,
        not_reported_pricing(O1_DEVELOPERS, "The launch post states no price; "
                             + DOCS_ONLY.format("$15 input / $7.50 cached input / $60 output")),
        DOC_O1,
    ),
    _model(
        "gpt-4o-realtime-preview-2024-12-17", "GPT-4o Realtime Preview (2024-12-17)",
        "gpt-4o-realtime-preview-2024-12-17", FRONTIER,
        "Frontier at release (December 2024): updated GPT-4o Realtime API snapshot with improved voice quality.",
        date(2024, 12, 17), None, TEXT_AUDIO, TEXT_AUDIO,
        not_reported_pricing(O1_DEVELOPERS, "The launch post gives audio prices only: $40 per 1M input, $80 "
                             "per 1M output, $2.50 per 1M cached audio input; no text-token price. Context: "
                             "the docs page gives 32,000 for the family without saying it applies to this snapshot."),
        DOC_GPT4O_REALTIME,
    ),
    _model(
        "gpt-4o-audio-preview-2024-12-17", "GPT-4o Audio Preview (2024-12-17)",
        "gpt-4o-audio-preview-2024-12-17", FRONTIER,
        "Frontier at release (December 2024): Chat Completions version of the December GPT-4o realtime snapshot.",
        date(2024, 12, 17), None, TEXT_AUDIO, TEXT_AUDIO,
        not_reported_pricing(O1_DEVELOPERS, "The launch post states no price for the Chat Completions snapshot. "
                             "Context: the docs page gives 128,000 for the family without saying it applies "
                             "to this snapshot."),
        DOC_GPT4O_AUDIO,
    ),
    _model(
        "gpt-4o-mini-realtime-preview-2024-12-17", "GPT-4o mini Realtime Preview (2024-12-17)",
        "gpt-4o-mini-realtime-preview-2024-12-17", LITE,
        "Lite at release (December 2024): GPT-4o mini brought to the Realtime API, OpenAI's most "
        "cost-efficient small model.",
        date(2024, 12, 17), 16_000, TEXT_AUDIO, TEXT_AUDIO,
        _audio_bands(O1_DEVELOPERS, (0.60, 0.30, 2.40), (10.0, 0.30, 20.0),
                     "Launch prices; cached audio and text both $0.30 per 1M."),
        DOC_GPT4O_MINI_REALTIME,
    ),
    _model(
        "gpt-4o-mini-audio-preview-2024-12-17", "GPT-4o mini Audio Preview (2024-12-17)",
        "gpt-4o-mini-audio-preview-2024-12-17", LITE,
        "Lite at release (December 2024): Chat Completions version of the GPT-4o mini realtime snapshot.",
        date(2024, 12, 17), 128_000, TEXT_AUDIO, TEXT_AUDIO,
        not_reported_pricing(O1_DEVELOPERS, "The launch post states no price for the Chat Completions snapshot; "
                             + DOCS_ONLY.format("$0.15 / $0.60 text and $10 / $20 audio (input / output)")),
        DOC_GPT4O_MINI_AUDIO,
    ),
)


def _score(model_id: str, benchmark_id: str, value: float, src: SourceReference, *setup: tuple[str, str]) -> BenchmarkScore:
    return BenchmarkScore(
        model_id=model_id,
        benchmark_id=benchmark_id,
        value=value,
        setup=tuple(SetupDetail(label=label, value=text) for label, text in setup),
        source=src,
    )


SHOTS = "Shots"
METRIC = "Metric"
ALSO = "Also reported"
SNAPSHOT = ("Snapshot", "o1-2024-12-17")
SIMPLE_EVALS = ("Harness", "simple-evals with the API assistant system message prompt")
AIME_HS = ("Dataset", "the high school AIME; the same sentence gives o1 74.4, which Learning to reason with LLMs "
           "lists as AIME (2024) pass@1")

SCORES: tuple[BenchmarkScore, ...] = (
    # GPT-4 Technical Report, Table 2 (GPT-4 column; launch snapshot gpt-4-0314).
    _score("gpt-4-0314", "mmlu", 86.4, GPT4_REPORT, (SHOTS, "5-shot"),
           (ALSO, "85.5 (3-shot, English, GPT-4 launch post)")),
    _score("gpt-4-0314", "hellaswag", 95.3, GPT4_REPORT, (SHOTS, "10-shot")),
    _score("gpt-4-0314", "arc-challenge", 96.3, GPT4_REPORT, (SHOTS, "25-shot")),
    _score("gpt-4-0314", "winogrande", 87.5, GPT4_REPORT, (SHOTS, "5-shot")),
    _score("gpt-4-0314", "humaneval", 67.0, GPT4_REPORT, (SHOTS, "0-shot")),
    _score("gpt-4-0314", "drop", 80.9, GPT4_REPORT, (SHOTS, "3-shot"), (METRIC, "F1")),
    _score("gpt-4-0314", "gsm8k", 92.0, GPT4_REPORT, (SHOTS, "5-shot chain-of-thought"),
           ("Note", "Part of the GSM-8K training set was in GPT-4's pre-training mix")),
    # GPT-4o mini launch post.
    _score("gpt-4o-mini-2024-07-18", "mmlu", 82.0, GPT4O_MINI, SIMPLE_EVALS),
    _score("gpt-4o-mini-2024-07-18", "mgsm", 87.0, GPT4O_MINI, SIMPLE_EVALS),
    _score("gpt-4o-mini-2024-07-18", "humaneval", 87.2, GPT4O_MINI, SIMPLE_EVALS),
    _score("gpt-4o-mini-2024-07-18", "mmmu", 59.4, GPT4O_MINI, SIMPLE_EVALS),
    # o1-preview: Learning to reason with LLMs, main-body Codeforces chart (Appendix A skipped per rule 4).
    _score("o1-preview-2024-09-12", "codeforces", 1258, LEARNING_TO_REASON, (METRIC, "Elo"),
           (ALSO, "62nd percentile")),
    # o1-preview: launch-day o1-mini post charts and text that name it.
    _score("o1-preview-2024-09-12", "aime-2024", 44.6, O1_MINI_LAUNCH, AIME_HS,
           (ALSO, "42.0 (AIME 2024 pass@1, o1 developers post)")),
    _score("o1-preview-2024-09-12", "gpqa-diamond", 73.3, O1_MINI_LAUNCH, ("Prompting", "Diamond, 0-shot CoT"),
           (ALSO, "73.3 (o1 developers post)")),
    _score("o1-preview-2024-09-12", "math-500", 85.5, O1_MINI_LAUNCH, ("Prompting", "0-shot CoT"),
           (ALSO, "85.5 (labelled MATH pass@1, o1 developers post)")),
    _score("o1-preview-2024-09-12", "mmlu", 90.8, O1_MINI_LAUNCH, ("Prompting", "0-shot CoT"),
           (ALSO, "90.8 (pass@1, o1 developers post)")),
    _score("o1-preview-2024-09-12", "humaneval", 92.4, O1_MINI_LAUNCH, (METRIC, "Accuracy")),
    # o1-preview: December o1 post table (o1-preview column).
    _score("o1-preview-2024-09-12", "swe-bench-verified", 41.3, O1_DEVELOPERS, ("Comparison", "o1-preview column")),
    _score("o1-preview-2024-09-12", "mgsm", 90.8, O1_DEVELOPERS, (METRIC, "pass@1")),
    _score("o1-preview-2024-09-12", "simpleqa", 42.4, O1_DEVELOPERS, ("Comparison", "o1-preview column")),
    # o1-mini launch post.
    _score("o1-mini-2024-09-12", "aime-2024", 70.0, O1_MINI_LAUNCH, AIME_HS),
    _score("o1-mini-2024-09-12", "codeforces", 1650, O1_MINI_LAUNCH, (METRIC, "Elo, about the 86th percentile")),
    _score("o1-mini-2024-09-12", "humaneval", 92.4, O1_MINI_LAUNCH, (METRIC, "Accuracy")),
    _score("o1-mini-2024-09-12", "mmlu", 85.2, O1_MINI_LAUNCH, ("Prompting", "0-shot CoT")),
    _score("o1-mini-2024-09-12", "gpqa-diamond", 60.0, O1_MINI_LAUNCH, ("Prompting", "Diamond, 0-shot CoT")),
    _score("o1-mini-2024-09-12", "math-500", 90.0, O1_MINI_LAUNCH, ("Prompting", "0-shot CoT")),
    # o1-2024-12-17: OpenAI o1 and new tools for developers.
    _score("o1-2024-12-17", "gpqa-diamond", 75.7, O1_DEVELOPERS, SNAPSHOT),
    _score("o1-2024-12-17", "mmlu", 91.8, O1_DEVELOPERS, (METRIC, "pass@1")),
    _score("o1-2024-12-17", "swe-bench-verified", 48.9, O1_DEVELOPERS, SNAPSHOT),
    _score("o1-2024-12-17", "math-500", 96.4, O1_DEVELOPERS, (METRIC, "pass@1"),
           ("Dataset", "page labels it MATH; o1-preview's 85.5 in the same row is labelled MATH-500 in the "
            "o1-mini launch post")),
    _score("o1-2024-12-17", "aime-2024", 79.2, O1_DEVELOPERS, (METRIC, "pass@1")),
    _score("o1-2024-12-17", "mgsm", 89.3, O1_DEVELOPERS, (METRIC, "pass@1")),
    _score("o1-2024-12-17", "mmmu", 77.3, O1_DEVELOPERS, (METRIC, "pass@1")),
    _score("o1-2024-12-17", "mathvista", 71.0, O1_DEVELOPERS, (METRIC, "pass@1")),
    _score("o1-2024-12-17", "simpleqa", 42.6, O1_DEVELOPERS, SNAPSHOT),
)

BENCHMARKS = ()
