"""Model history since ChatGPT's launch (2022-11-30), merged into `CATALOG`.

One module per backfill stage (`<provider>.py`), each exposing `STAGE_DATE`,
`MODELS`, `SCORES` and optionally `BENCHMARKS`; shared legacy benchmark
definitions live in `benchmarks.py`. Every record here is archived. Add a stage
module to `STAGES` below.
"""

from datetime import date

from app.model_benchmarks.history import (
    alibaba,
    alibaba_2025,
    anthropic,
    benchmarks,
    cohere,
    deepseek,
    google,
    google_gemma,
    meta,
    minimax,
    mistral,
    moonshot,
    openai,
    openai_2025,
    xai,
    zai,
)
from app.model_benchmarks.types import BenchmarkDefinition, BenchmarkScore, ModelRecord

STAGES = (
    xai,
    openai,
    openai_2025,
    minimax,
    google_gemma,
    anthropic,
    moonshot,
    alibaba,
    meta,
    google,
    deepseek,
    cohere,
    mistral,
    alibaba_2025,
    zai,
)

STAGE_DATES: tuple[date, ...] = tuple(stage.STAGE_DATE for stage in STAGES)
MODELS: tuple[ModelRecord, ...] = tuple(m for stage in STAGES for m in stage.MODELS)
SCORES: tuple[BenchmarkScore, ...] = tuple(s for stage in STAGES for s in stage.SCORES)

BENCHMARKS: tuple[BenchmarkDefinition, ...] = tuple(
    b for module in (benchmarks, *STAGES) for b in getattr(module, "BENCHMARKS", ())
)
