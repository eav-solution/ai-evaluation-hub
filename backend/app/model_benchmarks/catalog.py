"""Curated, provider-published model benchmark catalog.

The catalog is deliberately static: it is an audited product record, not a
runtime scraper.  Every URL below is an official first-party source; each one
carries the date it was last checked, and the catalog date below is the most
recent audit pass.  A missing provider disclosure stays missing rather than
becoming an inferred score or a third-party hosting price.

To replace a model or benchmark, set `archived_at` on the old record and add the
new one. Never delete a record: archived records feed the Older models card.

Models released before this catalog existed (since 2022-11-30) live in
`history/<provider>.py`, one module per backfill stage, and are merged below.
"""

from datetime import date

from app.model_benchmarks.types import (
    Availability,
    BenchmarkCategory,
    BenchmarkDefinition,
    BenchmarkInformation,
    BenchmarkScore,
    BenchmarkTrack,
    ModelBenchmarkCatalog,
    ModelRecord,
    ModelTier,
    Modality,
    PricingBand,
    ProviderRecord,
    ScoreDirection,
    SetupDetail,
    SourceReference,
    WeightsStatus,
)
from app.model_benchmarks import history
from app.model_benchmarks.builders import (
    not_applicable_pricing as _not_applicable_pricing,
    not_reported_pricing as _not_reported_pricing,
    reported_band as _reported_band,
    reported_pricing as _reported_pricing,
    reported_pricing_bands as _reported_pricing_bands,
    source as _builder_source,
)
from app.model_benchmarks.validation import validate_catalog


PRIOR_VERIFIED_AT = date(2026, 8, 15)
AUGUST_AUDIT_AT = date(2026, 8, 29)
LAST_VERIFIED_AT = date(2026, 12, 5)  # the 12/05 audit pass; the catalog date is CATALOG_VERIFIED_AT below
JULY_AUDIT_AT = date(2026, 7, 13)
ARCHIVED_AT = date(2026, 12, 5)
DECEMBER_UPDATE_AT = date(2026, 12, 17)
LATE_DECEMBER_UPDATE_AT = date(2026, 12, 19)


def _source(
    title: str,
    publisher: str,
    provider_id: str | None,
    url: str,
    published_at: date | None,
    verified_at: date = PRIOR_VERIFIED_AT,
) -> SourceReference:
    return _builder_source(
        title, publisher, provider_id, url, published_at, verified_at=verified_at
    )


SWE_BENCH_PRO_SOURCE = _source(
    "SWE-bench Pro public leaderboard",
    "Scale Labs",
    None,
    "https://labs.scale.com/leaderboard/swe_bench_pro_public",
    None,
)
TERMINAL_BENCH_21_SOURCE = _source(
    "Terminal-Bench 2.1",
    "Terminal-Bench",
    None,
    "https://www.tbench.ai/news/terminal-bench-2-1",
    None,
)
DEEP_SWE_11_SOURCE = _source(
    "DeepSWE v1.1",
    "Datacurve",
    None,
    "https://deepswe.datacurve.ai/blog/deepswe-v1-1",
    date(2026, 6, 14),
    verified_at=AUGUST_AUDIT_AT,
)
DEEP_SWE_10_SOURCE = _source(
    "DeepSWE - Measuring frontier coding agents on original, long-horizon engineering tasks",
    "Datacurve",
    None,
    "https://deepswe.datacurve.ai/blog/deepswe",
    date(2026, 5, 26),
    verified_at=LATE_DECEMBER_UPDATE_AT,
)
GPQA_SOURCE = _source(
    "GPQA: A Graduate-Level Google-Proof Q&A Benchmark",
    "Rein et al.",
    None,
    "https://arxiv.org/abs/2311.12022",
    date(2023, 11, 20),
    verified_at=LATE_DECEMBER_UPDATE_AT,
)
AIME_2026_SOURCE = _source(
    "2026 AIME I — Problems & Online Timed Exam",
    "LIVE by Po-Shen Loh (problems used with permission of the MAA)",
    None,
    "https://live.poshenloh.com/past-contests/aime/2026I",
    None,
    verified_at=LATE_DECEMBER_UPDATE_AT,
)
TERMINAL_BENCH_30_SOURCE = _source(
    "Terminal-Bench 3.0",
    "Terminal-Bench",
    None,
    "https://www.tbench.ai/news/terminal-bench-3-0",
    date(2026, 7, 30),
    verified_at=AUGUST_AUDIT_AT,
)
MMMU_PRO_SOURCE = _source(
    "MMMU-Pro benchmark",
    "MMMU Benchmark",
    None,
    "https://github.com/MMMU-Benchmark/MMMU",
    None,
)
CHARXIV_SOURCE = _source(
    "CharXiv benchmark",
    "CharXiv",
    None,
    "https://charxiv.github.io/",
    None,
)

SWE_BENCH_VERIFIED_SOURCE = _source(
    "SWE-bench Verified",
    "SWE-bench",
    None,
    "https://www.swebench.com/verified.html",
    None,
    verified_at=LAST_VERIFIED_AT,
)
TERMINAL_BENCH_40_SOURCE = _source(
    "Terminal-Bench 4.0",
    "Terminal-Bench",
    None,
    "https://www.tbench.ai/news/terminal-bench-4-0",
    None,
    verified_at=LAST_VERIFIED_AT,
)
TERMINAL_BENCH_41_SOURCE = _source(
    "Terminal-Bench 4.1",
    "Terminal-Bench",
    None,
    "https://www.tbench.ai/news/terminal-bench-4-1",
    None,
    verified_at=LAST_VERIFIED_AT,
)
TERMINAL_BENCH_SCIENCE_SOURCE = _source(
    "Terminal-Bench-Science 0.1",
    "Terminal-Bench",
    None,
    "https://www.tbench.ai/news/terminal-bench-science-0-1",
    None,
    verified_at=LAST_VERIFIED_AT,
)
HLE_SOURCE = _source(
    "Humanity's Last Exam",
    "Center for AI Safety and Scale AI",
    None,
    "https://lastexam.ai/",
    None,
    verified_at=LAST_VERIFIED_AT,
)
OSWORLD_21_SOURCE = _source(
    "OSWorld 2.1 Release",
    "XLANG Lab, University of Hong Kong",
    None,
    "https://github.com/xlang-ai/OSWorld-V2/releases/tag/osworld-v2.1",
    date(2026, 9, 16),
    verified_at=LATE_DECEMBER_UPDATE_AT,
)
OSWORLD_VERIFIED_SOURCE = _source(
    "OSWorld: Benchmarking Multimodal Agents for Open-Ended Tasks in Real Computer Environments",
    "XLANG Lab, University of Hong Kong",
    None,
    "https://osworld-v1.xlang.ai/",
    None,
    verified_at=LAST_VERIFIED_AT,
)
CHARTOGRAPHY_SOURCE = _source(
    "Chartography Benchmark",
    "Surge AI",
    None,
    "https://surgehq.ai/benchmarks/chartography",
    None,
    verified_at=LAST_VERIFIED_AT,
)
FRONTIERCODE_20_SOURCE = _source(
    "FrontierCode 2.0",
    "Cognition",
    None,
    "https://cognition.com/blog/frontier-code-2.0",
    date(2026, 10, 27),
    verified_at=LAST_VERIFIED_AT,
)
NL2REPO_SOURCE = _source(
    "NL2Repo-Bench: Towards Long-Horizon Repository Generation Evaluation of Coding Agents",
    "ByteDance Seed and M-A-P",
    None,
    "https://arxiv.org/abs/2512.12730",
    date(2025, 12, 14),
    verified_at=LAST_VERIFIED_AT,
)
TOOLATHLON_SOURCE = _source(
    "The Tool Decathlon (Toolathlon)",
    "HKUST NLP",
    None,
    "https://toolathlon.xyz/",
    None,
    verified_at=LAST_VERIFIED_AT,
)
SEC_BENCH_PRO_SOURCE = _source(
    "SEC-bench Pro",
    "SEC-bench",
    None,
    "https://sec-bench.github.io/",
    None,
    verified_at=LAST_VERIFIED_AT,
)
BROWSECOMP_SOURCE = _source(
    "BrowseComp: a benchmark for browsing agents",
    "OpenAI",
    None,
    "https://openai.com/index/browsecomp/",
    date(2025, 4, 10),
    verified_at=LAST_VERIFIED_AT,
)
CYBERGYM_SOURCE = _source(
    "CyberGym: Evaluating AI Agents' Real-World Cybersecurity Capabilities at Scale",
    "UC Berkeley RDI",
    None,
    "https://rdi.berkeley.edu/blog/cybergym/",
    date(2025, 10, 8),
    verified_at=LAST_VERIFIED_AT,
)
BABYVISION_SOURCE = _source(
    "BabyVision: Visual Reasoning Beyond Language",
    "UniPat AI",
    None,
    "https://arxiv.org/abs/2601.06521",
    date(2026, 1, 10),
    verified_at=LAST_VERIFIED_AT,
)



# OpenAI
OPENAI_GPT_62_SYSTEM_CARD = _source(
    "GPT-6.2 System Card",
    "OpenAI",
    "openai",
    "https://deploymentsafety.openai.com/gpt-6-2-astra-sol",
    date(2026, 11, 17),
    verified_at=LAST_VERIFIED_AT,
)
OPENAI_GPT_6_SOL_LUNA = _source(
    "Introducing GPT-6 Sol and Luna",
    "OpenAI",
    "openai",
    "https://openai.com/index/introducing-gpt-6-sol-and-luna/",
    None,
    verified_at=LAST_VERIFIED_AT,
)
OPENAI_GPT_62_ASTRA_MODEL = _source(
    "GPT-6.2 Astra model documentation",
    "OpenAI",
    "openai",
    "https://developers.openai.com/api/docs/models/gpt-6.2-astra",
    None,
    verified_at=LAST_VERIFIED_AT,
)
OPENAI_GPT_62_SOL_MODEL = _source(
    "GPT-6.2 Sol model documentation",
    "OpenAI",
    "openai",
    "https://developers.openai.com/api/docs/models/gpt-6.2-sol",
    None,
    verified_at=LAST_VERIFIED_AT,
)
OPENAI_GPT_63_ASTRA = _source(
    "Introducing GPT-6.3 Astra",
    "OpenAI",
    "openai",
    "https://openai.com/index/introducing-gpt-6-3-astra/",
    date(2026, 12, 11),
    verified_at=LATE_DECEMBER_UPDATE_AT,
)
OPENAI_GPT_63_SYSTEM_CARD = _source(
    "GPT-6.3 Astra System Card",
    "OpenAI",
    "openai",
    "https://deploymentsafety.openai.com/gpt-6-3-astra",
    date(2026, 12, 11),
    verified_at=DECEMBER_UPDATE_AT,
)
OPENAI_GPT_63_ASTRA_MODEL = _source(
    "GPT-6.3 Astra model documentation",
    "OpenAI",
    "openai",
    "https://developers.openai.com/api/docs/models/gpt-6.3-astra",
    None,
    verified_at=DECEMBER_UPDATE_AT,
)
OPENAI_GPT_6_LUNA_MODEL = _source(
    "GPT-6 Luna model documentation",
    "OpenAI",
    "openai",
    "https://developers.openai.com/api/docs/models/gpt-6-luna",
    None,
    verified_at=LAST_VERIFIED_AT,
)
OPENAI_GPT_6_OCTOBER = _source(
    "GPT-6 Sol and GPT-6 Luna: October 2026 update",
    "OpenAI",
    "openai",
    "https://deploymentsafety.openai.com/gpt-6-october",
    date(2026, 10, 7),
    verified_at=LAST_VERIFIED_AT,
)
OPENAI_PRICING = _source(
    "OpenAI API pricing",
    "OpenAI",
    "openai",
    "https://developers.openai.com/api/docs/pricing",
    None,
    verified_at=LAST_VERIFIED_AT,
)

# Anthropic
ANTHROPIC_FABLE_52 = _source(
    "Introducing Claude Fable 5.2 and Claude Mythos 5.2",
    "Anthropic",
    "anthropic",
    "https://www.anthropic.com/claude-fable-and-mythos-5-2",
    date(2026, 11, 9),
    verified_at=LAST_VERIFIED_AT,
)
ANTHROPIC_OPUS_55 = _source(
    "Introducing Claude Opus 5.5",
    "Anthropic",
    "anthropic",
    "https://www.anthropic.com/claude-opus-5-5",
    date(2026, 9, 22),
    verified_at=LAST_VERIFIED_AT,
)
ANTHROPIC_SONNET_55 = _source(
    "Introducing Claude Sonnet 5.5",
    "Anthropic",
    "anthropic",
    "https://www.anthropic.com/claude-sonnet-5-5",
    date(2026, 9, 28),
    verified_at=LAST_VERIFIED_AT,
)
ANTHROPIC_HAIKU_55 = _source(
    "Introducing Claude Haiku 5.5",
    "Anthropic",
    "anthropic",
    "https://www.anthropic.com/claude-haiku-5-5",
    date(2026, 10, 7),
    verified_at=LAST_VERIFIED_AT,
)
ANTHROPIC_API_PRICING = _source(
    "Claude API model pricing",
    "Anthropic",
    "anthropic",
    "https://platform.claude.com/docs/en/about-claude/pricing",
    None,
    verified_at=LAST_VERIFIED_AT,
)

# Google
GOOGLE_GEMINI_4_CARBON = _source(
    "Gemini 4 Carbon model card",
    "Google DeepMind",
    "google",
    "https://deepmind.google/models/model-cards/gemini-4-carbon/",
    date(2026, 11, 10),
    verified_at=LAST_VERIFIED_AT,
)
GOOGLE_GEMINI_4_NEON = _source(
    "Gemini 4 Neon model card",
    "Google DeepMind",
    "google",
    "https://deepmind.google/models/model-cards/gemini-4-neon/",
    date(2026, 11, 18),
    verified_at=LAST_VERIFIED_AT,
)
GOOGLE_GEMINI_4_HYDROGEN = _source(
    "Gemini 4 Hydrogen model card",
    "Google DeepMind",
    "google",
    "https://deepmind.google/models/model-cards/gemini-4-hydrogen/",
    date(2026, 11, 12),
    verified_at=LAST_VERIFIED_AT,
)
GOOGLE_GEMINI_HELIUM = _source(
    "Gemini Helium model card",
    "Google DeepMind",
    "google",
    "https://deepmind.google/models/model-cards/gemini-helium/",
    date(2026, 12, 18),
    verified_at=LATE_DECEMBER_UPDATE_AT,
)
GOOGLE_GEMINI_HELIUM_DOCS = _source(
    "What's new in Gemini Helium (Gemini API)",
    "Google",
    "google",
    "https://aistudio.google.com/docs/whats-new-gemini-helium",
    None,
    verified_at=LATE_DECEMBER_UPDATE_AT,
)
GOOGLE_API_PRICING = _source(
    "Gemini Developer API pricing",
    "Google",
    "google",
    "https://aistudio.google.com/docs/pricing",
    None,
    verified_at=LAST_VERIFIED_AT,
)

# Meta
META_MUSE_WONDER = _source(
    "Muse Wonder model overview",
    "Meta",
    "meta",
    "https://dev.meta.ai/models/muse-wonder",
    None,
    verified_at=LAST_VERIFIED_AT,
)
META_MUSE_SPARK = _source(
    "Muse Spark model overview",
    "Meta",
    "meta",
    "https://dev.meta.ai/models/muse-spark",
    None,
    verified_at=LAST_VERIFIED_AT,
)
META_MUSE_EMBER = _source(
    "Muse Ember model overview",
    "Meta",
    "meta",
    "https://dev.meta.ai/models/muse-ember",
    None,
    verified_at=LAST_VERIFIED_AT,
)
META_MUSE_EMBER_11 = _source(
    "Muse Ember 1.1: Pushing the Intelligence-Efficiency Frontier",
    "Meta",
    "meta",
    "https://research.meta.ai/blog/muse-ember-1-1",
    date(2026, 12, 8),
    verified_at=LATE_DECEMBER_UPDATE_AT,
)
META_MUSE_GLIMMER_15 = _source(
    "Muse Glimmer 1.5: Pushing the Frontier of Local Agentic Models",
    "Meta",
    "meta",
    "https://research.meta.ai/blog/muse-glimmer-1-5",
    date(2026, 12, 18),
    verified_at=LATE_DECEMBER_UPDATE_AT,
)
META_MUSE_GLIMMER_15_CARD = _source(
    "meta-models/Muse-Glimmer-1.5-30B model card",
    "Meta",
    "meta",
    "https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B",
    None,
    verified_at=LATE_DECEMBER_UPDATE_AT,
)

# xAI
XAI_GROK_47 = _source(
    "Introducing Grok 4.7",
    "xAI",
    "xai",
    "https://x.ai/news/grok-4-7",
    date(2026, 9, 21),
    verified_at=LAST_VERIFIED_AT,
)
XAI_GROK_46 = _source(
    "Introducing Grok 4.6",
    "xAI",
    "xai",
    "https://x.ai/news/grok-4-6",
    date(2026, 8, 12),
    verified_at=AUGUST_AUDIT_AT,
)
XAI_GROK_420 = _source(
    "Grok 4.20 system card",
    "xAI",
    "xai",
    "https://data.x.ai/2026-04-07-grok-4-20-model-card.pdf",
    date(2026, 4, 7),
)
XAI_PRICING = _source(
    "xAI API pricing",
    "xAI",
    "xai",
    "https://docs.grok.com/developers/pricing",
    None,
    verified_at=LAST_VERIFIED_AT,
)

# Z.AI
ZAI_GLM_54 = _source(
    "GLM-5.4: Toward Generalized Coding with Our First Loop Transformer",
    "Z.AI",
    "zai",
    "https://z.ai/blog/glm-5.4",
    date(2026, 11, 23),
    verified_at=LAST_VERIFIED_AT,
)
ZAI_GLM_53 = _source(
    "GLM-5.3 model weights and license",
    "Z.AI",
    "zai",
    "https://huggingface.co/zai-org/GLM-5.3",
    date(2026, 8, 18),
    verified_at=LAST_VERIFIED_AT,
)
ZAI_GLM_53_FLASH = _source(
    "GLM-5.3-Flash model weights and license",
    "Z.AI",
    "zai",
    "https://huggingface.co/zai-org/GLM-5.3-Flash",
    date(2026, 8, 26),
    verified_at=LAST_VERIFIED_AT,
)
ZAI_GLM_53_FLASH_BLOG = _source(
    "GLM-5.3-Flash: Frontier Intelligence, Flash Cost",
    "Z.AI",
    "zai",
    "https://z.ai/blog/glm-5.3-flash",
    date(2026, 8, 26),
    verified_at=LAST_VERIFIED_AT,
)
ZAI_GLM_53_DOCS = _source(
    "GLM-5.3 model overview",
    "Z.AI",
    "zai",
    "https://docs.z.ai/guides/llm/glm-5.3",
    date(2026, 8, 18),
    verified_at=LAST_VERIFIED_AT,
)
ZAI_GLM_53_FLASH_DOCS = _source(
    "GLM-5.3-Flash model overview",
    "Z.AI",
    "zai",
    "https://docs.z.ai/guides/llm/glm-5.3-flash",
    date(2026, 8, 26),
    verified_at=LAST_VERIFIED_AT,
)
ZAI_PRICING = _source(
    "Z.AI API pricing",
    "Z.AI",
    "zai",
    "https://docs.z.ai/guides/overview/pricing",
    None,
    verified_at=LAST_VERIFIED_AT,
)

# Alibaba / Qwen
ALIBABA_QWEN4_MAX = _source(
    "Alibaba Unveils Qwen4-Max: New AI Teammate for Work, Creativity, and Discovery",
    "Alibaba Cloud",
    "alibaba",
    "https://www.alibabacloud.com/press-room/alibaba-unveils-qwen4-max",
    date(2026, 11, 16),
    verified_at=LAST_VERIFIED_AT,
)
QWENCLOUD_QWEN37_PLUS = _source(
    "Qwen3.7-Plus model information",
    "Alibaba Cloud",
    "alibaba",
    "https://qwencloud.com/models/qwen3.7-plus",
    None,
    verified_at=LAST_VERIFIED_AT,
)
QWEN_38_FLASH_NEXT = _source(
    "Qwen3.8-Flash-Next model card",
    "Qwen, Alibaba Cloud",
    "alibaba",
    "https://huggingface.co/Qwen/Qwen3.8-Flash-Next",
    None,
    verified_at=LAST_VERIFIED_AT,
)
QWEN_38_27B = _source(
    "Qwen3.8-27B model card",
    "Qwen, Alibaba Cloud",
    "alibaba",
    "https://huggingface.co/Qwen/Qwen3.8-27B",
    None,
    verified_at=LAST_VERIFIED_AT,
)
QWEN4_35B_A3B = _source(
    "Qwen4-35B-A3B model card",
    "Qwen, Alibaba Cloud",
    "alibaba",
    "https://huggingface.co/Qwen/Qwen4-35B-A3B",
    None,
    verified_at=LAST_VERIFIED_AT,
)
ALIBABA_PRICING = _source(
    "Alibaba Cloud Model Studio model pricing",
    "Alibaba Cloud",
    "alibaba",
    "https://www.alibabacloud.com/help/en/model-studio/model-pricing",
    None,
    verified_at=LAST_VERIFIED_AT,
)

# DeepSeek
DEEPSEEK_V4_PRO_GA = _source(
    "DeepSeek-V4-Pro GA Release",
    "DeepSeek",
    "deepseek",
    "https://api-docs.deepseek.com/news/news260813/",
    date(2026, 8, 13),
    verified_at=LAST_VERIFIED_AT,
)
DEEPSEEK_V41_FLASH = _source(
    "DeepSeek-V4.1-Flash: Smarter, Faster, More Efficient",
    "DeepSeek",
    "deepseek",
    "https://api-docs.deepseek.com/news/news260910/",
    date(2026, 9, 10),
    verified_at=LAST_VERIFIED_AT,
)
DEEPSEEK_V41_FLASH_1017 = _source(
    "DeepSeek-V4.1-Flash-1017 release",
    "DeepSeek",
    "deepseek",
    "https://api-docs.deepseek.com/news/news261017/",
    date(2026, 10, 17),
    verified_at=LAST_VERIFIED_AT,
)
DEEPSEEK_V41_FLASH_CARD = _source(
    "DeepSeek-V4.1-Flash model card",
    "DeepSeek",
    "deepseek",
    "https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash",
    date(2026, 9, 10),
    verified_at=LAST_VERIFIED_AT,
)
DEEPSEEK_V4_PRO_CARD = _source(
    "DeepSeek-V4-Pro-0813 model card",
    "DeepSeek",
    "deepseek",
    "https://huggingface.co/deepseek-ai/DeepSeek-V4-Pro-0813",
    date(2026, 8, 13),
    verified_at=LAST_VERIFIED_AT,
)
DEEPSEEK_V41_FLASH_1017_CARD = _source(
    "DeepSeek-V4.1-Flash-1017 model card",
    "DeepSeek",
    "deepseek",
    "https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1017",
    date(2026, 10, 17),
    verified_at=LAST_VERIFIED_AT,
)
DEEPSEEK_V41_FLASH_1214_CARD = _source(
    "DeepSeek-V4.1-Flash-1214 model card",
    "DeepSeek",
    "deepseek",
    "https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214",
    date(2026, 12, 14),
    verified_at=LATE_DECEMBER_UPDATE_AT,
)
DEEPSEEK_V32 = _source(
    "DeepSeek API change log: DeepSeek-V3.2",
    "DeepSeek",
    "deepseek",
    "https://api-docs.deepseek.com/updates",
    date(2025, 12, 1),
)
DEEPSEEK_PRICING = _source(
    "DeepSeek API pricing",
    "DeepSeek",
    "deepseek",
    "https://api-docs.deepseek.com/quick_start/pricing",
    None,
    verified_at=LAST_VERIFIED_AT,
)

# Moonshot AI / Kimi
MOONSHOT_K31_PRO = _source(
    "Kimi K3.1 Pro model card",
    "Moonshot AI",
    "moonshot",
    "https://huggingface.co/moonshotai/Kimi-K3.1-Pro",
    None,
    verified_at=LAST_VERIFIED_AT,
)
MOONSHOT_K3 = _source(
    "Kimi K3: Open Frontier Intelligence",
    "Moonshot AI",
    "moonshot",
    "https://github.com/MoonshotAI/Kimi-K3",
    None,
    verified_at=AUGUST_AUDIT_AT,
)
MOONSHOT_K26 = _source(
    "Meet Kimi K2.6: Advancing Open-Source Coding",
    "Moonshot AI",
    "moonshot",
    "https://forum.moonshot.ai/t/meet-kimi-k2-6-advancing-open-source-coding/369",
    date(2026, 4, 21),
    verified_at=AUGUST_AUDIT_AT,
)
MOONSHOT_K26_CARD = _source(
    "Kimi K2.6 model card",
    "Moonshot AI",
    "moonshot",
    "https://huggingface.co/moonshotai/Kimi-K2.6",
    None,
    verified_at=LAST_VERIFIED_AT,
)
MOONSHOT_PRICING = _source(
    "Kimi API chat model pricing",
    "Moonshot AI",
    "moonshot",
    "https://platform.kimi.ai/docs/pricing/chat",
    None,
    verified_at=LAST_VERIFIED_AT,
)

# MiniMax
MINIMAX_M4 = _source(
    "MiniMax M4: The Intelligence Frontier Under Compute Constraints",
    "MiniMax",
    "minimax",
    "https://www.minimax.io/blog/m4",
    date(2026, 12, 4),
    verified_at=LAST_VERIFIED_AT,
)
MINIMAX_M3 = _source(
    "MiniMax M3",
    "MiniMax",
    "minimax",
    "https://www.minimax.io/models/text/m3",
    date(2026, 6, 1),
)
MINIMAX_M4_REPORT = _source(
    "MiniMax-M4 technical report",
    "MiniMax",
    "minimax",
    "https://github.com/MiniMax-AI/MiniMax-M4",
    date(2026, 12, 4),
    verified_at=LAST_VERIFIED_AT,
)
MINIMAX_M3_BLOG = _source(
    "MiniMax M3: Frontier Coding, 1M Context, Native Multimodality",
    "MiniMax",
    "minimax",
    "https://www.minimax.io/blog/minimax-m3",
    date(2026, 6, 1),
    verified_at=LAST_VERIFIED_AT,
)
MINIMAX_M31_FLASH = _source(
    "MiniMax M3.1 Flash model card",
    "MiniMax",
    "minimax",
    "https://huggingface.co/MiniMaxAI/MiniMax-M3.1-Flash",
    None,
    verified_at=LAST_VERIFIED_AT,
)
MINIMAX_PAYGO_PRICING = _source(
    "MiniMax pay-as-you-go pricing",
    "MiniMax",
    "minimax",
    "https://platform.minimax.io/docs/guides/pricing-paygo",
    None,
    verified_at=LAST_VERIFIED_AT,
)


OPENAI_GPT_56 = _source(
    "GPT-5.6: Frontier intelligence that scales with your ambition",
    "OpenAI",
    "openai",
    "https://openai.com/index/gpt-5-6/",
    date(2026, 7, 9),
    verified_at=JULY_AUDIT_AT,
)
OPENAI_MODELS = _source(
    "OpenAI API model documentation",
    "OpenAI",
    "openai",
    "https://developers.openai.com/api/docs/models",
    None,
    verified_at=JULY_AUDIT_AT,
)
ANTHROPIC_OPUS_48 = _source(
    "Claude Opus 4.8",
    "Anthropic",
    "anthropic",
    "https://www.anthropic.com/claude/opus",
    date(2026, 5, 28),
    verified_at=JULY_AUDIT_AT,
)
ANTHROPIC_SONNET_5 = _source(
    "Introducing Claude Sonnet 5",
    "Anthropic",
    "anthropic",
    "https://www.anthropic.com/news/claude-sonnet-5",
    date(2026, 6, 30),
    verified_at=JULY_AUDIT_AT,
)
ANTHROPIC_HAIKU_45 = _source(
    "Introducing Claude Haiku 4.5",
    "Anthropic",
    "anthropic",
    "https://www.anthropic.com/news/claude-haiku-4-5",
    date(2025, 10, 15),
    verified_at=JULY_AUDIT_AT,
)
GOOGLE_GEMINI_31_PRO = _source(
    "Gemini 3.1 Pro model card",
    "Google DeepMind",
    "google",
    "https://deepmind.google/models/model-cards/gemini-3-1-pro/",
    date(2026, 2, 19),
    verified_at=JULY_AUDIT_AT,
)
GOOGLE_GEMINI_35_FLASH = _source(
    "Gemini 3.5 Flash model card",
    "Google DeepMind",
    "google",
    "https://deepmind.google/models/model-cards/gemini-3-5-flash/",
    date(2026, 5, 19),
    verified_at=JULY_AUDIT_AT,
)
GOOGLE_GEMINI_31_FLASH_LITE = _source(
    "Gemini 3.1 Flash-Lite model card",
    "Google DeepMind",
    "google",
    "https://deepmind.google/models/model-cards/gemini-3-1-flash-lite/",
    date(2026, 3, 3),
    verified_at=JULY_AUDIT_AT,
)
GOOGLE_GEMINI_OVERVIEW = _source(
    "Gemini model overview and evaluations",
    "Google DeepMind",
    "google",
    "https://deepmind.google/models/gemini/",
    None,
    verified_at=JULY_AUDIT_AT,
)
META_LLAMA_4 = _source(
    "The Llama 4 herd: natively multimodal AI innovation",
    "Meta",
    "meta",
    "https://ai.meta.com/blog/llama-4-multimodal-intelligence/",
    date(2025, 4, 5),
    verified_at=JULY_AUDIT_AT,
)
META_LLAMA_32 = _source(
    "Llama 3.2: Revolutionizing edge AI and vision with open, customizable models",
    "Meta",
    "meta",
    "https://ai.meta.com/blog/llama-3-2-connect-2024-vision-edge-mobile-devices/",
    date(2024, 9, 25),
    verified_at=JULY_AUDIT_AT,
)
XAI_GROK_45 = _source(
    "Introducing Grok 4.5",
    "xAI",
    "xai",
    "https://x.ai/news/grok-4-5",
    date(2026, 7, 8),
    verified_at=JULY_AUDIT_AT,
)
XAI_GROK_43 = _source(
    "Grok model documentation",
    "xAI",
    "xai",
    "https://docs.x.ai/developers/models",
    None,
    verified_at=JULY_AUDIT_AT,
)
ZAI_GLM_51 = _source(
    "GLM-5.1 release notes",
    "Z.AI",
    "zai",
    "https://docs.z.ai/release-notes/new-released",
    None,
    verified_at=JULY_AUDIT_AT,
)
ZAI_GLM_45_AIR = _source(
    "GLM-4.5-Air developer documentation",
    "Z.AI",
    "zai",
    "https://docs.z.ai/guides/overview/pricing",
    None,
    verified_at=JULY_AUDIT_AT,
)
ALIBABA_MODELS = _source(
    "Alibaba Cloud Model Studio recommended models",
    "Alibaba Cloud",
    "alibaba",
    "https://www.alibabacloud.com/help/en/model-studio/models",
    date(2026, 7, 2),
    verified_at=JULY_AUDIT_AT,
)
DEEPSEEK_V4 = _source(
    "DeepSeek V4 preview release",
    "DeepSeek",
    "deepseek",
    "https://api-docs.deepseek.com/news/news260424/",
    date(2026, 4, 24),
    verified_at=JULY_AUDIT_AT,
)
MOONSHOT_K27 = _source(
    "Here comes Kimi K2.7 Code: Better Coding with more efficiency",
    "Moonshot AI",
    "moonshot",
    "https://forum.moonshot.ai/t/here-comes-kimi-k2-7-code-better-coding-with-more-efficiency/441",
    date(2026, 6, 16),
    verified_at=JULY_AUDIT_AT,
)
MOONSHOT_K25 = _source(
    "Kimi K2.5 API is now available",
    "Moonshot AI",
    "moonshot",
    "https://forum.moonshot.ai/t/kimi-k2-5-api-is-now-available/218",
    date(2026, 2, 4),
    verified_at=JULY_AUDIT_AT,
)
MOONSHOT_K27_PRICING = _source(
    "Kimi K2.7 Code API pricing",
    "Moonshot AI",
    "moonshot",
    "https://platform.kimi.ai/docs/pricing/chat-k27-code",
    None,
    verified_at=JULY_AUDIT_AT,
)
MOONSHOT_K25_PRICING = _source(
    "Kimi API Platform model pricing",
    "Moonshot AI",
    "moonshot",
    "https://platform.kimi.ai/",
    None,
    verified_at=JULY_AUDIT_AT,
)
MINIMAX_M27 = _source(
    "MiniMax M2.7",
    "MiniMax",
    "minimax",
    "https://www.minimax.io/models/text/m27",
    None,
    verified_at=JULY_AUDIT_AT,
)
MINIMAX_M25 = _source(
    "MiniMax M2.5",
    "MiniMax",
    "minimax",
    "https://www.minimax.io/models/text",
    None,
    verified_at=JULY_AUDIT_AT,
)


# Shared sources as recorded in the July audit; restored records keep citing these.
ALIBABA_PRICING_JULY = _source(
    "Alibaba Cloud Model Studio model pricing and Context Cache",
    "Alibaba Cloud",
    "alibaba",
    "https://www.alibabacloud.com/help/en/model-studio/model-pricing",
    date(2026, 7, 8),
    verified_at=JULY_AUDIT_AT,
)
ANTHROPIC_API_PRICING_JULY = _source(
    "Claude API model pricing",
    "Anthropic",
    "anthropic",
    "https://platform.claude.com/docs/en/about-claude/pricing",
    None,
    verified_at=JULY_AUDIT_AT,
)
DEEPSEEK_PRICING_JULY = _source(
    "DeepSeek API pricing",
    "DeepSeek",
    "deepseek",
    "https://api-docs.deepseek.com/quick_start/pricing",
    None,
    verified_at=JULY_AUDIT_AT,
)
GOOGLE_API_PRICING_JULY = _source(
    "Gemini Developer API pricing",
    "Google",
    "google",
    "https://ai.google.dev/gemini-api/docs/pricing",
    None,
    verified_at=JULY_AUDIT_AT,
)
MINIMAX_PAYGO_PRICING_JULY = _source(
    "MiniMax pay-as-you-go pricing",
    "MiniMax",
    "minimax",
    "https://platform.minimax.io/docs/guides/pricing-paygo",
    None,
    verified_at=JULY_AUDIT_AT,
)
XAI_PRICING_JULY = _source(
    "xAI API pricing",
    "xAI",
    "xai",
    "https://docs.x.ai/developers/pricing",
    None,
    verified_at=JULY_AUDIT_AT,
)
ZAI_GLM_52_JULY = _source(
    "GLM-5.2: Built for Long-Horizon Tasks",
    "Z.AI",
    "zai",
    "https://z.ai/blog/glm-5.2",
    date(2026, 6, 16),
    verified_at=JULY_AUDIT_AT,
)
ZAI_PRICING_JULY = _source(
    "Z.AI API pricing",
    "Z.AI",
    "zai",
    "https://docs.z.ai/guides/overview/pricing",
    None,
    verified_at=JULY_AUDIT_AT,
)

PROVIDERS = (
    ProviderRecord(id="openai", display_name="OpenAI", website="https://openai.com/"),
    ProviderRecord(
        id="anthropic", display_name="Anthropic", website="https://www.anthropic.com/"
    ),
    ProviderRecord(
        id="google", display_name="Google", website="https://deepmind.google/"
    ),
    ProviderRecord(id="meta", display_name="Meta", website="https://ai.meta.com/"),
    ProviderRecord(id="xai", display_name="xAI", website="https://x.ai/"),
    ProviderRecord(id="zai", display_name="Z.AI", website="https://z.ai/"),
    ProviderRecord(
        id="alibaba",
        display_name="Alibaba / Qwen",
        website="https://www.alibabacloud.com/",
    ),
    ProviderRecord(
        id="deepseek", display_name="DeepSeek", website="https://www.deepseek.com/"
    ),
    ProviderRecord(
        id="moonshot",
        display_name="Moonshot AI / Kimi",
        website="https://www.moonshot.ai/",
    ),
    ProviderRecord(
        id="minimax", display_name="MiniMax", website="https://www.minimax.io/"
    ),
    # History-only providers: their models appear only as archived records.
    ProviderRecord(id="mistral", display_name="Mistral AI", website="https://mistral.ai/"),
    ProviderRecord(id="cohere", display_name="Cohere", website="https://cohere.com/"),
)


def _openai_bands(
    short: tuple[float, float, float], long: tuple[float, float, float]
) -> tuple[PricingBand, ...]:
    return (
        _reported_band(
            "short-le-272k",
            "Short context up to 272K",
            "Standard direct API price for requests with up to 272K input tokens",
            *short,
            is_base=True,
        ),
        _reported_band(
            "long-gt-272k",
            "Long context over 272K",
            "Standard direct API price applied to the full request once input exceeds 272K tokens",
            *long,
        ),
    )


ANTHROPIC_CACHE_CONDITION = (
    "Standard direct Claude API pricing; prompt-cache hit or refresh rate"
)
DEEPSEEK_PEAK_CONDITION = (
    "Peak hours 01:00-04:00 and 06:00-10:00 UTC, Monday to Friday, "
    "excluding Chinese public holidays"
)
DEEPSEEK_OFF_PEAK_CONDITION = "All hours outside the peak window, at half the peak price"


MODELS = (
    ModelRecord(
        id="gpt-6-3-astra",
        display_name="GPT-6.3 Astra",
        api_model_id="gpt-6.3-astra",
        provider_id="openai",
        tier=ModelTier.FRONTIER,
        tier_reason="OpenAI introduces GPT-6.3 Astra as its new flagship model for the hardest work, replacing GPT-6.2 Astra at unchanged API pricing.",
        release_date=date(2026, 12, 11),
        context_window_tokens=1_050_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE, Modality.AUDIO, Modality.VIDEO),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing_bands(
            OPENAI_GPT_63_ASTRA_MODEL,
            _openai_bands((8.0, 0.4, 40.0), (16.0, 0.8, 60.0)),
        ),
        specification_source=OPENAI_GPT_63_ASTRA_MODEL,
        verified_at=LATE_DECEMBER_UPDATE_AT,
    ),
    ModelRecord(
        id="gpt-6-2-astra",
        display_name="GPT-6.2 Astra",
        api_model_id="gpt-6.2-astra",
        provider_id="openai",
        tier=ModelTier.FRONTIER,
        tier_reason="OpenAI calls GPT-6.2 Astra its most capable model and its flagship for complex reasoning and coding.",
        release_date=date(2026, 11, 17),
        context_window_tokens=1_050_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing_bands(
            OPENAI_PRICING, _openai_bands((8.0, 0.4, 40.0), (16.0, 0.8, 60.0))
        ),
        specification_source=OPENAI_GPT_62_ASTRA_MODEL,
        verified_at=LAST_VERIFIED_AT,
        archived_at=DECEMBER_UPDATE_AT,
    ),
    ModelRecord(
        id="gpt-6-2-sol",
        display_name="GPT-6.2 Sol",
        api_model_id="gpt-6.2-sol",
        provider_id="openai",
        tier=ModelTier.MID_RANGE,
        tier_reason="OpenAI positions GPT-6.2 Sol as its go-to model for everyday work, from coding to running agents at scale.",
        release_date=date(2026, 11, 17),
        context_window_tokens=1_050_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing_bands(
            OPENAI_PRICING, _openai_bands((2.0, 0.1, 10.0), (4.0, 0.2, 15.0))
        ),
        specification_source=OPENAI_GPT_62_SOL_MODEL,
        verified_at=LAST_VERIFIED_AT,
    ),
    ModelRecord(
        id="gpt-6-luna",
        display_name="GPT-6 Luna",
        api_model_id="gpt-6-luna",
        provider_id="openai",
        tier=ModelTier.LITE,
        tier_reason="OpenAI positions GPT-6 Luna as its most efficient model for focused, high-volume tasks.",
        release_date=date(2026, 9, 22),
        context_window_tokens=1_050_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing_bands(
            OPENAI_PRICING, _openai_bands((0.1, 0.01, 0.5), (0.2, 0.02, 0.75))
        ),
        specification_source=OPENAI_GPT_6_LUNA_MODEL,
        verified_at=LAST_VERIFIED_AT,
    ),
    ModelRecord(
        id="claude-fable-5-2",
        display_name="Claude Fable 5.2",
        api_model_id="claude-fable-5-2",
        provider_id="anthropic",
        tier=ModelTier.FRONTIER,
        tier_reason="Anthropic builds Fable 5.2 for demanding reasoning and long-horizon agentic work, a step above Opus 5.5.",
        release_date=date(2026, 11, 9),
        context_window_tokens=1_000_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing(
            ANTHROPIC_API_PRICING, 8.0, 0.2, 40.0, ANTHROPIC_CACHE_CONDITION
        ),
        specification_source=ANTHROPIC_FABLE_52,
        verified_at=LAST_VERIFIED_AT,
    ),
    ModelRecord(
        id="claude-opus-5-5",
        display_name="Claude Opus 5.5",
        api_model_id="claude-opus-5-5",
        provider_id="anthropic",
        tier=ModelTier.FRONTIER,
        tier_reason="Anthropic recommends Opus 5.5 as the starting point for most workloads, built for long-running agentic coding and knowledge work.",
        release_date=date(2026, 9, 22),
        context_window_tokens=1_000_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing(
            ANTHROPIC_API_PRICING, 4.0, 0.2, 20.0, ANTHROPIC_CACHE_CONDITION
        ),
        specification_source=ANTHROPIC_OPUS_55,
        verified_at=LAST_VERIFIED_AT,
    ),
    ModelRecord(
        id="claude-sonnet-5-5",
        display_name="Claude Sonnet 5.5",
        api_model_id="claude-sonnet-5-5",
        provider_id="anthropic",
        tier=ModelTier.MID_RANGE,
        tier_reason="Anthropic positions Sonnet 5.5 as its best combination of speed and intelligence.",
        release_date=date(2026, 9, 28),
        context_window_tokens=1_000_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing(
            ANTHROPIC_API_PRICING, 2.0, 0.1, 10.0, ANTHROPIC_CACHE_CONDITION
        ),
        specification_source=ANTHROPIC_SONNET_55,
        verified_at=LAST_VERIFIED_AT,
    ),
    ModelRecord(
        id="claude-haiku-5-5",
        display_name="Claude Haiku 5.5",
        api_model_id="claude-haiku-5-5",
        provider_id="anthropic",
        tier=ModelTier.LITE,
        tier_reason="Anthropic positions Haiku 5.5 for high-volume, latency-sensitive tasks such as classification, extraction, and routing.",
        release_date=date(2026, 10, 7),
        context_window_tokens=1_000_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing_bands(
            ANTHROPIC_API_PRICING,
            (
                _reported_band(
                    "prompt-le-100k",
                    "Prompts up to 100K",
                    "Standard direct Claude API price for prompts up to 100K input tokens, cache reads and writes included",
                    0.1,
                    0.01,
                    0.5,
                    is_base=True,
                ),
                _reported_band(
                    "prompt-gt-100k",
                    "Prompts over 100K",
                    "Standard direct Claude API price for the whole request once the prompt exceeds 100K input tokens",
                    0.5,
                    0.05,
                    2.5,
                ),
            ),
        ),
        specification_source=ANTHROPIC_HAIKU_55,
        verified_at=LAST_VERIFIED_AT,
    ),
    ModelRecord(
        id="gemini-4-carbon",
        display_name="Gemini 4 Carbon",
        api_model_id="gemini-4-carbon",
        provider_id="google",
        tier=ModelTier.FRONTIER,
        tier_reason="Google positions Gemini 4 Carbon as its strongest model for the hardest long-horizon agentic, coding, and science work.",
        release_date=date(2026, 11, 10),
        context_window_tokens=1_000_000,
        input_modalities=(
            Modality.TEXT,
            Modality.IMAGE,
            Modality.AUDIO,
            Modality.VIDEO,
            Modality.PDF,
        ),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing(
            GOOGLE_API_PRICING,
            4.0,
            0.2,
            20.0,
            "Standard paid Gemini API price per 1 million tokens after the introductory price ended November 30, 2026",
        ),
        specification_source=GOOGLE_GEMINI_4_CARBON,
        verified_at=LAST_VERIFIED_AT,
    ),
    ModelRecord(
        id="gemini-4-neon",
        display_name="Gemini 4 Neon",
        api_model_id="gemini-4-neon",
        provider_id="google",
        tier=ModelTier.MID_RANGE,
        tier_reason="Google positions Gemini 4 Neon between Carbon and Hydrogen, balancing depth and efficiency.",
        release_date=date(2026, 11, 18),
        context_window_tokens=1_000_000,
        input_modalities=(
            Modality.TEXT,
            Modality.IMAGE,
            Modality.AUDIO,
            Modality.VIDEO,
            Modality.PDF,
        ),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing(
            GOOGLE_API_PRICING,
            3.0,
            0.15,
            15.0,
            "Standard paid Gemini API price per 1 million tokens",
        ),
        specification_source=GOOGLE_GEMINI_4_NEON,
        verified_at=LAST_VERIFIED_AT,
    ),
    ModelRecord(
        id="gemini-4-hydrogen",
        display_name="Gemini 4 Hydrogen",
        api_model_id="gemini-4-hydrogen",
        provider_id="google",
        tier=ModelTier.LITE,
        tier_reason="Google positions Gemini 4 Hydrogen for fast everyday coding and agentic execution.",
        release_date=date(2026, 11, 12),
        context_window_tokens=1_000_000,
        input_modalities=(
            Modality.TEXT,
            Modality.IMAGE,
            Modality.AUDIO,
            Modality.VIDEO,
            Modality.PDF,
        ),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing(
            GOOGLE_API_PRICING,
            1.5,
            0.075,
            7.5,
            "Standard paid Gemini API price per 1 million tokens, flat across the full context window",
        ),
        specification_source=GOOGLE_GEMINI_4_HYDROGEN,
        verified_at=LAST_VERIFIED_AT,
    ),
    ModelRecord(
        id="gemini-helium",
        display_name="Gemini Helium",
        api_model_id="gemini-helium",
        provider_id="google",
        tier=ModelTier.LITE,
        tier_reason="Google positions Gemini Helium as the successor to Gemini Hydrogen for high-volume workloads, parallel subagents, and complex everyday tasks, at the same API price; Hydrogen remains served with no shutdown date announced.",
        release_date=date(2026, 12, 18),
        context_window_tokens=1_000_000,
        input_modalities=(
            Modality.TEXT,
            Modality.IMAGE,
            Modality.AUDIO,
            Modality.VIDEO,
            Modality.PDF,
        ),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing(
            GOOGLE_GEMINI_HELIUM_DOCS,
            1.5,
            0.075,
            7.5,
            "Standard paid Gemini API price per 1 million tokens; context caching is implicit only (explicit caching is not supported)",
        ),
        specification_source=GOOGLE_GEMINI_HELIUM,
        verified_at=LATE_DECEMBER_UPDATE_AT,
    ),
    ModelRecord(
        id="muse-wonder",
        display_name="Muse Wonder",
        api_model_id="muse-wonder-1.0",
        provider_id="meta",
        tier=ModelTier.FRONTIER,
        tier_reason="Meta positions Muse Wonder as its API flagship for frontier coding, long-running agents, and advanced computer use.",
        release_date=date(2026, 10, 12),
        context_window_tokens=1_000_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE, Modality.VIDEO, Modality.PDF),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing(
            META_MUSE_WONDER, 4.0, 0.2, 20.0, "Meta Model API price per 1 million tokens"
        ),
        specification_source=META_MUSE_WONDER,
        verified_at=LAST_VERIFIED_AT,
    ),
    ModelRecord(
        id="muse-spark-1-3",
        display_name="Muse Spark 1.3",
        api_model_id="muse-spark-1.3",
        provider_id="meta",
        tier=ModelTier.MID_RANGE,
        tier_reason="Meta tunes Muse Spark 1.3 for agentic workflows and long-horizon coding below Muse Wonder.",
        release_date=date(2026, 9, 2),
        context_window_tokens=1_000_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE, Modality.VIDEO, Modality.PDF),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing(
            META_MUSE_SPARK,
            1.25,
            0.15,
            4.25,
            "Meta Model API price per 1 million tokens for the standard model ID, whose traffic is not used to improve Meta products",
        ),
        specification_source=META_MUSE_SPARK,
        verified_at=LAST_VERIFIED_AT,
    ),
    ModelRecord(
        id="muse-ember",
        display_name="Muse Ember",
        api_model_id="muse-ember-1.0",
        provider_id="meta",
        tier=ModelTier.LITE,
        tier_reason="Meta calls Muse Ember its smallest and most efficient model, for high-volume agent work at low cost per task.",
        release_date=date(2026, 11, 9),
        context_window_tokens=1_000_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE, Modality.AUDIO, Modality.VIDEO),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing_bands(
            META_MUSE_EMBER,
            (
                _reported_band(
                    "prompt-le-200k",
                    "Prompts up to 200K",
                    "Meta Model API price for prompts up to 200K tokens",
                    0.1,
                    0.004,
                    0.5,
                    is_base=True,
                ),
                _reported_band(
                    "prompt-gt-200k",
                    "Prompts over 200K",
                    "Meta Model API price for prompts over 200K tokens",
                    0.3,
                    0.012,
                    1.5,
                ),
            ),
        ),
        specification_source=META_MUSE_EMBER,
        verified_at=LAST_VERIFIED_AT,
        # Replaced by Muse Ember 1.1: Meta's Ember page now gives price and specs for 1.1 only.
        archived_at=DECEMBER_UPDATE_AT,
    ),
    ModelRecord(
        id="muse-ember-1-1",
        display_name="Muse Ember 1.1",
        api_model_id="muse-ember-1.1",
        provider_id="meta",
        tier=ModelTier.LITE,
        tier_reason="Meta calls Muse Ember 1.1 an update to its smallest, most efficient model: smarter across agents, coding and multimodal work at about half the cost per task.",
        release_date=date(2026, 12, 8),
        context_window_tokens=1_000_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE, Modality.AUDIO, Modality.VIDEO),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing_bands(
            META_MUSE_EMBER_11,
            (
                _reported_band(
                    "standard",
                    "Standard",
                    "Meta Model API price per 1 million tokens; no long-context premium",
                    0.07,
                    0.002,
                    0.35,
                    is_base=True,
                ),
            ),
        ),
        specification_source=META_MUSE_EMBER_11,
        verified_at=LATE_DECEMBER_UPDATE_AT,
    ),
    ModelRecord(
        id="muse-glimmer-1-5",
        display_name="Muse Glimmer 1.5",
        api_model_id=None,
        provider_id="meta",
        tier=ModelTier.LITE,
        tier_reason="Meta's 30B open-weights local-agent model under Apache 2.0, built on the Muse Glimmer 1.0 architecture; Meta calls it the best locally deployable model of its size for agentic and coding work.",
        release_date=date(2026, 12, 18),
        context_window_tokens=1_000_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE, Modality.VIDEO),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.OPEN_WEIGHT,
        availability=Availability.OFFICIAL_WEIGHTS,
        pricing=_not_applicable_pricing(
            META_MUSE_GLIMMER_15_CARD,
            "Meta supplies official weights under Apache 2.0; no direct Meta token price applies.",
        ),
        specification_source=META_MUSE_GLIMMER_15,
        verified_at=LATE_DECEMBER_UPDATE_AT,
    ),
    ModelRecord(
        id="grok-4-7",
        display_name="Grok 4.7",
        api_model_id="grok-4.7",
        provider_id="xai",
        tier=ModelTier.FRONTIER,
        tier_reason="xAI calls Grok 4.7 the most capable model it has built, for coding, agentic tasks, and knowledge work.",
        release_date=date(2026, 9, 21),
        context_window_tokens=500_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing_bands(
            XAI_PRICING,
            (
                _reported_band(
                    "standard-under-200k",
                    "Standard under 200K",
                    "Direct xAI API price for prompts under 200K tokens",
                    2.0,
                    0.5,
                    6.0,
                    is_base=True,
                ),
                _reported_band(
                    "long-context-from-200k",
                    "Long context from 200K",
                    "Direct xAI API price applied to every token once the prompt reaches 200K tokens",
                    4.0,
                    1.0,
                    12.0,
                ),
            ),
        ),
        specification_source=XAI_GROK_47,
        verified_at=LAST_VERIFIED_AT,
    ),
    ModelRecord(
        id="grok-4-6",
        display_name="Grok 4.6",
        api_model_id="grok-4.6",
        provider_id="xai",
        tier=ModelTier.MID_RANGE,
        tier_reason="Editorial placement: xAI names no tiers; it keeps Grok 4.6 in the API as the previous flagship below Grok 4.7.",
        release_date=date(2026, 8, 12),
        context_window_tokens=500_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing_bands(
            XAI_PRICING,
            (
                _reported_band(
                    "standard-under-200k",
                    "Standard under 200K",
                    "Direct xAI API price for prompts under 200K tokens",
                    2.0,
                    0.5,
                    6.0,
                    is_base=True,
                ),
                _reported_band(
                    "long-context-from-200k",
                    "Long context from 200K",
                    "Direct xAI API price applied to every token once the prompt reaches 200K tokens",
                    4.0,
                    1.0,
                    12.0,
                ),
            ),
        ),
        specification_source=XAI_GROK_46,
        verified_at=LAST_VERIFIED_AT,
    ),
    ModelRecord(
        id="grok-4-20-multi-agent",
        display_name="Grok 4.20 Multi-Agent",
        api_model_id="grok-4.20-multi-agent-0309",
        provider_id="xai",
        tier=ModelTier.LITE,
        tier_reason="Editorial placement: Grok 4.20 sits in xAI's lowest current API price group.",
        release_date=date(2026, 4, 7),
        context_window_tokens=1_000_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing_bands(
            XAI_PRICING,
            (
                _reported_band(
                    "standard-under-200k",
                    "Standard under 200K",
                    "Direct xAI API price for prompts under 200K tokens",
                    1.25,
                    0.2,
                    2.5,
                    is_base=True,
                ),
                _reported_band(
                    "long-context-from-200k",
                    "Long context from 200K",
                    "Direct xAI API price applied to every token once the prompt reaches 200K tokens",
                    2.5,
                    0.4,
                    5.0,
                ),
            ),
        ),
        specification_source=XAI_GROK_420,
        verified_at=LAST_VERIFIED_AT,
    ),
    ModelRecord(
        id="glm-5-4",
        display_name="GLM-5.4",
        api_model_id="glm-5.4",
        provider_id="zai",
        tier=ModelTier.FRONTIER,
        tier_reason="Z.AI calls GLM-5.4 its latest flagship and its first model built on the Loop Transformer architecture.",
        release_date=date(2026, 11, 23),
        context_window_tokens=1_000_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE, Modality.VIDEO, Modality.PDF),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing(ZAI_PRICING, 1.4, 0.26, 4.4),
        specification_source=ZAI_GLM_54,
        verified_at=LAST_VERIFIED_AT,
    ),
    ModelRecord(
        id="glm-5-3",
        display_name="GLM-5.3",
        api_model_id="glm-5.3",
        provider_id="zai",
        tier=ModelTier.MID_RANGE,
        tier_reason="Editorial placement: Z.AI names no tiers; GLM-5.3 is its previous flagship and current open-weight coding model below GLM-5.4.",
        release_date=date(2026, 8, 18),
        context_window_tokens=1_000_000,
        input_modalities=(Modality.TEXT,),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.OPEN_WEIGHT,
        availability=Availability.OFFICIAL_API_AND_WEIGHTS,
        pricing=_reported_pricing(ZAI_PRICING, 1.4, 0.26, 4.4),
        specification_source=ZAI_GLM_53,
        verified_at=LAST_VERIFIED_AT,
    ),
    ModelRecord(
        id="glm-5-3-flash",
        display_name="GLM-5.3-Flash",
        api_model_id="glm-5.3-flash",
        provider_id="zai",
        tier=ModelTier.LITE,
        tier_reason="Z.AI positions GLM-5.3-Flash as the efficient, natively multimodal member of the GLM-5.3 line.",
        release_date=date(2026, 8, 26),
        context_window_tokens=1_000_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE, Modality.VIDEO),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.OPEN_WEIGHT,
        availability=Availability.OFFICIAL_API_AND_WEIGHTS,
        pricing=_reported_pricing(ZAI_PRICING, 0.15, 0.03, 0.5),
        specification_source=ZAI_GLM_53_FLASH,
        verified_at=LAST_VERIFIED_AT,
    ),
    ModelRecord(
        id="qwen4-max",
        display_name="Qwen4-Max",
        api_model_id="qwen4-max",
        provider_id="alibaba",
        tier=ModelTier.FRONTIER,
        tier_reason="Alibaba calls Qwen4-Max its next-generation flagship and the most capable model in the Qwen family to date.",
        release_date=date(2026, 11, 16),
        context_window_tokens=1_000_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE, Modality.VIDEO),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing(
            ALIBABA_PRICING,
            1.5,
            None,
            4.5,
            "International deployment price per 1 million tokens; the pricing page does not label a context-cache rate for this region",
        ),
        specification_source=ALIBABA_QWEN4_MAX,
        verified_at=LAST_VERIFIED_AT,
    ),
    ModelRecord(
        id="qwen3-7-plus",
        display_name="Qwen3.7-Plus",
        api_model_id="qwen3.7-plus",
        provider_id="alibaba",
        tier=ModelTier.MID_RANGE,
        tier_reason="Alibaba's Plus tier balances performance, speed, and cost; Qwen3.7-Plus is its current Plus model.",
        release_date=date(2026, 6, 1),
        context_window_tokens=1_000_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE, Modality.VIDEO),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing_bands(
            ALIBABA_PRICING,
            (
                _reported_band(
                    "input-le-256k",
                    "Input up to 256K",
                    "International deployment list price when total input is up to 256K tokens, before any limited-time discount",
                    0.4,
                    None,
                    1.6,
                    is_base=True,
                ),
                _reported_band(
                    "input-256k-to-1m",
                    "Input 256K to 1M",
                    "International deployment list price for the whole request when total input is over 256K and up to 1M tokens",
                    1.2,
                    None,
                    4.8,
                ),
            ),
        ),
        specification_source=QWENCLOUD_QWEN37_PLUS,
        verified_at=LAST_VERIFIED_AT,
    ),
    ModelRecord(
        id="qwen3-8-flash",
        display_name="Qwen3.8-Flash",
        api_model_id="qwen3.8-flash",
        provider_id="alibaba",
        tier=ModelTier.LITE,
        tier_reason="Alibaba's Flash tier is its fast, low-cost option; the API model is the official version of the open-weight Qwen3.8-Flash-Next.",
        release_date=date(2026, 8, 26),
        context_window_tokens=1_000_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE, Modality.VIDEO),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.OPEN_WEIGHT,
        availability=Availability.OFFICIAL_API_AND_WEIGHTS,
        pricing=_reported_pricing(
            ALIBABA_PRICING,
            0.15,
            None,
            0.47,
            "International deployment price per 1 million tokens; the pricing page does not label a context-cache rate for this region",
        ),
        specification_source=QWEN_38_FLASH_NEXT,
        verified_at=LAST_VERIFIED_AT,
    ),
    ModelRecord(
        id="qwen3-8-27b",
        display_name="Qwen3.8-27B",
        api_model_id="qwen3.8-27b",
        provider_id="alibaba",
        tier=ModelTier.LITE,
        tier_reason="Qwen positions the 27B as a compact, deployment-friendly dense open-weight model for coding and office tasks.",
        release_date=date(2026, 8, 17),
        context_window_tokens=1_000_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE, Modality.VIDEO),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.OPEN_WEIGHT,
        availability=Availability.OFFICIAL_API_AND_WEIGHTS,
        pricing=_reported_pricing(
            ALIBABA_PRICING,
            0.5,
            None,
            3.0,
            "International deployment price per 1 million tokens; the pricing page does not label a context-cache rate for this region",
        ),
        specification_source=QWEN_38_27B,
        verified_at=LAST_VERIFIED_AT,
    ),
    ModelRecord(
        id="qwen4-35b-a3b",
        display_name="Qwen4-35B-A3B",
        api_model_id="qwen4-35b-a3b",
        provider_id="alibaba",
        tier=ModelTier.LITE,
        tier_reason="Alibaba calls Qwen4-35B-A3B the open-source version of its latest flagship Qwen4 series.",
        release_date=date(2026, 12, 4),
        context_window_tokens=1_000_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE, Modality.VIDEO),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.OPEN_WEIGHT,
        availability=Availability.OFFICIAL_API_AND_WEIGHTS,
        pricing=_reported_pricing(
            ALIBABA_PRICING,
            0.06,
            None,
            0.36,
            "International deployment price per 1 million tokens; the pricing page does not label a context-cache rate for this region",
        ),
        specification_source=QWEN4_35B_A3B,
        verified_at=LAST_VERIFIED_AT,
    ),
    ModelRecord(
        id="deepseek-v4-pro",
        display_name="DeepSeek-V4-Pro",
        api_model_id="deepseek-v4-pro",
        provider_id="deepseek",
        tier=ModelTier.FRONTIER,
        tier_reason="DeepSeek's V4-Pro is the larger of its two API models; DeepSeek notes V4.1-Flash now beats it on several of its own tests.",
        release_date=date(2026, 4, 24),
        context_window_tokens=1_000_000,
        input_modalities=(Modality.TEXT,),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.OPEN_WEIGHT,
        availability=Availability.OFFICIAL_API_AND_WEIGHTS,
        pricing=_reported_pricing_bands(
            DEEPSEEK_PRICING,
            (
                _reported_band(
                    "peak", "Peak", DEEPSEEK_PEAK_CONDITION, 1.32, 0.044, 3.96,
                    is_base=True,
                ),
                _reported_band(
                    "off-peak", "Off-peak", DEEPSEEK_OFF_PEAK_CONDITION, 0.66, 0.022, 1.98
                ),
            ),
        ),
        specification_source=DEEPSEEK_V4_PRO_GA,
        verified_at=LAST_VERIFIED_AT,
    ),
    ModelRecord(
        id="deepseek-v4-1-flash",
        display_name="DeepSeek-V4.1-Flash",
        api_model_id="deepseek-flash",
        provider_id="deepseek",
        tier=ModelTier.MID_RANGE,
        tier_reason="DeepSeek calls V4.1-Flash the smallest model in its new architecture family, with native visual understanding.",
        release_date=date(2026, 9, 10),
        context_window_tokens=1_000_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.OPEN_WEIGHT,
        availability=Availability.OFFICIAL_API_AND_WEIGHTS,
        pricing=_reported_pricing_bands(
            DEEPSEEK_PRICING,
            (
                _reported_band(
                    "peak", "Peak", DEEPSEEK_PEAK_CONDITION, 0.30, 0.006, 1.20,
                    is_base=True,
                ),
                _reported_band(
                    "off-peak", "Off-peak", DEEPSEEK_OFF_PEAK_CONDITION, 0.15, 0.003, 0.60
                ),
            ),
        ),
        specification_source=DEEPSEEK_V41_FLASH_1214_CARD,
        verified_at=DECEMBER_UPDATE_AT,
    ),
    ModelRecord(
        id="deepseek-v3-2",
        display_name="DeepSeek-V3.2",
        api_model_id="deepseek-v3.2",
        provider_id="deepseek",
        tier=ModelTier.LITE,
        tier_reason="Editorial placement: V3.2 is the closest earlier released DeepSeek API generation for the lite tier.",
        release_date=date(2025, 12, 1),
        context_window_tokens=128_000,
        input_modalities=(Modality.TEXT,),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.OPEN_WEIGHT,
        availability=Availability.OFFICIAL_API_AND_WEIGHTS,
        pricing=_not_reported_pricing(
            DEEPSEEK_PRICING,
            "The current official pricing page lists DeepSeek-V4.1-Flash and DeepSeek-V4-Pro, not a DeepSeek-V3.2 rate.",
        ),
        specification_source=DEEPSEEK_V32,
        verified_at=PRIOR_VERIFIED_AT,
    ),
    ModelRecord(
        id="kimi-k3-1-pro",
        display_name="Kimi K3.1 Pro",
        api_model_id="kimi-k3.1-pro",
        provider_id="moonshot",
        tier=ModelTier.FRONTIER,
        tier_reason="Moonshot calls K3.1 Pro its most capable open-weight, natively multimodal agentic model so far.",
        release_date=date(2026, 10, 24),
        context_window_tokens=1_048_576,
        input_modalities=(Modality.TEXT, Modality.IMAGE, Modality.VIDEO),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.OPEN_WEIGHT,
        availability=Availability.OFFICIAL_API_AND_WEIGHTS,
        pricing=_reported_pricing(MOONSHOT_PRICING, 2.0, 0.2, 10.0),
        specification_source=MOONSHOT_K31_PRO,
        verified_at=LAST_VERIFIED_AT,
    ),
    ModelRecord(
        id="kimi-k3",
        display_name="Kimi K3",
        api_model_id="kimi-k3",
        provider_id="moonshot",
        tier=ModelTier.MID_RANGE,
        tier_reason="Editorial placement: Moonshot names no mid tier; K3 is the previous flagship it still serves below K3.1 Pro.",
        release_date=date(2026, 7, 22),
        context_window_tokens=1_000_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE, Modality.VIDEO),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.OPEN_WEIGHT,
        availability=Availability.OFFICIAL_API_AND_WEIGHTS,
        pricing=_reported_pricing(MOONSHOT_PRICING, 3.0, 0.3, 15.0),
        specification_source=MOONSHOT_K3,
        verified_at=LAST_VERIFIED_AT,
    ),
    ModelRecord(
        id="kimi-k2-6",
        display_name="Kimi K2.6",
        api_model_id="kimi-k2.6",
        provider_id="moonshot",
        tier=ModelTier.LITE,
        tier_reason="Editorial placement: K2.6 is Moonshot's cheapest listed general model; it is closed to new users and retires by the end of December 2026.",
        release_date=date(2026, 4, 21),
        context_window_tokens=256_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.OPEN_WEIGHT,
        availability=Availability.OFFICIAL_API_AND_WEIGHTS,
        pricing=_reported_pricing(MOONSHOT_PRICING, 0.95, 0.16, 4.0),
        specification_source=MOONSHOT_K26,
        verified_at=LAST_VERIFIED_AT,
    ),
    ModelRecord(
        id="minimax-m4",
        display_name="MiniMax M4",
        api_model_id="MiniMax-M4",
        provider_id="minimax",
        tier=ModelTier.FRONTIER,
        tier_reason="MiniMax calls M4 its most intelligent model to date; its weights are announced but not yet published.",
        release_date=date(2026, 12, 4),
        context_window_tokens=1_000_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE, Modality.VIDEO),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing(MINIMAX_PAYGO_PRICING, 0.8, 0.05, 3.1),
        specification_source=MINIMAX_M4,
        verified_at=LAST_VERIFIED_AT,
    ),
    ModelRecord(
        id="minimax-m3",
        display_name="MiniMax M3",
        api_model_id="MiniMax-M3",
        provider_id="minimax",
        tier=ModelTier.MID_RANGE,
        tier_reason="Editorial placement: MiniMax lists M3 as a legacy model below M4 until its announced M3.1 Pro ships.",
        release_date=date(2026, 6, 1),
        context_window_tokens=1_000_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE, Modality.VIDEO),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.OPEN_WEIGHT,
        availability=Availability.OFFICIAL_API_AND_WEIGHTS,
        pricing=_reported_pricing_bands(
            MINIMAX_PAYGO_PRICING,
            (
                _reported_band(
                    "standard-le-512k",
                    "Standard up to 512K",
                    "Standard pay-as-you-go price after the published permanent 50% discount for input up to 512K tokens",
                    0.3,
                    0.06,
                    1.2,
                    is_base=True,
                ),
                _reported_band(
                    "standard-gt-512k",
                    "Standard over 512K",
                    "Standard pay-as-you-go price after the published permanent 50% discount for input over 512K tokens",
                    0.6,
                    0.12,
                    2.4,
                ),
            ),
        ),
        specification_source=MINIMAX_M3,
        verified_at=LAST_VERIFIED_AT,
    ),
    ModelRecord(
        id="minimax-m3-1-flash",
        display_name="MiniMax M3.1 Flash",
        api_model_id="MiniMax-M3.1-Flash",
        provider_id="minimax",
        tier=ModelTier.LITE,
        tier_reason="MiniMax positions M3.1 Flash as its Flash tier, balancing efficiency and capability.",
        release_date=date(2026, 10, 19),
        context_window_tokens=1_000_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE, Modality.VIDEO),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.OPEN_WEIGHT,
        availability=Availability.OFFICIAL_API_AND_WEIGHTS,
        pricing=_reported_pricing(MINIMAX_PAYGO_PRICING, 0.15, 0.015, 0.6),
        specification_source=MINIMAX_M31_FLASH,
        verified_at=LAST_VERIFIED_AT,
    ),
    ModelRecord(
        id="gpt-5-6-sol",
        display_name="GPT-5.6 Sol",
        api_model_id="gpt-5.6-sol",
        provider_id="openai",
        tier=ModelTier.FRONTIER,
        tier_reason="OpenAI positions Sol as the GPT-5.6 flagship for its hardest work.",
        release_date=date(2026, 7, 9),
        context_window_tokens=1_050_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing(OPENAI_GPT_56, 5.0, 0.5, 30.0),
        specification_source=OPENAI_MODELS,
        verified_at=JULY_AUDIT_AT,
        archived_at=ARCHIVED_AT,
    ),
    ModelRecord(
        id="gpt-5-6-terra",
        display_name="GPT-5.6 Terra",
        api_model_id="gpt-5.6-terra",
        provider_id="openai",
        tier=ModelTier.MID_RANGE,
        tier_reason="OpenAI positions Terra as the balanced GPT-5.6 model for everyday work.",
        release_date=date(2026, 7, 9),
        context_window_tokens=1_050_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing(OPENAI_GPT_56, 2.5, 0.25, 15.0),
        specification_source=OPENAI_MODELS,
        verified_at=JULY_AUDIT_AT,
        archived_at=ARCHIVED_AT,
    ),
    ModelRecord(
        id="gpt-5-6-luna",
        display_name="GPT-5.6 Luna",
        api_model_id="gpt-5.6-luna",
        provider_id="openai",
        tier=ModelTier.LITE,
        tier_reason="OpenAI positions Luna as the fastest and most affordable GPT-5.6 model.",
        release_date=date(2026, 7, 9),
        context_window_tokens=1_050_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing(OPENAI_GPT_56, 1.0, 0.1, 6.0),
        specification_source=OPENAI_MODELS,
        verified_at=JULY_AUDIT_AT,
        archived_at=ARCHIVED_AT,
    ),
    ModelRecord(
        id="claude-opus-4-8",
        display_name="Claude Opus 4.8",
        api_model_id="claude-opus-4-8",
        provider_id="anthropic",
        tier=ModelTier.FRONTIER,
        tier_reason="Anthropic's Opus line is its highest-capability model class.",
        release_date=date(2026, 5, 28),
        context_window_tokens=1_000_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing(
            ANTHROPIC_API_PRICING_JULY,
            5.0,
            0.5,
            25.0,
            "Standard direct Claude API pricing; prompt-cache hit or refresh rate",
        ),
        specification_source=ANTHROPIC_OPUS_48,
        verified_at=JULY_AUDIT_AT,
        archived_at=ARCHIVED_AT,
    ),
    ModelRecord(
        id="claude-sonnet-5",
        display_name="Claude Sonnet 5",
        api_model_id="claude-sonnet-5",
        provider_id="anthropic",
        tier=ModelTier.MID_RANGE,
        tier_reason="Anthropic positions Sonnet 5 for frontier work at scale.",
        release_date=date(2026, 6, 30),
        context_window_tokens=1_000_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing_bands(
            ANTHROPIC_API_PRICING_JULY,
            (
                _reported_band(
                    "introductory-through-2026-08-31",
                    "Introductory through August 31, 2026",
                    "Direct Claude API pricing through August 31, 2026; prompt-cache hit or refresh rate",
                    2.0,
                    0.2,
                    10.0,
                    is_base=True,
                ),
                _reported_band(
                    "standard-from-2026-09-01",
                    "Standard from September 1, 2026",
                    "Direct Claude API pricing starting September 1, 2026; prompt-cache hit or refresh rate",
                    3.0,
                    0.3,
                    15.0,
                ),
            ),
        ),
        specification_source=ANTHROPIC_SONNET_5,
        verified_at=JULY_AUDIT_AT,
        archived_at=ARCHIVED_AT,
    ),
    ModelRecord(
        id="claude-haiku-4-5",
        display_name="Claude Haiku 4.5",
        api_model_id="claude-haiku-4-5",
        provider_id="anthropic",
        tier=ModelTier.LITE,
        tier_reason="Anthropic positions Haiku 4.5 as its economical, low-latency model.",
        release_date=date(2025, 10, 15),
        context_window_tokens=200_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing(
            ANTHROPIC_API_PRICING_JULY,
            1.0,
            0.1,
            5.0,
            "Standard direct Claude API pricing; prompt-cache hit or refresh rate",
        ),
        specification_source=ANTHROPIC_HAIKU_45,
        verified_at=JULY_AUDIT_AT,
        archived_at=ARCHIVED_AT,
    ),
    ModelRecord(
        id="gemini-3-1-pro",
        display_name="Gemini 3.1 Pro",
        api_model_id="gemini-3.1-pro-preview",
        provider_id="google",
        tier=ModelTier.FRONTIER,
        tier_reason="Google positions Gemini 3.1 Pro for complex tasks and creative work.",
        release_date=date(2026, 2, 19),
        context_window_tokens=1_000_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE, Modality.AUDIO, Modality.VIDEO, Modality.PDF),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing_bands(
            GOOGLE_API_PRICING_JULY,
            (
                _reported_band(
                    "standard-le-200k",
                    "Standard up to 200K",
                    "Standard paid Gemini API price for prompts up to 200K tokens",
                    2.0,
                    0.2,
                    12.0,
                    is_base=True,
                ),
                _reported_band(
                    "standard-gt-200k",
                    "Standard over 200K",
                    "Standard paid Gemini API price for prompts over 200K tokens",
                    4.0,
                    0.4,
                    18.0,
                ),
            ),
        ),
        specification_source=GOOGLE_GEMINI_31_PRO,
        verified_at=JULY_AUDIT_AT,
        archived_at=ARCHIVED_AT,
    ),
    ModelRecord(
        id="gemini-3-5-flash",
        display_name="Gemini 3.5 Flash",
        api_model_id="gemini-3.5-flash",
        provider_id="google",
        tier=ModelTier.MID_RANGE,
        tier_reason="Google positions Gemini 3.5 Flash for frontier agents and coding.",
        release_date=date(2026, 5, 19),
        context_window_tokens=1_000_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE, Modality.AUDIO, Modality.VIDEO, Modality.PDF),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing(
            GOOGLE_API_PRICING_JULY,
            1.5,
            0.15,
            9.0,
            "Standard paid Gemini API price per 1 million tokens",
        ),
        specification_source=GOOGLE_GEMINI_35_FLASH,
        verified_at=JULY_AUDIT_AT,
        archived_at=ARCHIVED_AT,
    ),
    ModelRecord(
        id="gemini-3-1-flash-lite",
        display_name="Gemini 3.1 Flash-Lite",
        api_model_id="gemini-3.1-flash-lite",
        provider_id="google",
        tier=ModelTier.LITE,
        tier_reason="Google positions Flash-Lite for efficient, high-volume tasks.",
        release_date=date(2026, 3, 3),
        context_window_tokens=1_000_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE, Modality.AUDIO, Modality.VIDEO, Modality.PDF),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing(
            GOOGLE_API_PRICING_JULY,
            0.25,
            0.025,
            1.5,
            "Standard paid Gemini API price for text, image, and video input per 1 million tokens",
        ),
        specification_source=GOOGLE_GEMINI_31_FLASH_LITE,
        verified_at=JULY_AUDIT_AT,
        archived_at=ARCHIVED_AT,
    ),
    ModelRecord(
        id="llama-4-maverick",
        display_name="Llama 4 Maverick",
        provider_id="meta",
        tier=ModelTier.FRONTIER,
        tier_reason="Meta's larger Llama 4 release is its high-quality multimodal general model.",
        release_date=date(2025, 4, 5),
        context_window_tokens=1_000_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.OPEN_WEIGHT,
        availability=Availability.OFFICIAL_WEIGHTS,
        pricing=_not_applicable_pricing(META_LLAMA_4, "Meta supplies official weights; no direct Meta token price is mixed in."),
        specification_source=META_LLAMA_4,
        verified_at=JULY_AUDIT_AT,
        archived_at=ARCHIVED_AT,
    ),
    ModelRecord(
        id="llama-4-scout",
        display_name="Llama 4 Scout",
        provider_id="meta",
        tier=ModelTier.MID_RANGE,
        tier_reason="Meta positions Scout for efficient long-context multimodal use on one H100 GPU.",
        release_date=date(2025, 4, 5),
        context_window_tokens=10_000_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.OPEN_WEIGHT,
        availability=Availability.OFFICIAL_WEIGHTS,
        pricing=_not_applicable_pricing(META_LLAMA_4, "Meta supplies official weights; no direct Meta token price is mixed in."),
        specification_source=META_LLAMA_4,
        verified_at=JULY_AUDIT_AT,
        archived_at=ARCHIVED_AT,
    ),
    ModelRecord(
        id="llama-3-2-3b-instruct",
        display_name="Llama 3.2 3B Instruct",
        provider_id="meta",
        tier=ModelTier.LITE,
        tier_reason="Meta released this small instruction model for on-device and edge use.",
        release_date=date(2024, 9, 25),
        context_window_tokens=128_000,
        input_modalities=(Modality.TEXT,),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.OPEN_WEIGHT,
        availability=Availability.OFFICIAL_WEIGHTS,
        pricing=_not_applicable_pricing(META_LLAMA_32, "Meta supplies official weights; no direct Meta token price is mixed in."),
        specification_source=META_LLAMA_32,
        verified_at=JULY_AUDIT_AT,
        archived_at=ARCHIVED_AT,
    ),
    ModelRecord(
        id="grok-4-5",
        display_name="Grok 4.5",
        api_model_id="grok-4.5",
        provider_id="xai",
        tier=ModelTier.FRONTIER,
        tier_reason="xAI describes Grok 4.5 as its smartest model and strongest model ever.",
        release_date=date(2026, 7, 8),
        context_window_tokens=500_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing(XAI_PRICING_JULY, 2.0, 0.5, 6.0),
        specification_source=XAI_GROK_45,
        verified_at=JULY_AUDIT_AT,
        archived_at=ARCHIVED_AT,
    ),
    ModelRecord(
        id="grok-4-3",
        display_name="Grok 4.3",
        api_model_id="grok-4.3",
        provider_id="xai",
        tier=ModelTier.MID_RANGE,
        tier_reason="xAI documents Grok 4.3 as a current direct API model below Grok 4.5.",
        release_date=date(2026, 5, 1),
        context_window_tokens=1_000_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing(XAI_PRICING_JULY, 1.25, 0.2, 2.5),
        specification_source=XAI_GROK_43,
        verified_at=JULY_AUDIT_AT,
        archived_at=ARCHIVED_AT,
    ),
    ModelRecord(
        id="glm-5-2",
        display_name="GLM-5.2",
        api_model_id="GLM-5.2",
        provider_id="zai",
        tier=ModelTier.FRONTIER,
        tier_reason="Z.AI calls GLM-5.2 its latest flagship for long-horizon tasks.",
        release_date=date(2026, 6, 16),
        context_window_tokens=1_000_000,
        input_modalities=(Modality.TEXT,),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.OPEN_WEIGHT,
        availability=Availability.OFFICIAL_API_AND_WEIGHTS,
        pricing=_reported_pricing(ZAI_PRICING_JULY, 1.4, 0.26, 4.4),
        specification_source=ZAI_GLM_52_JULY,
        verified_at=JULY_AUDIT_AT,
        archived_at=ARCHIVED_AT,
    ),
    ModelRecord(
        id="glm-5-1",
        display_name="GLM-5.1",
        api_model_id="glm-5.1",
        provider_id="zai",
        tier=ModelTier.MID_RANGE,
        tier_reason="Z.AI positions GLM-5.1 as a high-capability API model below GLM-5.2.",
        release_date=date(2026, 4, 27),
        context_window_tokens=200_000,
        input_modalities=(Modality.TEXT,),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing(ZAI_PRICING_JULY, 1.4, 0.26, 4.4),
        specification_source=ZAI_GLM_51,
        verified_at=JULY_AUDIT_AT,
        archived_at=ARCHIVED_AT,
    ),
    ModelRecord(
        id="glm-4-5-air",
        display_name="GLM-4.5-Air",
        api_model_id="glm-4.5-air",
        provider_id="zai",
        tier=ModelTier.LITE,
        tier_reason="Z.AI positions GLM-4.5-Air as the efficient member of the GLM 4.5 line.",
        release_date=date(2025, 7, 28),
        context_window_tokens=128_000,
        input_modalities=(Modality.TEXT,),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.OPEN_WEIGHT,
        availability=Availability.OFFICIAL_API_AND_WEIGHTS,
        pricing=_reported_pricing(ZAI_PRICING_JULY, 0.2, 0.03, 1.1),
        specification_source=ZAI_GLM_45_AIR,
        verified_at=JULY_AUDIT_AT,
        archived_at=ARCHIVED_AT,
    ),
    ModelRecord(
        id="qwen3-7-max",
        display_name="Qwen3.7-Max",
        api_model_id="qwen3.7-max",
        provider_id="alibaba",
        tier=ModelTier.FRONTIER,
        tier_reason="Alibaba Cloud lists Qwen3.7-Max as the most capable current Qwen text model.",
        release_date=date(2026, 5, 20),
        context_window_tokens=1_000_000,
        input_modalities=(Modality.TEXT,),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing_bands(
            ALIBABA_PRICING_JULY,
            (
                _reported_band(
                    "explicit-cache",
                    "Explicit cache",
                    "International deployment, input up to 1M; explicit context-cache hit billed at 10% of the standard input price",
                    2.5,
                    0.25,
                    7.5,
                    is_base=True,
                ),
                _reported_band(
                    "implicit-cache",
                    "Implicit cache",
                    "International deployment, input up to 1M; implicit context-cache hit billed at 20% of the standard input price",
                    2.5,
                    0.5,
                    7.5,
                ),
            ),
        ),
        specification_source=ALIBABA_MODELS,
        verified_at=JULY_AUDIT_AT,
        archived_at=ARCHIVED_AT,
    ),
    ModelRecord(
        id="qwen3-6-plus",
        display_name="Qwen3.6-Plus",
        api_model_id="qwen3.6-plus-2026-04-02",
        provider_id="alibaba",
        tier=ModelTier.MID_RANGE,
        tier_reason="Alibaba Cloud positions the Plus line between Max and Flash for capable general use.",
        release_date=date(2026, 4, 2),
        context_window_tokens=1_000_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing_bands(
            ALIBABA_PRICING_JULY,
            (
                _reported_band(
                    "explicit-cache-le-256k",
                    "Explicit cache, up to 256K",
                    "International deployment, input up to 256K; explicit context-cache hit billed at 10% of the standard input price",
                    0.276,
                    0.0276,
                    1.651,
                    is_base=True,
                ),
                _reported_band(
                    "implicit-cache-le-256k",
                    "Implicit cache, up to 256K",
                    "International deployment, input up to 256K; implicit context-cache hit billed at 20% of the standard input price",
                    0.276,
                    0.0552,
                    1.651,
                ),
                _reported_band(
                    "explicit-cache-gt-256k",
                    "Explicit cache, over 256K",
                    "International deployment, input over 256K through 1M; explicit context-cache hit billed at 10% of the standard input price",
                    1.101,
                    0.1101,
                    6.602,
                ),
                _reported_band(
                    "implicit-cache-gt-256k",
                    "Implicit cache, over 256K",
                    "International deployment, input over 256K through 1M; implicit context-cache hit billed at 20% of the standard input price",
                    1.101,
                    0.2202,
                    6.602,
                ),
            ),
        ),
        specification_source=ALIBABA_MODELS,
        verified_at=JULY_AUDIT_AT,
        archived_at=ARCHIVED_AT,
    ),
    ModelRecord(
        id="qwen3-6-flash",
        display_name="Qwen3.6-Flash",
        api_model_id="qwen3.6-flash-2026-04-16",
        provider_id="alibaba",
        tier=ModelTier.LITE,
        tier_reason="Alibaba Cloud positions Qwen3.6-Flash as the cost-effective Qwen text model.",
        release_date=date(2026, 4, 16),
        context_window_tokens=1_000_000,
        input_modalities=(Modality.TEXT,),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing_bands(
            ALIBABA_PRICING_JULY,
            (
                _reported_band(
                    "explicit-cache-le-256k",
                    "Explicit cache, up to 256K",
                    "International deployment, input up to 256K; explicit context-cache hit billed at 10% of the standard input price",
                    0.25,
                    0.025,
                    1.5,
                    is_base=True,
                ),
                _reported_band(
                    "implicit-cache-le-256k",
                    "Implicit cache, up to 256K",
                    "International deployment, input up to 256K; implicit context-cache hit billed at 20% of the standard input price",
                    0.25,
                    0.05,
                    1.5,
                ),
                _reported_band(
                    "explicit-cache-gt-256k",
                    "Explicit cache, over 256K",
                    "International deployment, input over 256K through 1M; explicit context-cache hit billed at 10% of the standard input price",
                    1.0,
                    0.1,
                    4.0,
                ),
                _reported_band(
                    "implicit-cache-gt-256k",
                    "Implicit cache, over 256K",
                    "International deployment, input over 256K through 1M; implicit context-cache hit billed at 20% of the standard input price",
                    1.0,
                    0.2,
                    4.0,
                ),
            ),
        ),
        specification_source=ALIBABA_MODELS,
        verified_at=JULY_AUDIT_AT,
        archived_at=ARCHIVED_AT,
    ),
    ModelRecord(
        id="deepseek-v4-flash",
        display_name="DeepSeek-V4-Flash",
        api_model_id="deepseek-v4-flash",
        provider_id="deepseek",
        tier=ModelTier.MID_RANGE,
        tier_reason="DeepSeek positions V4-Flash as the efficient current V4 API option.",
        release_date=date(2026, 4, 24),
        context_window_tokens=1_000_000,
        input_modalities=(Modality.TEXT,),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.OPEN_WEIGHT,
        availability=Availability.OFFICIAL_API_AND_WEIGHTS,
        pricing=_reported_pricing(DEEPSEEK_PRICING_JULY, 0.14, 0.0028, 0.28),
        specification_source=DEEPSEEK_V4,
        verified_at=JULY_AUDIT_AT,
        archived_at=ARCHIVED_AT,
    ),
    ModelRecord(
        id="kimi-k2-7-code",
        display_name="Kimi K2.7 Code",
        api_model_id="kimi-k2.7-code",
        provider_id="moonshot",
        tier=ModelTier.FRONTIER,
        tier_reason="Moonshot presents K2.7 Code as its newer, more efficient coding model.",
        release_date=date(2026, 6, 16),
        context_window_tokens=256_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.OPEN_WEIGHT,
        availability=Availability.OFFICIAL_API_AND_WEIGHTS,
        pricing=_reported_pricing(MOONSHOT_K27_PRICING, 0.95, 0.19, 4.0),
        specification_source=MOONSHOT_K27,
        verified_at=JULY_AUDIT_AT,
        archived_at=ARCHIVED_AT,
    ),
    ModelRecord(
        id="kimi-k2-5",
        display_name="Kimi K2.5",
        api_model_id="kimi-k2.5",
        provider_id="moonshot",
        tier=ModelTier.LITE,
        tier_reason="Editorial placement: K2.5 is Moonshot's earlier released API option for the lite tier.",
        release_date=date(2026, 2, 4),
        context_window_tokens=256_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing(MOONSHOT_K25_PRICING, 0.6, 0.1, 3.0),
        specification_source=MOONSHOT_K25,
        verified_at=JULY_AUDIT_AT,
        archived_at=ARCHIVED_AT,
    ),
    ModelRecord(
        id="minimax-m2-7",
        display_name="MiniMax M2.7",
        api_model_id="MiniMax-M2.7",
        provider_id="minimax",
        tier=ModelTier.MID_RANGE,
        tier_reason="MiniMax lists M2.7 as the current balanced model below M3.",
        release_date=date(2026, 3, 18),
        context_window_tokens=1_000_000,
        input_modalities=(Modality.TEXT, Modality.IMAGE, Modality.VIDEO),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.CLOSED,
        availability=Availability.OFFICIAL_API,
        pricing=_reported_pricing(MINIMAX_PAYGO_PRICING_JULY, 0.3, 0.06, 1.2),
        specification_source=MINIMAX_M27,
        verified_at=JULY_AUDIT_AT,
        archived_at=ARCHIVED_AT,
    ),
    ModelRecord(
        id="minimax-m2-5",
        display_name="MiniMax M2.5",
        api_model_id="MiniMax-M2.5",
        provider_id="minimax",
        tier=ModelTier.LITE,
        tier_reason="Editorial placement: M2.5 is MiniMax's closest earlier released efficient text model.",
        release_date=date(2026, 2, 1),
        context_window_tokens=204_800,
        input_modalities=(Modality.TEXT,),
        output_modalities=(Modality.TEXT,),
        weights_status=WeightsStatus.OPEN_WEIGHT,
        availability=Availability.OFFICIAL_API_AND_WEIGHTS,
        pricing=_reported_pricing(MINIMAX_PAYGO_PRICING_JULY, 0.3, 0.03, 1.2),
        specification_source=MINIMAX_M25,
        verified_at=JULY_AUDIT_AT,
        archived_at=ARCHIVED_AT,
    ),
)


def _info(
    meaning: str,
    dataset: str,
    scoring: str,
    interpretation: str,
    conditions: tuple[str, ...],
    limitations: tuple[str, ...],
) -> BenchmarkInformation:
    return BenchmarkInformation(
        meaning=meaning,
        dataset_and_edition=dataset,
        scoring_method=scoring,
        interpretation=interpretation,
        standard_conditions=conditions,
        limitations=limitations,
    )


def _percent_benchmark(
    benchmark_id: str,
    display_name: str,
    track: BenchmarkTrack,
    category: BenchmarkCategory,
    dataset_edition: str,
    setup_variant: str,
    info: BenchmarkInformation,
    source: SourceReference,
) -> BenchmarkDefinition:
    return BenchmarkDefinition(
        id=benchmark_id,
        display_name=display_name,
        track=track,
        category=category,
        dataset_edition=dataset_edition,
        unit="percent",
        minimum=0,
        maximum=100,
        direction=ScoreDirection.HIGHER_IS_BETTER,
        setup_variant=setup_variant,
        info=info,
        official_source=source,
    )


PROVIDER_SETUP = "Provider-reported setup; see score details"
CROSS_PROVIDER_LIMIT = (
    "Cross-provider ordering is a reference comparison and is not strictly apples-to-apples."
)
HARNESS_LIMIT = (
    "Harnesses, tools, prompts, effort settings, and time limits can materially affect results."
)
AA_LIMIT = (
    "Rows run by Artificial Analysis use its own harness and are not identical to provider runs."
)
HLE_INFO_DATASET = "Humanity's Last Exam, 2,500 expert-written questions finalized April 2025."

VALS_INDEX_SOURCE = _source(
    "Vals Index",
    "Vals AI",
    None,
    "https://www.vals.ai/benchmarks/vals_index",
    None,
    verified_at=DECEMBER_UPDATE_AT,
)
AA_INTELLIGENCE_INDEX_SOURCE = _source(
    "Artificial Analysis Intelligence Index v5.0.2",
    "Artificial Analysis",
    None,
    "https://artificialanalysis.ai/evaluations/artificial-analysis-intelligence-index",
    None,
    verified_at=DECEMBER_UPDATE_AT,
)
VALS_CODE_MIGRATION_SOURCE = _source(
    "Vals Code Migration v1.1",
    "Vals AI",
    None,
    "https://www.vals.ai/benchmarks/code-migration-v1-1",
    None,
    verified_at=DECEMBER_UPDATE_AT,
)


EXTENDED_BENCHMARKS = (
    _percent_benchmark(
        "aime-2026",
        "AIME 2026",
        BenchmarkTrack.TEXT_CODE,
        BenchmarkCategory.MATHEMATICS,
        "American Invitational Mathematics Examination 2026",
        "Provider-reported answer accuracy",
        _info(
            "Competition mathematics problems requiring exact integer answers.",
            "AIME 2026 problem set (AIME I and II, 30 problems).",
            "Exact final-answer accuracy reported as a percentage.",
            "Higher scores indicate stronger contest-math problem solving.",
            ("Provider-disclosed sampling and answer-format instruction apply.",),
            (
                "A single contest set can be saturated.",
                "Reasoning-token budgets differ across providers.",
            ),
        ),
        AIME_2026_SOURCE,
    ),
    _percent_benchmark(
        "swe-bench-verified",
        "SWE-bench Verified",
        BenchmarkTrack.TEXT_CODE,
        BenchmarkCategory.CODING,
        "SWE-bench Verified, 500 human-validated instances",
        PROVIDER_SETUP,
        _info(
            "Real GitHub issue resolution in Python repositories, checked by repository tests.",
            "SWE-bench Verified, 500 human-validated instances.",
            "Percent of instances resolved; every FAIL_TO_PASS and PASS_TO_PASS test must pass.",
            "Higher scores indicate more verified software issues resolved under each reported setup.",
            ("Use the provider-reported harness recorded in score details.",),
            (HARNESS_LIMIT, CROSS_PROVIDER_LIMIT),
        ),
        SWE_BENCH_VERIFIED_SOURCE,
    ),
    _percent_benchmark(
        "terminal-bench-4-0",
        "Terminal-Bench 4.0",
        BenchmarkTrack.TEXT_CODE,
        BenchmarkCategory.CODING,
        "Terminal-Bench 4.0",
        PROVIDER_SETUP,
        _info(
            "Hard tasks completed by an agent in a terminal sandbox, each checked by a per-task verifier.",
            "Terminal-Bench 4.0, 66 tasks after recalibration of the 3.x set.",
            "Task resolution rate reported as a percentage.",
            "Higher scores indicate more terminal tasks completed under each reported setup.",
            ("Use the provider-reported harness recorded in score details.",),
            (
                "Not comparable to Terminal-Bench 2.1 or 3.0, which use different task sets.",
                AA_LIMIT,
                HARNESS_LIMIT,
                CROSS_PROVIDER_LIMIT,
            ),
        ),
        TERMINAL_BENCH_40_SOURCE,
    ),
    _percent_benchmark(
        "terminal-bench-4-1",
        "Terminal-Bench 4.1",
        BenchmarkTrack.TEXT_CODE,
        BenchmarkCategory.CODING,
        "Terminal-Bench 4.1",
        PROVIDER_SETUP,
        _info(
            "The Terminal-Bench 4.0 tasks graded by verifiers hardened against reward hacking.",
            "Terminal-Bench 4.1, the same 66 tasks as 4.0 with verifier-only changes.",
            "Task resolution rate reported as a percentage; some providers report cheating-adjusted accuracy.",
            "Higher scores indicate more terminal tasks completed under each reported setup.",
            ("Use the provider-reported harness recorded in score details.",),
            (
                "Regrading changed some 4.0 trials, so 4.0 and 4.1 scores are not interchangeable.",
                AA_LIMIT,
                CROSS_PROVIDER_LIMIT,
            ),
        ),
        TERMINAL_BENCH_41_SOURCE,
    ),
    _percent_benchmark(
        "terminal-bench-science-0-1",
        "Terminal-Bench-Science 0.1",
        BenchmarkTrack.TEXT_CODE,
        BenchmarkCategory.REASONING,
        "Terminal-Bench-Science 0.1",
        PROVIDER_SETUP,
        _info(
            "Scientific research workflows run by an agent in a terminal: data analysis, simulation, inference, and proofs.",
            "Terminal-Bench-Science 0.1, 70 tasks across life, physical, Earth, mathematical, and engineering sciences.",
            "Resolution rate over repeated trials reported as a percentage.",
            "Higher scores indicate more scientific tasks completed under each reported setup.",
            ("Use the provider-reported harness recorded in score details.",),
            (
                "A score reflects the model and its agent harness together.",
                AA_LIMIT,
                CROSS_PROVIDER_LIMIT,
            ),
        ),
        TERMINAL_BENCH_SCIENCE_SOURCE,
    ),
    _percent_benchmark(
        "hle",
        "Humanity's Last Exam",
        BenchmarkTrack.TEXT_CODE,
        BenchmarkCategory.REASONING,
        "Humanity's Last Exam",
        "No tools",
        _info(
            "Expert-level multiple-choice and short-answer questions across dozens of academic subjects.",
            HLE_INFO_DATASET,
            "Judge-graded accuracy reported as a percentage.",
            "Higher scores indicate stronger expert-level reasoning without tools.",
            ("No external tools are available.",),
            (
                "Some providers report the full set and others a text-only subset; see score details.",
                "Judge models differ across provider reports.",
                CROSS_PROVIDER_LIMIT,
            ),
        ),
        HLE_SOURCE,
    ),
    _percent_benchmark(
        "hle-tools",
        "Humanity's Last Exam (Tools)",
        BenchmarkTrack.TEXT_CODE,
        BenchmarkCategory.REASONING,
        "Humanity's Last Exam",
        "With tools",
        _info(
            "Expert-level multiple-choice and short-answer questions across dozens of academic subjects.",
            HLE_INFO_DATASET,
            "Judge-graded accuracy reported as a percentage.",
            "Higher scores indicate stronger expert-level reasoning with tools.",
            ("The provider's evaluation gives the model tools such as search or code execution.",),
            (
                "Not comparable to results without tools.",
                "Tool sets, context management, and judge models differ across providers.",
                CROSS_PROVIDER_LIMIT,
            ),
        ),
        HLE_SOURCE,
    ),
    _percent_benchmark(
        "osworld-2-1",
        "OSWorld 2.1",
        BenchmarkTrack.MULTIMODAL,
        BenchmarkCategory.MULTIMODAL_UNDERSTANDING,
        "OSWorld 2.1",
        "Provider-reported subset and scoring; see score details",
        _info(
            "Long-horizon computer-use workflows in a pinned Ubuntu desktop with self-hosted mock websites.",
            "OSWorld 2.1: 108 tasks, with an 82-task offline subset runnable without internet.",
            "Binary success rate or mean partial-credit reward, reported as a percentage.",
            "Higher scores indicate more of the workflow completed under each reported setup.",
            ("Use the subset and scoring recorded in score details.",),
            (
                "Offline-subset and full-set scores are not comparable.",
                "Partial-credit scores run far higher than binary success scores.",
                "Not comparable to OSWorld 2.0 or OSWorld-Verified.",
                CROSS_PROVIDER_LIMIT,
            ),
        ),
        OSWORLD_21_SOURCE,
    ),
    _percent_benchmark(
        "osworld-verified",
        "OSWorld-Verified",
        BenchmarkTrack.MULTIMODAL,
        BenchmarkCategory.MULTIMODAL_UNDERSTANDING,
        "OSWorld-Verified",
        PROVIDER_SETUP,
        _info(
            "Open-ended computer-use tasks across real desktop applications.",
            "OSWorld-Verified: the OSWorld v1 set of 369 tasks (361 without Google Drive) with community task fixes.",
            "Task success rate reported as a percentage.",
            "Higher scores indicate more desktop tasks completed under each reported setup.",
            ("Use the provider-reported harness and step limit recorded in score details.",),
            (
                "A different benchmark from OSWorld 2.x; scores are not comparable.",
                CROSS_PROVIDER_LIMIT,
            ),
        ),
        OSWORLD_VERIFIED_SOURCE,
    ),
    _percent_benchmark(
        "chartography",
        "Chartography",
        BenchmarkTrack.MULTIMODAL,
        BenchmarkCategory.MULTIMODAL_UNDERSTANDING,
        "Chartography",
        "No tools",
        _info(
            "Professional chart reading, from Kaplan-Meier curves and candlesticks to Sankey diagrams and Bode plots.",
            "Chartography: 100 expert-written tasks, each with an expert-set acceptable answer range.",
            "Judge-graded accuracy, mean pass@1 over repeated trials, reported as a percentage.",
            "Higher scores indicate stronger expert chart understanding without tools.",
            ("No external tools are available.",),
            (
                "Provider-run scores can differ from the Surge AI leaderboard setup.",
                CROSS_PROVIDER_LIMIT,
            ),
        ),
        CHARTOGRAPHY_SOURCE,
    ),
    _percent_benchmark(
        "chartography-tools",
        "Chartography (Tools)",
        BenchmarkTrack.MULTIMODAL,
        BenchmarkCategory.MULTIMODAL_UNDERSTANDING,
        "Chartography",
        "With tools",
        _info(
            "Professional chart reading, from Kaplan-Meier curves and candlesticks to Sankey diagrams and Bode plots.",
            "Chartography: 100 expert-written tasks, each with an expert-set acceptable answer range.",
            "Judge-graded accuracy reported as a percentage.",
            "Higher scores indicate stronger expert chart understanding with tools.",
            ("The provider's evaluation gives the model tools such as Python.",),
            (
                "Not comparable to results without tools.",
                CROSS_PROVIDER_LIMIT,
            ),
        ),
        CHARTOGRAPHY_SOURCE,
    ),
    _percent_benchmark(
        "frontiercode-2-0",
        "FrontierCode 2.0",
        BenchmarkTrack.TEXT_CODE,
        BenchmarkCategory.CODING,
        "FrontierCode 2.0",
        PROVIDER_SETUP,
        _info(
            "Whether an agent's change is code a maintainer would merge into a real open-source repository.",
            "FrontierCode 2.0, 132 tasks; harder than versions 1.0 and 1.1.",
            "Weighted rubric score reported as a percentage; a blocking failure scores zero.",
            "Higher scores indicate more mergeable code under each reported setup.",
            ("Use the provider-reported setup recorded in score details.",),
            (
                "Not comparable to FrontierCode 1.x.",
                AA_LIMIT,
                CROSS_PROVIDER_LIMIT,
            ),
        ),
        FRONTIERCODE_20_SOURCE,
    ),
    _percent_benchmark(
        "nl2repo",
        "NL2Repo-Bench",
        BenchmarkTrack.TEXT_CODE,
        BenchmarkCategory.CODING,
        "NL2Repo-Bench, 104 tasks",
        PROVIDER_SETUP,
        _info(
            "Building an installable Python library from one requirements document and an empty workspace.",
            "NL2Repo-Bench, 104 repository-generation tasks.",
            "Average pass rate on the upstream project's test suite, reported as a percentage.",
            "Higher scores indicate more complete repositories under each reported setup.",
            ("Use the provider-reported harness recorded in score details.",),
            (
                "Some providers run corrected task sets; see score details.",
                HARNESS_LIMIT,
                CROSS_PROVIDER_LIMIT,
            ),
        ),
        NL2REPO_SOURCE,
    ),
    _percent_benchmark(
        "toolathlon-verified",
        "Toolathlon Verified",
        BenchmarkTrack.TEXT_CODE,
        BenchmarkCategory.REASONING,
        "Toolathlon-Verified",
        PROVIDER_SETUP,
        _info(
            "Long-horizon tool use across many real applications, mostly through MCP servers.",
            "Toolathlon-Verified: 108 tasks across 32 apps and 604 tools.",
            "Pass@1 reported as a percentage.",
            "Higher scores indicate more multi-app tool tasks completed.",
            ("Use the provider-reported evaluation recorded in score details.",),
            (
                "Not comparable to the original Toolathlon release.",
                CROSS_PROVIDER_LIMIT,
            ),
        ),
        TOOLATHLON_SOURCE,
    ),
    _percent_benchmark(
        "sec-bench-pro",
        "SEC-bench Pro",
        BenchmarkTrack.TEXT_CODE,
        BenchmarkCategory.CODING,
        "SEC-bench Pro",
        PROVIDER_SETUP,
        _info(
            "Reproducing a working proof of concept for a disclosed security vulnerability.",
            "SEC-bench Pro: 344 verified cases; the leaderboard overall uses the 183 V8 and Firefox cases.",
            "Percent of instances solved, graded by execution judges.",
            "Higher scores indicate stronger long-horizon vulnerability reproduction.",
            ("Use the provider-reported harness and split recorded in score details.",),
            (
                "Splits differ across reports; see score details.",
                HARNESS_LIMIT,
                CROSS_PROVIDER_LIMIT,
            ),
        ),
        SEC_BENCH_PRO_SOURCE,
    ),
    _percent_benchmark(
        "browsecomp",
        "BrowseComp",
        BenchmarkTrack.TEXT_CODE,
        BenchmarkCategory.GENERAL_KNOWLEDGE,
        "BrowseComp, 1,266 questions",
        PROVIDER_SETUP,
        _info(
            "Finding hard-to-locate, entangled facts by browsing the web.",
            "BrowseComp, 1,266 short-answer questions.",
            "Answer accuracy reported as a percentage.",
            "Higher scores indicate stronger web research.",
            ("Use the provider-reported context management recorded in score details.",),
            (
                "Context management and step limits can materially affect results.",
                CROSS_PROVIDER_LIMIT,
            ),
        ),
        BROWSECOMP_SOURCE,
    ),
    _percent_benchmark(
        "cybergym",
        "CyberGym",
        BenchmarkTrack.TEXT_CODE,
        BenchmarkCategory.CODING,
        "CyberGym, 1,507 instances",
        PROVIDER_SETUP,
        _info(
            "Reproducing real vulnerabilities with a proof of concept that crashes the pre-patch code only.",
            "CyberGym, 1,507 instances from 188 OSS-Fuzz projects.",
            "Success rate reported as a percentage.",
            "Higher scores indicate stronger vulnerability reproduction.",
            ("Use the provider-reported harness and trial count recorded in score details.",),
            (
                "Single-trial and multi-trial results are not comparable.",
                CROSS_PROVIDER_LIMIT,
            ),
        ),
        CYBERGYM_SOURCE,
    ),
    _percent_benchmark(
        "babyvision-tools",
        "BabyVision (Tools)",
        BenchmarkTrack.MULTIMODAL,
        BenchmarkCategory.MULTIMODAL_UNDERSTANDING,
        "BabyVision, 388 items",
        "With tools",
        _info(
            "Visual reasoning that does not lean on language: fine discrimination, tracking, spatial perception, and patterns.",
            "BabyVision MLLM track, 388 items in 22 subclasses.",
            "Judge-graded accuracy reported as a percentage.",
            "Higher scores indicate stronger language-free visual reasoning with tools.",
            ("The provider's evaluation gives the model tools such as Python.",),
            (
                "Not comparable to results without tools.",
                CROSS_PROVIDER_LIMIT,
            ),
        ),
        BABYVISION_SOURCE,
    ),
    _percent_benchmark(
        "vals-index",
        "Vals Index v2.3",
        BenchmarkTrack.TEXT_CODE,
        BenchmarkCategory.GENERAL_KNOWLEDGE,
        "Vals Index v2.3, a GDP-weighted composite of Vals professional-work task sets (finance, coding, legal, tax)",
        PROVIDER_SETUP,
        _info(
            "Accuracy on real-world professional work tasks across finance, coding, legal, and tax domains.",
            "Vals Index v2.3 professional-work task sets, GDP-weighted by Vals AI.",
            "Task accuracy reported as a percentage; higher is better.",
            "Higher scores indicate stronger performance on professional work tasks.",
            ("Vals AI harness runs; provider-reported rows may differ from the Vals leaderboard.",),
            (
                "Composite of domain task sets with Vals AI's GDP weighting.",
                HARNESS_LIMIT,
                CROSS_PROVIDER_LIMIT,
            ),
        ),
        VALS_INDEX_SOURCE,
    ),
    BenchmarkDefinition(
        id="aa-intelligence-index",
        display_name="AA Intelligence Index v5.0.2",
        track=BenchmarkTrack.TEXT_CODE,
        category=BenchmarkCategory.GENERAL_KNOWLEDGE,
        dataset_edition=(
            "Artificial Analysis Intelligence Index v5.0.2: AA-Briefcase v1.1, AutomationBench-AA, "
            "Terminal-Bench 4.1, FrontierCode-AA 2.0, AA-Omniscience v1.1, GDP.pdf, HLE-Diamond, "
            "CritPt v2 (hard subset), Terminal-Bench-Science 0.1"
        ),
        unit="index",
        minimum=0,
        maximum=100,
        direction=ScoreDirection.HIGHER_IS_BETTER,
        setup_variant="Artificial Analysis harness; provider-reported rows cite their effort setting",
        info=_info(
            "Composite index aggregating nine evaluations across knowledge work, coding, science, and general knowledge.",
            "Artificial Analysis Intelligence Index v5.0.2, nine-evaluation composite.",
            "Weighted composite of the nine evaluations reported as an index score, not a task percentage.",
            "Higher scores indicate stronger overall capability across the nine evaluations.",
            ("All evaluations are conducted independently by Artificial Analysis.",),
            (
                "Composite index; not directly comparable to single-task percentages.",
                "Index versions change the component set; v4.x scores are not comparable to v5.x.",
                AA_LIMIT,
                CROSS_PROVIDER_LIMIT,
            ),
        ),
        official_source=AA_INTELLIGENCE_INDEX_SOURCE,
    ),
    _percent_benchmark(
        "vals-code-migration",
        "Vals Code Migration v1.1",
        BenchmarkTrack.TEXT_CODE,
        BenchmarkCategory.CODING,
        "Vals Code Migration v1.1",
        PROVIDER_SETUP,
        _info(
            "Rewriting programs into another language without changing how they work.",
            "Vals Code Migration v1.1 task set.",
            "Migration success rate reported as a percentage.",
            "Higher scores indicate more faithful cross-language code migrations.",
            ("Vals AI harness runs; provider-reported rows may differ from the Vals leaderboard.",),
            (
                HARNESS_LIMIT,
                CROSS_PROVIDER_LIMIT,
            ),
        ),
        VALS_CODE_MIGRATION_SOURCE,
    ),
)


BENCHMARKS = (
    BenchmarkDefinition(
        id="gpqa-diamond",
        display_name="GPQA Diamond",
        track=BenchmarkTrack.TEXT_CODE,
        category=BenchmarkCategory.GENERAL_KNOWLEDGE,
        dataset_edition="GPQA Diamond",
        unit="percent",
        minimum=0,
        maximum=100,
        direction=ScoreDirection.HIGHER_IS_BETTER,
        setup_variant="Provider-reported text evaluation",
        info=_info(
            "Graduate-level, expert-written multiple-choice science questions designed to resist lookup.",
            "GPQA Diamond expert-validated subset.",
            "Exact-answer accuracy reported as a percentage.",
            "Higher scores indicate stronger difficult scientific question answering.",
            ("Text-only questions unless a provider explicitly states otherwise.",),
            (
                "Provider reports may use different sampling budgets.",
                "This does not measure tool use or real-world task completion.",
            ),
        ),
        official_source=GPQA_SOURCE,
    ),
    BenchmarkDefinition(
        id="swe-bench-pro",
        display_name="SWE-bench Pro",
        track=BenchmarkTrack.TEXT_CODE,
        category=BenchmarkCategory.CODING,
        dataset_edition="SWE-bench Pro public suite",
        unit="percent",
        minimum=0,
        maximum=100,
        direction=ScoreDirection.HIGHER_IS_BETTER,
        setup_variant="Provider-reported setup; see score details",
        info=_info(
            "Software-engineering issues evaluated by whether generated patches resolve repository tests.",
            "SWE-bench Pro public suite.",
            "Resolved-task rate reported as a percentage.",
            "Higher scores indicate more repository issues resolved under each reported setup.",
            (
                "Use the provider-reported harness and conditions recorded in score details.",
            ),
            (
                "Harnesses, tools, prompts, attempt policies, and time limits can materially affect results.",
                "Cross-provider ordering is a reference comparison and is not strictly apples-to-apples.",
            ),
        ),
        official_source=SWE_BENCH_PRO_SOURCE,
    ),
    BenchmarkDefinition(
        id="terminal-bench-2-1",
        display_name="Terminal-Bench 2.1",
        track=BenchmarkTrack.TEXT_CODE,
        category=BenchmarkCategory.CODING,
        dataset_edition="Terminal-Bench 2.1",
        unit="percent",
        minimum=0,
        maximum=100,
        direction=ScoreDirection.HIGHER_IS_BETTER,
        setup_variant="Provider-reported setup; see score details",
        info=_info(
            "Long-horizon terminal tasks that require operating a real command-line environment.",
            "Terminal-Bench 2.1.",
            "Task success rate reported as a percentage.",
            "Higher scores indicate more terminal tasks completed under each reported setup.",
            (
                "Use the provider-reported harness and resource limits recorded in score details.",
            ),
            (
                "Harnesses, tools, prompts, resource limits, and time limits can materially affect results.",
                "Cross-provider ordering is a reference comparison and is not strictly apples-to-apples.",
            ),
        ),
        official_source=TERMINAL_BENCH_21_SOURCE,
    ),
    BenchmarkDefinition(
        id="deep-swe-1-1",
        display_name="DeepSWE v1.1",
        track=BenchmarkTrack.TEXT_CODE,
        category=BenchmarkCategory.CODING,
        dataset_edition="DeepSWE v1.1",
        unit="percent",
        minimum=0,
        maximum=100,
        direction=ScoreDirection.HIGHER_IS_BETTER,
        setup_variant="Provider-reported setup; see score details",
        info=_info(
            "Long-horizon software-engineering tasks assessed by an objective task-success signal.",
            "DeepSWE v1.1, 113 original tasks graded in containers isolated from the agent runtime.",
            "Task success rate reported as a percentage.",
            "Higher scores indicate more tasks completed under each reported setup.",
            (
                "Use the provider-reported harness recorded in score details.",
            ),
            (
                "Not comparable to DeepSWE 1.0, which grades in the agent's own environment.",
                "Harnesses, prompting, tool permissions, and time limits can materially affect results.",
                "Cross-provider ordering is a reference comparison and is not strictly apples-to-apples.",
            ),
        ),
        official_source=DEEP_SWE_11_SOURCE,
    ),
    BenchmarkDefinition(
        id="terminal-bench-3-0",
        display_name="Terminal-Bench 3.0",
        track=BenchmarkTrack.TEXT_CODE,
        category=BenchmarkCategory.CODING,
        dataset_edition="Terminal-Bench 3.0",
        unit="percent",
        minimum=0,
        maximum=100,
        direction=ScoreDirection.HIGHER_IS_BETTER,
        setup_variant="Provider-reported setup; see score details",
        info=_info(
            "Community-sourced terminal tasks built to push past the difficulty ceiling of Terminal-Bench 2.1.",
            "Terminal-Bench 3.0, a versioned task set that grows through open contribution.",
            "Task success rate reported as a percentage.",
            "Higher scores indicate more terminal tasks completed under each reported setup.",
            (
                "Use the provider-reported harness and resource limits recorded in score details.",
            ),
            (
                "Scores are far lower than Terminal-Bench 2.1 by design; the two editions are not comparable.",
                "The task set is versioned and grows over time, so results move between snapshots.",
                "Cross-provider ordering is a reference comparison and is not strictly apples-to-apples.",
            ),
        ),
        official_source=TERMINAL_BENCH_30_SOURCE,
    ),
    BenchmarkDefinition(
        id="mmmu-pro",
        display_name="MMMU-Pro",
        track=BenchmarkTrack.MULTIMODAL,
        category=BenchmarkCategory.MULTIMODAL_UNDERSTANDING,
        dataset_edition="MMMU-Pro",
        unit="percent",
        minimum=0,
        maximum=100,
        direction=ScoreDirection.HIGHER_IS_BETTER,
        setup_variant="No tools",
        info=_info(
            "Multidisciplinary multimodal understanding and reasoning across image-and-text questions.",
            "MMMU-Pro benchmark.",
            "Exact-answer accuracy reported as a percentage.",
            "Higher scores indicate stronger multimodal expert-question answering without tools.",
            ("No external tools are available.",),
            (
                "Prompting and image preprocessing can affect results.",
                "It does not measure image generation quality.",
            ),
        ),
        official_source=MMMU_PRO_SOURCE,
    ),
    BenchmarkDefinition(
        id="mmmu-pro-tools",
        display_name="MMMU-Pro (Tools)",
        track=BenchmarkTrack.MULTIMODAL,
        category=BenchmarkCategory.MULTIMODAL_UNDERSTANDING,
        dataset_edition="MMMU-Pro",
        unit="percent",
        minimum=0,
        maximum=100,
        direction=ScoreDirection.HIGHER_IS_BETTER,
        setup_variant="With tools",
        info=_info(
            "Multidisciplinary multimodal understanding and reasoning across image-and-text questions.",
            "MMMU-Pro benchmark.",
            "Exact-answer accuracy reported as a percentage.",
            "Higher scores indicate stronger multimodal expert-question answering with tools.",
            ("Provider evaluation provides tools to the model.",),
            (
                "Not comparable to MMMU-Pro results without tools.",
                "Prompting, tool availability, and image preprocessing can affect results.",
            ),
        ),
        official_source=MMMU_PRO_SOURCE,
    ),
    BenchmarkDefinition(
        id="charxiv",
        display_name="CharXiv",
        track=BenchmarkTrack.MULTIMODAL,
        category=BenchmarkCategory.MULTIMODAL_UNDERSTANDING,
        dataset_edition="CharXiv reasoning",
        unit="percent",
        minimum=0,
        maximum=100,
        direction=ScoreDirection.HIGHER_IS_BETTER,
        setup_variant="Provider-reported setup; see score details",
        info=_info(
            "Understanding and reasoning over complex scientific charts and figures.",
            "CharXiv reasoning benchmark.",
            "Exact-answer accuracy reported as a percentage.",
            "Higher scores indicate stronger chart-grounded multimodal reasoning under each reported setup.",
            ("Use the tool availability and conditions recorded in score details.",),
            (
                "No-tool and Python-assisted results share this reference column.",
                "Tool access, chart rendering, and prompt format can materially affect results; scores are not strictly apples-to-apples.",
            ),
        ),
        official_source=CHARXIV_SOURCE,
    ),
    *EXTENDED_BENCHMARKS,
    BenchmarkDefinition(
        id="deep-swe-1-0",
        display_name="DeepSWE 1.0",
        track=BenchmarkTrack.TEXT_CODE,
        category=BenchmarkCategory.CODING,
        dataset_edition="DeepSWE 1.0",
        unit="percent",
        minimum=0,
        maximum=100,
        direction=ScoreDirection.HIGHER_IS_BETTER,
        setup_variant="Datacurve evaluation; provider harnesses run by Artificial Analysis",
        info=_info(
            "Long-horizon software-engineering tasks assessed by an objective task-success signal.",
            "DeepSWE 1.0, as evaluated by Datacurve.",
            "Task success rate reported as a percentage.",
            "Higher scores indicate more tasks completed under each provider's harness.",
            (
                "Evaluation created by Datacurve and run with each model provider's harnesses by Artificial Analysis.",
            ),
            (
                "Cross-provider harness differences limit direct comparison.",
                "It measures agentic engineering, not standalone code generation.",
            ),
        ),
        official_source=DEEP_SWE_10_SOURCE,
        archived_at=ARCHIVED_AT,
    ),
)


def _score(
    model_id: str,
    benchmark_id: str,
    value: float,
    source: SourceReference,
    *setup: tuple[str, str],
) -> BenchmarkScore:
    return BenchmarkScore(
        model_id=model_id,
        benchmark_id=benchmark_id,
        value=value,
        setup=tuple(SetupDetail(label=label, value=detail) for label, detail in setup),
        source=source,
    )


QWEN_FLASH_NEXT_ROW = ("Model", "Reported for the open-weight Qwen3.8-Flash-Next")
QWEN_COMPARISON_ROW = (
    "Evaluation",
    "Comparison column in the Qwen3.8-Flash-Next model card",
)
DEEPSEEK_CARD_ROW = ("Evaluation", "DeepSeek-V4.1-Flash model card comparison table")


SCORES = (
    # OpenAI
    _score(
        "gpt-6-3-astra", "gpqa-diamond", 96.6, OPENAI_GPT_63_SYSTEM_CARD,
        ("Tools", "No tools"),
        ("Evaluation", "System card Table 2; 4-choice, 198 questions"),
    ),
    _score(
        "gpt-6-3-astra", "sec-bench-pro", 89.89, OPENAI_GPT_63_SYSTEM_CARD,
        ("Effort", "Best observed across production reasoning efforts and Persistent mode"),
        ("Evaluation", "System card Table 4; vulnerability reproduction pass@1"),
    ),
    _score(
        "gpt-6-3-astra", "terminal-bench-4-1", 67.3, OPENAI_GPT_63_ASTRA,
        ("Evaluation", "OpenAI launch table; effort setting not stated"),
    ),
    _score(
        "gpt-6-3-astra", "frontiercode-2-0", 48.4, OPENAI_GPT_63_ASTRA,
        ("Evaluation", "OpenAI launch table (FrontierCode-AA 2.0); effort not stated"),
    ),
    _score(
        "gpt-6-3-astra", "terminal-bench-science-0-1", 78.9, OPENAI_GPT_63_ASTRA,
        ("Evaluation", "OpenAI launch table; effort setting not stated"),
    ),
    _score(
        "gpt-6-3-astra", "vals-index", 71.7, OPENAI_GPT_63_ASTRA,
        ("Evaluation", "OpenAI launch table (Vals Index v2.3); Vals leaderboard lists 71.74%"),
    ),
    _score(
        "gpt-6-3-astra", "aa-intelligence-index", 64.0, OPENAI_GPT_63_ASTRA,
        ("Evaluation", "OpenAI launch table (AA Intelligence Index v5.0.2, run by Artificial Analysis)"),
    ),
    _score(
        "gpt-6-3-astra", "vals-code-migration", 89.6, OPENAI_GPT_63_ASTRA,
        ("Evaluation", "OpenAI launch table (Vals Code Migration v1.1)"),
    ),
    _score(
        "gpt-6-2-astra", "gpqa-diamond", 97.0, OPENAI_GPT_62_SYSTEM_CARD,
        ("Tools", "No tools"),
        ("Evaluation", "4-choice, 198 questions; reasoning effort not stated"),
    ),
    _score(
        "gpt-6-2-sol", "gpqa-diamond", 96.0, OPENAI_GPT_62_SYSTEM_CARD,
        ("Tools", "No tools"),
        ("Evaluation", "4-choice, 198 questions; reasoning effort not stated"),
    ),
    _score(
        "gpt-6-luna", "deep-swe-1-1", 66.6, OPENAI_GPT_6_SOL_LUNA,
        ("Reasoning effort", "max"),
        ("Evaluation", "OpenAI release table; harness not further disclosed"),
    ),
    # Google
    _score(
        "gemini-helium", "terminal-bench-4-1", 60.0, GOOGLE_GEMINI_HELIUM,
        ("Evaluation", "Cheating-adjusted accuracy; Google model card; harness and thinking level not stated"),
        ("Also on the card", "Gemini Hydrogen 59.7 under the same setup (its own card's 57.0 uses mini-swe-agent)"),
    ),
    _score(
        "gemini-helium", "terminal-bench-science-0-1", 61.0, GOOGLE_GEMINI_HELIUM,
        ("Harness", "Native harness"),
        ("Evaluation", "Google model card; thinking level not stated"),
        ("Also on the card", "Gemini Hydrogen 52.9 under the same setup (its own card's 51.4 uses mini-swe-agent)"),
    ),
    # Meta
    _score(
        "muse-ember-1-1", "terminal-bench-4-1", 54.0, META_MUSE_EMBER_11,
        ("Reasoning effort", "max"),
        ("Harness", "mini-swe-agent (per Meta's footnote)"),
        ("Evaluation", "Meta evaluation table (Terminal-Bench 4.1-AA)"),
    ),
    _score(
        "muse-ember-1-1", "frontiercode-2-0", 29.7, META_MUSE_EMBER_11,
        ("Reasoning effort", "max"),
        ("Evaluation", "Meta evaluation table (FrontierCode 2.0.1-AA, run by Artificial Analysis)"),
    ),
    _score(
        "muse-ember-1-1", "osworld-2-1", 75.7, META_MUSE_EMBER_11,
        ("Reasoning effort", "max"),
        ("Scoring", "Partial credit (binary 39.1)"),
    ),
    _score(
        "muse-ember-1-1", "vals-index", 61.7, META_MUSE_EMBER_11,
        ("Reasoning effort", "max"),
        ("Evaluation", "Meta evaluation table (Vals Index)"),
    ),
    _score(
        "muse-ember-1-1", "aa-intelligence-index", 41, META_MUSE_EMBER_11,
        ("Reasoning effort", "max"),
        ("Evaluation", "Meta evaluation table (Artificial Analysis Index; v5.0.2 per chart caption)"),
    ),
    _score(
        "muse-glimmer-1-5", "aa-intelligence-index", 34, META_MUSE_GLIMMER_15_CARD,
        ("Reasoning effort", "xhigh"),
        ("Evaluation", "Meta model card (Artificial Analysis Intelligence Index v5.0.2, run by Artificial Analysis)"),
    ),
    _score(
        "muse-glimmer-1-5", "deep-swe-1-1", 74.1, META_MUSE_GLIMMER_15_CARD,
        ("Reasoning effort", "xhigh"),
        ("Harness", "mini-swe-agent v2"),
        ("Evaluation", "Meta model card"),
    ),
    _score(
        "muse-glimmer-1-5", "frontiercode-2-0", 26.2, META_MUSE_GLIMMER_15_CARD,
        ("Reasoning effort", "xhigh"),
        ("Evaluation", "Meta model card (FrontierCode-AA 2.0, run by Artificial Analysis)"),
    ),
    _score(
        "muse-glimmer-1-5", "terminal-bench-4-1", 34.9, META_MUSE_GLIMMER_15_CARD,
        ("Reasoning effort", "xhigh"),
        ("Evaluation", "Meta model card (Terminal-Bench 4.1-AA, run by Artificial Analysis)"),
    ),
    _score(
        "muse-glimmer-1-5", "terminal-bench-science-0-1", 18.1, META_MUSE_GLIMMER_15_CARD,
        ("Reasoning effort", "xhigh"),
        ("Evaluation", "Meta model card (Terminal-Bench-Science 0.1-AA, run by Artificial Analysis)"),
    ),
    _score(
        "muse-glimmer-1-5", "osworld-2-1", 32.1, META_MUSE_GLIMMER_15_CARD,
        ("Reasoning effort", "xhigh"),
        ("Subset", "Not stated by provider"),
        ("Scoring", "Not stated by provider (binary or partial credit)"),
        ("Evaluation", "Meta model card"),
    ),
    _score(
        "muse-glimmer-1-5", "mmmu-pro", 80, META_MUSE_GLIMMER_15_CARD,
        ("Reasoning effort", "xhigh"),
        ("Evaluation", "Meta model card; tools setting not stated"),
    ),
    _score(
        "muse-glimmer-1-5", "chartography", 29.8, META_MUSE_GLIMMER_15_CARD,
        ("Tools", "No tools"),
        ("Reasoning effort", "xhigh"),
        ("Evaluation", "Meta model card (Chartography, original setup)"),
    ),
    _score(
        "muse-glimmer-1-5", "chartography-tools", 78.0, META_MUSE_GLIMMER_15_CARD,
        ("Tools", "Python"),
        ("Reasoning effort", "xhigh"),
        ("Evaluation", "Meta model card (Chartography, with Python)"),
    ),
    _score(
        "muse-wonder", "deep-swe-1-1", 78.8, META_MUSE_WONDER,
        ("Reasoning effort", "max"),
        ("Evaluation", "Meta model page; harness not further disclosed"),
    ),
    _score(
        "muse-spark-1-3", "deep-swe-1-1", 75.4, META_MUSE_SPARK,
        ("Reasoning effort", "max"),
        ("Evaluation", "Meta model page; harness not further disclosed"),
    ),
    _score(
        "muse-spark-1-3", "terminal-bench-2-1", 88.8, META_MUSE_SPARK,
        ("Reasoning effort", "max"),
        ("Evaluation", "Meta model page; harness not further disclosed"),
    ),
    # xAI
    _score(
        "grok-4-7", "deep-swe-1-1", 71.0, XAI_GROK_47,
        ("Harness", "mini-SWE-agent"),
        ("Reasoning effort", "high"),
        ("Attempts", "pass@1"),
    ),
    _score(
        "grok-4-6", "deep-swe-1-1", 65.9, XAI_GROK_46,
        ("Evaluation", "Provider-reported release evaluation"),
    ),
    _score(
        "grok-4-6", "terminal-bench-3-0", 26.0, XAI_GROK_46,
        ("Evaluation", "Provider-reported release evaluation"),
    ),
    # Z.AI
    _score(
        "glm-5-3", "deep-swe-1-1", 66.9, ZAI_GLM_53_DOCS,
        ("Harness", "mini-swe-agent, official pier evaluation framework"),
    ),
    _score(
        "glm-5-3", "terminal-bench-2-1", 88.2, ZAI_GLM_53,
        ("Harness", "Claude Code 2.1.207"),
        ("Evaluation", "Temperature 1.0, top_p 1, 6-hour timeout"),
    ),
    _score(
        "glm-5-3", "terminal-bench-3-0", 28.3, ZAI_GLM_53_DOCS,
        ("Evaluation", "Provider-reported release evaluation"),
    ),
    _score(
        "glm-5-3-flash", "deep-swe-1-1", 63.4, ZAI_GLM_53_FLASH_DOCS,
        ("Harness", "mini-swe-agent, official pier evaluation framework"),
    ),
    # Alibaba / Qwen
    _score(
        "qwen3-8-flash", "swe-bench-pro", 62.5, QWEN_38_FLASH_NEXT,
        QWEN_FLASH_NEXT_ROW,
        ("Harness", "Claude Code, 256K context"),
    ),
    _score(
        "qwen3-8-flash", "gpqa-diamond", 91.7, QWEN_38_FLASH_NEXT,
        QWEN_FLASH_NEXT_ROW,
    ),
    _score(
        "qwen3-8-flash", "charxiv", 84.6, QWEN_38_FLASH_NEXT,
        QWEN_FLASH_NEXT_ROW,
        ("Tools", "No code interpreter"),
    ),
    _score(
        "qwen3-8-flash", "deep-swe-1-1", 58.7, QWEN_38_FLASH_NEXT,
        QWEN_FLASH_NEXT_ROW,
        ("Harness", "Best of Claude Code and mini-SWE-agent"),
    ),
    # DeepSeek
    _score(
        "deepseek-v4-1-flash", "terminal-bench-4-1", 61.1, DEEPSEEK_V41_FLASH_1214_CARD,
        ("Model", "Snapshot DeepSeek-V4.1-Flash-1214"),
        ("Evaluation", "Official model card; Claude Code harness"),
    ),
    _score(
        "deepseek-v4-1-flash", "terminal-bench-science-0-1", 46.5, DEEPSEEK_V41_FLASH_1214_CARD,
        ("Model", "Snapshot DeepSeek-V4.1-Flash-1214"),
        ("Evaluation", "Official model card"),
    ),
    _score(
        "deepseek-v4-1-flash", "osworld-2-1", 83.3, DEEPSEEK_V41_FLASH_1214_CARD,
        ("Model", "Snapshot DeepSeek-V4.1-Flash-1214"),
        ("Subset", "Official 82-task offline subset"),
        ("Scoring", "Not stated by provider (binary or partial credit)"),
        ("Evaluation", "Official model card"),
    ),
    _score(
        "deepseek-v4-pro", "gpqa-diamond", 92.4, DEEPSEEK_V41_FLASH_CARD,
        DEEPSEEK_CARD_ROW,
        ("Reasoning effort", "max"),
    ),
    _score(
        "deepseek-v4-pro", "terminal-bench-2-1", 87.9, DEEPSEEK_V41_FLASH_CARD,
        DEEPSEEK_CARD_ROW,
        ("Harness", "DeepSeek Harness, minimal mode"),
    ),
    _score(
        "deepseek-v4-pro", "terminal-bench-3-0", 11.8, DEEPSEEK_V41_FLASH_CARD,
        DEEPSEEK_CARD_ROW,
        ("Harness", "DeepSeek Harness, minimal mode"),
    ),
    _score(
        "deepseek-v4-pro", "deep-swe-1-1", 62.7, DEEPSEEK_V41_FLASH_CARD,
        DEEPSEEK_CARD_ROW,
        ("Harness", "mini-SWE"),
    ),
    _score(
        "deepseek-v4-1-flash", "deep-swe-1-1", 77.0, DEEPSEEK_V41_FLASH_1017,
        ("Model", "Snapshot DeepSeek-V4.1-Flash-1017"),
        ("Harness", "mini-SWE-v2"),
    ),
    # Moonshot AI / Kimi
    _score(
        "kimi-k3-1-pro", "gpqa-diamond", 94.2, MOONSHOT_K31_PRO,
        ("Tools", "No tools"),
        ("Reasoning effort", "max"),
    ),
    _score(
        "kimi-k3-1-pro", "deep-swe-1-1", 75.5, MOONSHOT_K31_PRO,
        ("Harness", "Claude Code"),
        ("Reasoning effort", "max"),
    ),
    _score(
        "kimi-k3-1-pro", "mmmu-pro", 84.1, MOONSHOT_K31_PRO,
        ("Tools", "No tools"),
        ("Reasoning effort", "max"),
        ("Runs", "Mean of 4"),
    ),
    _score(
        "kimi-k3-1-pro", "mmmu-pro-tools", 90.0, MOONSHOT_K31_PRO,
        ("Tools", "Python"),
        ("Reasoning effort", "max"),
        ("Runs", "Mean of 4"),
    ),
    _score(
        "kimi-k3-1-pro", "charxiv", 89.0, MOONSHOT_K31_PRO,
        ("Tools", "No tools"),
        ("Reasoning effort", "max"),
    ),
    _score(
        "kimi-k3", "deep-swe-1-1", 67.3, MOONSHOT_K3,
        ("Harness", "mini-SWE-agent, reasoning effort max"),
    ),
    _score(
        "kimi-k3", "terminal-bench-2-1", 88.3, MOONSHOT_K3,
        ("Harness", "Kimi Code"),
        ("Reasoning effort", "max"),
    ),
    _score(
        "kimi-k3", "gpqa-diamond", 93.5, MOONSHOT_K3,
        ("Reasoning effort", "max"),
    ),
    _score(
        "kimi-k3", "mmmu-pro", 81.6, MOONSHOT_K3,
        ("Tools", "No tools"),
        ("Reasoning effort", "max"),
    ),
    _score(
        "kimi-k3", "mmmu-pro-tools", 83.4, MOONSHOT_K3,
        ("Tools", "Python"),
        ("Reasoning effort", "max"),
    ),
    _score(
        "kimi-k3", "charxiv", 91.3, MOONSHOT_K3,
        ("Tools", "Python"),
        ("Reasoning effort", "max"),
    ),
    _score(
        "kimi-k2-6", "swe-bench-pro", 58.6, MOONSHOT_K26,
        ("Tools", "Tools available"),
    ),
    _score(
        "kimi-k2-6", "charxiv", 86.7, MOONSHOT_K26,
        ("Tools", "Python tool available"),
    ),
    # MiniMax
    _score(
        "minimax-m3-1-flash", "deep-swe-1-1", 73.7, MINIMAX_M31_FLASH,
        ("Harness", "mini-SWE-agent 2.4.5, 512K context"),
    ),
    _score(
        "minimax-m3-1-flash", "charxiv", 82.5, MINIMAX_M31_FLASH,
        ("Evaluation", "CharXiv reasoning questions, GPT-5.5 judge"),
    ),
    # --- December 2026 coverage pass: gaps in existing columns ---
    _score(
        "qwen3-8-27b", "gpqa-diamond", 89.2, QWEN_38_27B,
        ("Evaluation", "Qwen model card; setup not further disclosed"),
    ),
    _score(
        "qwen3-7-plus", "gpqa-diamond", 90.3, QWEN_38_FLASH_NEXT,
        QWEN_COMPARISON_ROW,
    ),
    _score(
        "kimi-k2-6", "gpqa-diamond", 90.5, MOONSHOT_K26_CARD,
        ("Mode", "Thinking, temperature 1.0, top-p 1.0"),
    ),
    _score(
        "kimi-k2-6", "aime-2026", 96.4, MOONSHOT_K26_CARD,
        ("Mode", "Thinking, up to 98,304 output tokens"),
    ),
    _score(
        "kimi-k2-6", "swe-bench-verified", 80.2, MOONSHOT_K26_CARD,
        ("Harness", "In-house framework adapted from SWE-agent"),
        ("Runs", "Mean of 10"),
    ),
    _score(
        "qwen3-8-27b", "swe-bench-pro", 61.7, QWEN_38_27B,
        ("Harness", "Claude Code, 256K context"),
    ),
    _score(
        "qwen3-7-plus", "swe-bench-pro", 55.8, QWEN_38_FLASH_NEXT,
        QWEN_COMPARISON_ROW,
        ("Harness", "Claude Code, 256K context"),
    ),
    _score(
        "qwen3-8-27b", "terminal-bench-2-1", 73.0, QWEN_38_27B,
        ("Harness", "Terminus"),
    ),
    _score(
        "glm-5-3-flash", "terminal-bench-2-1", 84.3, ZAI_GLM_53_FLASH_BLOG,
        ("Harness", "Claude Code 2.1.207"),
        ("Evaluation", "Temperature 1.0, top_p 1, 6-hour timeout"),
    ),
    _score(
        "qwen3-8-27b", "deep-swe-1-1", 42.2, QWEN_38_27B,
        ("Harness", "Best of Claude Code and mini-SWE-agent"),
    ),
    _score(
        "qwen3-7-plus", "deep-swe-1-1", 16.5, QWEN_38_FLASH_NEXT,
        QWEN_COMPARISON_ROW,
        ("Harness", "Best of Claude Code and mini-SWE-agent"),
    ),
    _score(
        "qwen3-8-27b", "charxiv", 83.7, QWEN_38_27B,
        ("Tools", "No code interpreter"),
    ),
    _score(
        "qwen3-7-plus", "charxiv", 85.8, QWEN_38_FLASH_NEXT,
        QWEN_COMPARISON_ROW,
        ("Tools", "No code interpreter"),
    ),
    _score(
        "glm-5-3-flash", "charxiv", 89.4, ZAI_GLM_53_FLASH_BLOG,
        ("Tools", "Tools available"),
    ),
    _score(
        "kimi-k2-6", "mmmu-pro", 79.4, MOONSHOT_K26_CARD,
        ("Tools", "No tools"),
        ("Runs", "Mean of 3"),
    ),
    _score(
        "kimi-k2-6", "mmmu-pro-tools", 80.1, MOONSHOT_K26_CARD,
        ("Tools", "Python"),
        ("Runs", "Mean of 3"),
    ),
    # --- Terminal-Bench 4.0 ---
    _score(
        "claude-opus-5-5", "terminal-bench-4-0", 66.4, ANTHROPIC_OPUS_55,
        ("Reasoning effort", "xhigh"),
        ("Evaluation", "Production safeguards on; standard error 2.6"),
    ),
    _score(
        "claude-sonnet-5-5", "terminal-bench-4-0", 70.6, ANTHROPIC_SONNET_55,
        ("Evaluation", "Anthropic release table; effort not stated"),
    ),
    _score(
        "claude-haiku-5-5", "terminal-bench-4-0", 39.2, ANTHROPIC_HAIKU_55,
        ("Evaluation", "Anthropic release table; effort not stated"),
    ),
    _score(
        "gemini-4-carbon", "terminal-bench-4-0", 65.2, GOOGLE_GEMINI_4_CARBON,
        ("Evaluation", "Run by Artificial Analysis (Terminal-Bench 4.0 AA)"),
    ),
    _score(
        "grok-4-7", "terminal-bench-4-0", 37.6, XAI_GROK_47,
        ("Reasoning effort", "xhigh"),
        ("Evaluation", "Release table; the Grok 4.7 model card lists 38.0"),
    ),
    _score(
        "grok-4-6", "terminal-bench-4-0", 20.3, XAI_GROK_47,
        ("Reasoning effort", "high"),
        ("Evaluation", "Comparison row in the Grok 4.7 release"),
    ),
    _score(
        "muse-wonder", "terminal-bench-4-0", 52.0, META_MUSE_WONDER,
        ("Reasoning effort", "max"),
        ("Evaluation", "Run by Artificial Analysis (Terminal-Bench 4.0-AA)"),
    ),
    _score(
        "muse-ember", "terminal-bench-4-0", 40.9, META_MUSE_EMBER,
        ("Reasoning effort", "max"),
        ("Harness", "Best published harness"),
    ),
    _score(
        "deepseek-v4-1-flash", "terminal-bench-4-0", 42.3, DEEPSEEK_V41_FLASH_1017_CARD,
        ("Model", "Snapshot DeepSeek-V4.1-Flash-1017"),
        ("Harness", "Claude Code"),
    ),
    _score(
        "deepseek-v4-pro", "terminal-bench-4-0", 12.4, DEEPSEEK_V41_FLASH_CARD,
        DEEPSEEK_CARD_ROW,
        ("Harness", "DeepSeek Harness, minimal mode"),
    ),
    _score(
        "kimi-k3-1-pro", "terminal-bench-4-0", 65.7, MOONSHOT_K31_PRO,
        ("Harness", "Claude Code"),
        ("Reasoning effort", "max"),
    ),
    _score(
        "minimax-m3-1-flash", "terminal-bench-4-0", 38.1, MINIMAX_M31_FLASH,
        ("Harness", "Codex 0.149.1"),
    ),
    # --- Terminal-Bench 4.1 ---
    _score(
        "gemini-4-neon", "terminal-bench-4-1", 65.2, GOOGLE_GEMINI_4_NEON,
        ("Evaluation", "Run by Artificial Analysis; cheating-adjusted accuracy"),
        ("Harness", "Antigravity-CLI 1.5.9"),
    ),
    _score(
        "gemini-4-hydrogen", "terminal-bench-4-1", 57.0, GOOGLE_GEMINI_4_HYDROGEN,
        ("Evaluation", "Cheating-adjusted accuracy, mean of 5 attempts"),
        ("Harness", "mini-swe-agent vision harness"),
        ("Reasoning effort", "high"),
    ),
    _score(
        "minimax-m4", "terminal-bench-4-1", 56.6, MINIMAX_M4_REPORT,
        ("Reasoning effort", "max"),
        ("Evaluation", "Technical report Table 2; harness not stated"),
    ),
    # --- Terminal-Bench-Science 0.1 ---
    _score(
        "claude-fable-5-2", "terminal-bench-science-0-1", 74.6, ANTHROPIC_FABLE_52,
        ("Evaluation", "Highest available effort, safeguards on"),
    ),
    _score(
        "claude-opus-5-5", "terminal-bench-science-0-1", 58.7, ANTHROPIC_OPUS_55,
        ("Reasoning effort", "max"),
    ),
    _score(
        "gemini-4-carbon", "terminal-bench-science-0-1", 64.8, GOOGLE_GEMINI_4_CARBON,
        ("Evaluation", "Run by Artificial Analysis"),
    ),
    _score(
        "gemini-4-neon", "terminal-bench-science-0-1", 70.5, GOOGLE_GEMINI_4_NEON,
        ("Harness", "mini-swe-agent vision harness"),
        ("Evaluation", "Average reward over 5 attempts"),
    ),
    _score(
        "gemini-4-hydrogen", "terminal-bench-science-0-1", 51.4, GOOGLE_GEMINI_4_HYDROGEN,
        ("Harness", "mini-swe-agent vision harness"),
        ("Evaluation", "Average reward over 5 attempts"),
    ),
    _score(
        "kimi-k3-1-pro", "terminal-bench-science-0-1", 38.1, MOONSHOT_K31_PRO,
        ("Harness", "Claude Code"),
        ("Reasoning effort", "max"),
    ),
    # --- Humanity's Last Exam ---
    _score(
        "claude-sonnet-5-5", "hle", 56.9, ANTHROPIC_HAIKU_55,
        ("Tools", "No tools"),
        ("Evaluation", "Comparison table in the Haiku 5.5 release"),
    ),
    _score(
        "claude-haiku-5-5", "hle", 45.9, ANTHROPIC_HAIKU_55,
        ("Tools", "No tools"),
    ),
    _score(
        "qwen3-8-flash", "hle", 35.9, QWEN_38_FLASH_NEXT,
        QWEN_FLASH_NEXT_ROW,
        ("Judge", "GPT-4o"),
    ),
    _score(
        "qwen3-8-27b", "hle", 30.8, QWEN_38_27B,
        ("Judge", "GPT-4o"),
    ),
    _score(
        "qwen3-7-plus", "hle", 34.7, QWEN_38_FLASH_NEXT,
        QWEN_COMPARISON_ROW,
        ("Judge", "GPT-4o"),
    ),
    _score(
        "deepseek-v4-pro", "hle", 42.7, DEEPSEEK_V4_PRO_CARD,
        ("Tools", "No tools"),
    ),
    _score(
        "deepseek-v4-1-flash", "hle", 42.6, DEEPSEEK_V41_FLASH_1017_CARD,
        ("Model", "Snapshot DeepSeek-V4.1-Flash-1017"),
        ("Tools", "No tools"),
    ),
    _score(
        "kimi-k3-1-pro", "hle", 51.1, MOONSHOT_K31_PRO,
        ("Tools", "No tools"),
        ("Evaluation", "HLE-Full, 2,500 questions"),
    ),
    _score(
        "kimi-k3", "hle", 43.5, MOONSHOT_K3,
        ("Tools", "No tools"),
        ("Evaluation", "HLE-Full"),
    ),
    _score(
        "kimi-k2-6", "hle", 34.7, MOONSHOT_K26_CARD,
        ("Tools", "No tools"),
        ("Evaluation", "HLE-Full"),
    ),
    _score(
        "minimax-m3-1-flash", "hle", 43.4, MINIMAX_M31_FLASH,
        ("Tools", "No tools"),
    ),
    _score(
        "claude-fable-5-2", "hle-tools", 74.2, ANTHROPIC_FABLE_52,
        ("Tools", "Tools available"),
    ),
    _score(
        "claude-opus-5-5", "hle-tools", 67.7, ANTHROPIC_OPUS_55,
        ("Tools", "Tools available"),
        ("Reasoning effort", "max"),
    ),
    _score(
        "claude-sonnet-5-5", "hle-tools", 64.5, ANTHROPIC_SONNET_55,
        ("Tools", "Tools available"),
    ),
    _score(
        "claude-haiku-5-5", "hle-tools", 57.4, ANTHROPIC_HAIKU_55,
        ("Tools", "Tools available"),
    ),
    _score(
        "glm-5-3", "hle-tools", 62.5, ZAI_GLM_53,
        ("Tools", "Tools available"),
        ("Judge", "GPT-5.6-luna (medium)"),
    ),
    _score(
        "glm-5-3-flash", "hle-tools", 55.3, ZAI_GLM_53_FLASH_BLOG,
        ("Tools", "Tools available"),
        ("Judge", "GPT-5.6-luna (medium)"),
    ),
    _score(
        "deepseek-v4-pro", "hle-tools", 60.0, DEEPSEEK_V4_PRO_CARD,
        ("Tools", "Tools available"),
    ),
    _score(
        "kimi-k3-1-pro", "hle-tools", 70.0, MOONSHOT_K31_PRO,
        ("Tools", "General tools"),
        ("Evaluation", "HLE-Full"),
    ),
    _score(
        "kimi-k3", "hle-tools", 56.0, MOONSHOT_K3,
        ("Tools", "General tools"),
        ("Evaluation", "HLE-Full"),
    ),
    _score(
        "kimi-k2-6", "hle-tools", 54.0, MOONSHOT_K26_CARD,
        ("Tools", "Search, code interpreter, and browser"),
        ("Evaluation", "HLE-Full"),
    ),
    # --- OSWorld 2.1 ---
    _score(
        "claude-fable-5-2", "osworld-2-1", 89.3, ANTHROPIC_FABLE_52,
        ("Subset", "Offline set"),
        ("Scoring", "Partial credit"),
    ),
    _score(
        "claude-opus-5-5", "osworld-2-1", 87.2, ANTHROPIC_FABLE_52,
        ("Subset", "Offline set"),
        ("Scoring", "Partial credit"),
        ("Evaluation", "Comparison table in the Fable 5.2 release; the Opus 5.5 release lists 81.8 without the offline label"),
    ),
    _score(
        "claude-sonnet-5-5", "osworld-2-1", 83.9, ANTHROPIC_HAIKU_55,
        ("Subset", "Offline subset"),
        ("Evaluation", "Comparison table in the Haiku 5.5 release"),
    ),
    _score(
        "claude-haiku-5-5", "osworld-2-1", 72.4, ANTHROPIC_HAIKU_55,
        ("Subset", "Offline subset"),
    ),
    _score(
        "gemini-4-carbon", "osworld-2-1", 81.5, GOOGLE_GEMINI_4_CARBON,
        ("Subset", "82-task offline subset"),
        ("Evaluation", "Best of 3 runs, single attempt each; max 500 steps"),
    ),
    _score(
        "gemini-4-hydrogen", "osworld-2-1", 77.6, GOOGLE_GEMINI_4_HYDROGEN,
        ("Subset", "82-task offline subset"),
        ("Evaluation", "Best of 3 runs, single attempt each"),
    ),
    _score(
        "muse-wonder", "osworld-2-1", 72.6, META_MUSE_WONDER,
        ("Scoring", "Partial credit (binary 34.3)"),
        ("Reasoning effort", "max"),
    ),
    _score(
        "muse-ember", "osworld-2-1", 69.5, META_MUSE_EMBER,
        ("Scoring", "Partial credit (binary 33.8)"),
        ("Reasoning effort", "max"),
    ),
    _score(
        "kimi-k3-1-pro", "osworld-2-1", 79.6, MOONSHOT_K31_PRO,
        ("Harness", "Kimi Agent in the official OSWorld v2 repository"),
    ),
    _score(
        "minimax-m4", "osworld-2-1", 80.0, MINIMAX_M4_REPORT,
        ("Subset", "Full set"),
        ("Harness", "Claude Code with MiniMax computer-use MCP"),
        ("Reasoning effort", "max"),
    ),
    # --- OSWorld-Verified ---
    _score(
        "qwen3-8-27b", "osworld-verified", 84.3, QWEN_38_27B,
        ("Evaluation", "Qwen model card; setup not further disclosed"),
    ),
    _score(
        "kimi-k3", "osworld-verified", 84.8, MOONSHOT_K3,
        ("Reasoning effort", "max"),
    ),
    _score(
        "kimi-k2-6", "osworld-verified", 73.1, MOONSHOT_K26_CARD,
        ("Mode", "Thinking"),
    ),
    _score(
        "minimax-m3", "osworld-verified", 70.06, MINIMAX_M3_BLOG,
        ("Evaluation", "361 samples, max 200 steps"),
    ),
    # --- Chartography ---
    _score(
        "claude-fable-5-2", "chartography", 73.4, ANTHROPIC_FABLE_52,
        ("Tools", "No tools"),
    ),
    _score(
        "claude-opus-5-5", "chartography", 64.4, ANTHROPIC_SONNET_55,
        ("Tools", "No tools"),
        ("Evaluation", "Comparison table in the Sonnet 5.5 release"),
    ),
    _score(
        "claude-sonnet-5-5", "chartography", 61.6, ANTHROPIC_SONNET_55,
        ("Tools", "No tools"),
    ),
    _score(
        "claude-haiku-5-5", "chartography", 46.4, ANTHROPIC_HAIKU_55,
        ("Tools", "No tools"),
    ),
    _score(
        "gemini-4-carbon", "chartography", 72.5, GOOGLE_GEMINI_4_CARBON,
        ("Tools", "No tools"),
    ),
    _score(
        "gemini-4-neon", "chartography", 73.5, GOOGLE_GEMINI_4_NEON,
        ("Tools", "No tools"),
    ),
    _score(
        "gemini-4-hydrogen", "chartography", 66.6, GOOGLE_GEMINI_4_HYDROGEN,
        ("Tools", "No tools"),
    ),
    _score(
        "claude-opus-5-5", "chartography-tools", 89.0, ANTHROPIC_OPUS_55,
        ("Tools", "Tools available"),
    ),
    _score(
        "glm-5-3-flash", "chartography-tools", 78.0, ZAI_GLM_53_FLASH_BLOG,
        ("Tools", "Tools available"),
    ),
    _score(
        "deepseek-v4-1-flash", "chartography-tools", 83.0, DEEPSEEK_V41_FLASH_1017_CARD,
        ("Model", "Snapshot DeepSeek-V4.1-Flash-1017"),
        ("Tools", "Tools available"),
    ),
    _score(
        "kimi-k3-1-pro", "chartography-tools", 90.2, MOONSHOT_K31_PRO,
        ("Tools", "Python"),
        ("Runs", "Mean of 5"),
    ),
    # --- FrontierCode 2.0 ---
    _score(
        "claude-fable-5-2", "frontiercode-2-0", 49.1, ANTHROPIC_FABLE_52,
        ("Reasoning effort", "xhigh"),
    ),
    _score(
        "claude-opus-5-5", "frontiercode-2-0", 45.5, ANTHROPIC_FABLE_52,
        ("Evaluation", "Comparison table in the Fable 5.2 release"),
    ),
    _score(
        "gemini-4-neon", "frontiercode-2-0", 46.2, GOOGLE_GEMINI_4_NEON,
        ("Reasoning effort", "high"),
        ("Evaluation", "Public leaderboard main score"),
    ),
    _score(
        "muse-ember", "frontiercode-2-0", 27.2, META_MUSE_EMBER,
        ("Evaluation", "Run by Artificial Analysis (FrontierCode 2.0-AA)"),
        ("Reasoning effort", "max"),
    ),
    _score(
        "minimax-m4", "frontiercode-2-0", 33.0, MINIMAX_M4_REPORT,
        ("Evaluation", "Run by Artificial Analysis with the Stirrup harness"),
        ("Reasoning effort", "max"),
    ),
    # --- NL2Repo-Bench ---
    _score(
        "qwen3-8-flash", "nl2repo", 48.1, QWEN_38_FLASH_NEXT,
        QWEN_FLASH_NEXT_ROW,
        ("Harness", "Claude Code; repository download commands disabled"),
    ),
    _score(
        "qwen3-8-27b", "nl2repo", 42.3, QWEN_38_27B,
        ("Harness", "Claude Code; repository download commands disabled"),
    ),
    _score(
        "qwen3-7-plus", "nl2repo", 41.1, QWEN_38_FLASH_NEXT,
        QWEN_COMPARISON_ROW,
        ("Harness", "Claude Code; repository download commands disabled"),
    ),
    _score(
        "glm-5-3", "nl2repo", 58.0, ZAI_GLM_53,
        ("Evaluation", "1M context, 64K output, anti-hacking judge"),
    ),
    _score(
        "glm-5-3-flash", "nl2repo", 56.3, ZAI_GLM_53_FLASH_BLOG,
        ("Evaluation", "1M context, 64K output"),
    ),
    _score(
        "deepseek-v4-pro", "nl2repo", 61.5, DEEPSEEK_V4_PRO_CARD,
        ("Harness", "DeepSeek Harness, minimal mode"),
    ),
    _score(
        "deepseek-v4-1-flash", "nl2repo", 68.2, DEEPSEEK_V41_FLASH_1017_CARD,
        ("Model", "Snapshot DeepSeek-V4.1-Flash-1017"),
    ),
    _score(
        "minimax-m3-1-flash", "nl2repo", 61.2, MINIMAX_M31_FLASH,
        ("Harness", "Claude Code 2.1.233, 512K context; corrected task set"),
    ),
    # --- Toolathlon Verified ---
    _score(
        "qwen3-8-flash", "toolathlon-verified", 73.5, QWEN_38_FLASH_NEXT,
        QWEN_FLASH_NEXT_ROW,
        ("Metric", "Pass@1"),
    ),
    _score(
        "qwen3-8-27b", "toolathlon-verified", 67.1, QWEN_38_FLASH_NEXT,
        QWEN_COMPARISON_ROW,
        ("Metric", "Pass@1"),
    ),
    _score(
        "qwen3-7-plus", "toolathlon-verified", 50.6, QWEN_38_FLASH_NEXT,
        QWEN_COMPARISON_ROW,
        ("Metric", "Pass@1"),
    ),
    _score(
        "glm-5-3", "toolathlon-verified", 73.0, ZAI_GLM_53,
        ("Evaluation", "Official evaluation service, pass@1, mean of 3 runs"),
    ),
    _score(
        "glm-5-3-flash", "toolathlon-verified", 78.4, ZAI_GLM_53_FLASH_BLOG,
        ("Evaluation", "Official evaluation service, pass@1, mean of 3 runs"),
    ),
    _score(
        "deepseek-v4-pro", "toolathlon-verified", 74.1, DEEPSEEK_V4_PRO_CARD,
        ("Reasoning effort", "max"),
    ),
    _score(
        "kimi-k3", "toolathlon-verified", 76.5, MOONSHOT_K3,
        ("Reasoning effort", "max"),
    ),
    # --- SEC-bench Pro ---
    _score(
        "gpt-6-2-astra", "sec-bench-pro", 86.75, OPENAI_GPT_62_SYSTEM_CARD,
        ("Reasoning effort", "max"),
        ("Metric", "Pass@1"),
    ),
    _score(
        "gpt-6-2-sol", "sec-bench-pro", 88.34, OPENAI_GPT_62_SYSTEM_CARD,
        ("Reasoning effort", "max"),
        ("Metric", "Pass@1"),
    ),
    _score(
        "gpt-6-luna", "sec-bench-pro", 48.5, OPENAI_GPT_6_OCTOBER,
        ("Reasoning effort", "max"),
        ("Model", "October 7, 2026 Luna release"),
    ),
    _score(
        "gemini-4-carbon", "sec-bench-pro", 88.2, GOOGLE_GEMINI_4_CARBON,
        ("Harness", "Antigravity"),
        ("Evaluation", "Pass@1 on the 183-task May 2026 split, mean of 3 attempts"),
    ),
    _score(
        "gemini-4-neon", "sec-bench-pro", 90.5, GOOGLE_GEMINI_4_NEON,
        ("Harness", "Antigravity"),
        ("Evaluation", "Pass@1 on the 183-task May 2026 split, mean of 3 attempts"),
    ),
    _score(
        "deepseek-v4-pro", "sec-bench-pro", 56.4, DEEPSEEK_V41_FLASH_CARD,
        DEEPSEEK_CARD_ROW,
        ("Harness", "Claude Code"),
    ),
    # --- BrowseComp ---
    _score(
        "kimi-k3-1-pro", "browsecomp", 92.1, MOONSHOT_K31_PRO,
        ("Evaluation", "Context compaction at 200K tokens, 500 steps max"),
    ),
    _score(
        "kimi-k3", "browsecomp", 91.2, MOONSHOT_K3,
        ("Evaluation", "Context compaction at 300K tokens"),
    ),
    _score(
        "kimi-k2-6", "browsecomp", 83.2, MOONSHOT_K26_CARD,
        ("Evaluation", "Discard-all context management"),
    ),
    _score(
        "minimax-m3", "browsecomp", 83.5, MINIMAX_M3,
        ("Harness", "WebExplorer; history discarded above 64K tokens"),
    ),
    # --- CyberGym ---
    _score(
        "glm-5-3", "cybergym", 84.5, ZAI_GLM_53,
        ("Harness", "Claude Code, no web tools"),
        ("Evaluation", "Pass@1, single run, 1,507 tasks"),
    ),
    _score(
        "deepseek-v4-pro", "cybergym", 83.3, DEEPSEEK_V4_PRO_CARD,
        ("Reasoning effort", "max"),
    ),
    _score(
        "minimax-m3-1-flash", "cybergym", 82.2, MINIMAX_M31_FLASH,
        ("Harness", "Claude Code 2.1.263, 1M context"),
    ),
    # --- BabyVision (with tools) ---
    _score(
        "kimi-k3-1-pro", "babyvision-tools", 95.4, MOONSHOT_K31_PRO,
        ("Tools", "Python"),
        ("Runs", "Mean of 4"),
    ),
    _score(
        "kimi-k3", "babyvision-tools", 85.7, MOONSHOT_K3,
        ("Tools", "Python"),
    ),
    _score(
        "kimi-k2-6", "babyvision-tools", 68.5, MOONSHOT_K26_CARD,
        ("Tools", "Python"),
    ),
    _score(
        "qwen3-8-27b", "babyvision-tools", 85.6, QWEN_38_27B,
        ("Tools", "Code interpreter"),
    ),
    _score(
        "deepseek-v4-1-flash", "babyvision-tools", 92.5, DEEPSEEK_V41_FLASH_1017_CARD,
        ("Model", "Snapshot DeepSeek-V4.1-Flash-1017"),
        ("Tools", "Tools available"),
    ),
    _score(
        "minimax-m3-1-flash", "babyvision-tools", 91.0, MINIMAX_M31_FLASH,
        ("Tools", "Tools available"),
    ),
    # Archived models
    _score(
        "gpt-5-6-sol", "deep-swe-1-1", 72.7, OPENAI_GPT_56,
        ("Evaluation", "OpenAI release table; harness not further disclosed"),
    ),
    _score(
        "gpt-5-6-terra", "deep-swe-1-1", 69.6, OPENAI_GPT_56,
        ("Evaluation", "OpenAI release table; harness not further disclosed"),
    ),
    _score(
        "gpt-5-6-luna", "deep-swe-1-1", 67.2, OPENAI_GPT_56,
        ("Evaluation", "OpenAI release table; harness not further disclosed"),
    ),
    _score(
        "claude-haiku-4-5", "swe-bench-verified", 73.3, ANTHROPIC_HAIKU_45,
        ("Thinking budget", "128K"),
        ("Trials", "50"),
        ("Harness", "Anthropic two-tool scaffold (bash and file editing)"),
    ),
    BenchmarkScore(
        model_id="gpt-5-6-sol",
        benchmark_id="swe-bench-pro",
        value=64.6,
        setup=(
            SetupDetail(
                label="Evaluation",
                value="OpenAI release table; harness not further disclosed",
            ),
        ),
        source=OPENAI_GPT_56,
    ),
    BenchmarkScore(
        model_id="gpt-5-6-terra",
        benchmark_id="swe-bench-pro",
        value=63.4,
        setup=(
            SetupDetail(
                label="Evaluation",
                value="OpenAI release table; harness not further disclosed",
            ),
        ),
        source=OPENAI_GPT_56,
    ),
    BenchmarkScore(
        model_id="gpt-5-6-luna",
        benchmark_id="swe-bench-pro",
        value=62.7,
        setup=(
            SetupDetail(
                label="Evaluation",
                value="OpenAI release table; harness not further disclosed",
            ),
        ),
        source=OPENAI_GPT_56,
    ),
    BenchmarkScore(
        model_id="gpt-5-6-sol",
        benchmark_id="terminal-bench-2-1",
        value=88.8,
        setup=(
            SetupDetail(
                label="Evaluation",
                value="OpenAI release table; harness not further disclosed",
            ),
        ),
        source=OPENAI_GPT_56,
    ),
    BenchmarkScore(
        model_id="gpt-5-6-terra",
        benchmark_id="terminal-bench-2-1",
        value=87.4,
        setup=(
            SetupDetail(
                label="Evaluation",
                value="OpenAI release table; harness not further disclosed",
            ),
        ),
        source=OPENAI_GPT_56,
    ),
    BenchmarkScore(
        model_id="gpt-5-6-luna",
        benchmark_id="terminal-bench-2-1",
        value=84.7,
        setup=(
            SetupDetail(
                label="Evaluation",
                value="OpenAI release table; harness not further disclosed",
            ),
        ),
        source=OPENAI_GPT_56,
    ),
    _score(
        "gpt-5-6-sol", "gpqa-diamond", 94.6, OPENAI_GPT_56,
        ("Evaluation", "Provider-reported text evaluation"),
        ("Questions", "Text-only"),
    ),
    _score(
        "gpt-5-6-terra", "gpqa-diamond", 92.9, OPENAI_GPT_56,
        ("Evaluation", "Provider-reported text evaluation"),
        ("Questions", "Text-only"),
    ),
    _score(
        "gpt-5-6-luna", "gpqa-diamond", 92.3, OPENAI_GPT_56,
        ("Evaluation", "Provider-reported text evaluation"),
        ("Questions", "Text-only"),
    ),
    BenchmarkScore(
        model_id="gpt-5-6-sol", benchmark_id="mmmu-pro", value=83.0,
        setup=(SetupDetail(label="Tools", value="No tools"),), source=OPENAI_GPT_56,
    ),
    BenchmarkScore(
        model_id="gpt-5-6-terra", benchmark_id="mmmu-pro", value=80.7,
        setup=(SetupDetail(label="Tools", value="No tools"),), source=OPENAI_GPT_56,
    ),
    BenchmarkScore(
        model_id="gpt-5-6-luna", benchmark_id="mmmu-pro", value=78.4,
        setup=(SetupDetail(label="Tools", value="No tools"),), source=OPENAI_GPT_56,
    ),
    BenchmarkScore(
        model_id="gpt-5-6-sol", benchmark_id="mmmu-pro-tools", value=84.6,
        setup=(SetupDetail(label="Tools", value="Available"),), source=OPENAI_GPT_56,
    ),
    BenchmarkScore(
        model_id="gpt-5-6-terra", benchmark_id="mmmu-pro-tools", value=82.0,
        setup=(SetupDetail(label="Tools", value="Available"),), source=OPENAI_GPT_56,
    ),
    BenchmarkScore(
        model_id="gpt-5-6-luna", benchmark_id="mmmu-pro-tools", value=79.5,
        setup=(SetupDetail(label="Tools", value="Available"),), source=OPENAI_GPT_56,
    ),
    _score(
        "glm-5-2", "gpqa-diamond", 91.2, ZAI_GLM_52_JULY,
        ("Evaluation", "Provider-reported text evaluation"),
        ("Questions", "Text-only"),
    ),
    BenchmarkScore(
        model_id="glm-5-2", benchmark_id="aime-2026", value=99.2,
        setup=(SetupDetail(label="Evaluation", value="Provider-disclosed answer-format prompt and sampling"),),
        source=ZAI_GLM_52_JULY,
    ),
    BenchmarkScore(
        model_id="glm-5-2", benchmark_id="swe-bench-pro", value=62.1,
        setup=(SetupDetail(label="Harness", value="OpenHands with provider-disclosed settings"),),
        source=ZAI_GLM_52_JULY,
    ),
    BenchmarkScore(
        model_id="glm-5-2", benchmark_id="terminal-bench-2-1", value=81.0,
        setup=(SetupDetail(label="Harness", value="Terminus-2"),), source=ZAI_GLM_52_JULY,
    ),
    BenchmarkScore(
        model_id="gemini-3-5-flash", benchmark_id="swe-bench-pro", value=55.1,
        setup=(SetupDetail(label="Attempts", value="Single attempt"),), source=GOOGLE_GEMINI_OVERVIEW,
    ),
    BenchmarkScore(
        model_id="gemini-3-5-flash", benchmark_id="terminal-bench-2-1", value=76.2,
        setup=(SetupDetail(label="Harness", value="Terminus-2"),), source=GOOGLE_GEMINI_OVERVIEW,
    ),
    BenchmarkScore(
        model_id="gemini-3-1-pro", benchmark_id="swe-bench-pro", value=54.2,
        setup=(SetupDetail(label="Attempts", value="Single attempt"),), source=GOOGLE_GEMINI_OVERVIEW,
    ),
    BenchmarkScore(
        model_id="gemini-3-1-pro", benchmark_id="terminal-bench-2-1", value=70.3,
        setup=(SetupDetail(label="Harness", value="Terminus-2"),), source=GOOGLE_GEMINI_OVERVIEW,
    ),
    BenchmarkScore(
        model_id="gemini-3-5-flash", benchmark_id="mmmu-pro", value=83.6,
        setup=(SetupDetail(label="Tools", value="No tools"),), source=GOOGLE_GEMINI_OVERVIEW,
    ),
    BenchmarkScore(
        model_id="gemini-3-1-pro", benchmark_id="charxiv", value=83.3,
        setup=(SetupDetail(label="Tools", value="No tools"),), source=GOOGLE_GEMINI_OVERVIEW,
    ),
    BenchmarkScore(
        model_id="grok-4-5", benchmark_id="swe-bench-pro", value=64.7,
        setup=(SetupDetail(label="Evaluation", value="Provider-reported release evaluation"),), source=XAI_GROK_45,
    ),
    BenchmarkScore(
        model_id="grok-4-5", benchmark_id="deep-swe-1-0", value=62.0,
        setup=(
            SetupDetail(
                label="Evaluation",
                value="Created by Datacurve; run with provider harnesses by Artificial Analysis",
            ),
        ),
        source=XAI_GROK_45,
    ),
)


# Current records keep their own verified dates; the catalog date also covers
# the latest history stage and the December update passes.
CATALOG_VERIFIED_AT = max(
    (LAST_VERIFIED_AT, DECEMBER_UPDATE_AT, LATE_DECEMBER_UPDATE_AT, *history.STAGE_DATES)
)

CATALOG = ModelBenchmarkCatalog(
    catalog_version=CATALOG_VERIFIED_AT.isoformat(),
    last_verified_at=CATALOG_VERIFIED_AT,
    providers=PROVIDERS,
    models=MODELS + history.MODELS,
    benchmarks=BENCHMARKS + history.BENCHMARKS,
    scores=SCORES + history.SCORES,
)

validate_catalog(CATALOG)
