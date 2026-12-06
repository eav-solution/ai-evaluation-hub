"""Model history since ChatGPT's launch (2022-11-30), merged into `CATALOG`.

One module per backfill stage (`<provider>.py`), each exposing `STAGE_DATE`,
`MODELS` and `SCORES`; legacy benchmark definitions live in `benchmarks.py`.
Every record here is archived. Append a stage module's tuples below.
"""

from datetime import date

from app.model_benchmarks.types import BenchmarkDefinition, BenchmarkScore, ModelRecord

STAGE_DATES: tuple[date, ...] = ()
MODELS: tuple[ModelRecord, ...] = ()
BENCHMARKS: tuple[BenchmarkDefinition, ...] = ()
SCORES: tuple[BenchmarkScore, ...] = ()
