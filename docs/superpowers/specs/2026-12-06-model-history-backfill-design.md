# Model Benchmarks: History Backfill since 2022-11-30 — Design

**Date:** 2026-12-06 · **Status:** Approved by owner 2026-12-06

Part C of the effort started in
`docs/superpowers/specs/2026-12-05-private-model-benchmarks-design.md`
(Part A built the archive and the Older models card; Part B the Private tab).

## Intent

The Model Benchmarks page should show the whole lifecycle of model development
since ChatGPT launched (2022-11-30), not only the current lineup. Part A made
the catalog archive-only and added an Older models card. Part C fills that card
with every model released since 2022-11-30, with its specs, launch price and
first-party benchmark scores, and makes the card readable at that size.

Today the Older card holds 25 archived models, the earliest from 2024-09, and
the catalog's 27 benchmarks are all 2025–26 benchmarks. A 2023 model would show
an empty row: none of the benchmarks it was reported on exist in the catalog.

## Decisions (owner-approved, chat 2026-12-06)

- **Every release**, not only headline releases: every size and dated snapshot
  (e.g. `gpt-4-0613`, Llama 2 7B / 13B / 70B). Roughly 300 models.
- **Providers:** the 10 approved providers, plus **Mistral** and **Cohere** as
  *history-only* providers: their models appear only in the Older card; they
  are not part of the current tier lineup.
- **Benchmarks:** every benchmark any provider reported for these models
  (MMLU, HumanEval, GSM8K, MATH, HellaSwag, DROP, BBH, ARC-C, MBPP, MGSM,
  MMMU, MathVista, …) in its release post, model card or the main results
  tables of its technical report, each added as an **archived** benchmark
  definition.
- **Sources:** first-party only, live or archived. Allowed: the provider's own
  page while it still loads; its `web.archive.org` snapshot when it does not;
  a technical report or arXiv paper written by the provider; the provider's
  own Hugging Face or GitHub model card. Third-party leaderboards (Open LLM
  Leaderboard, LMSYS Arena, Papers with Code, …) never count.
- **Pricing of retired API models:** the **launch price** from the provider's
  pricing page as archived at release, with later price changes mentioned in
  the pricing note. No snapshot found → `not_reported`.
- **View:** Older card **grouped by release year, with year chips** (option B
  of the mockups). No timeline chart.
- **Build approach:** static Python modules, one per provider, added in
  stages (approach 1 below).

## Goals

- Every model released since 2022-11-30 by the 12 providers is in the catalog,
  archived, with specs, pricing and every first-party score found.
- The Older card stays readable at ~300 rows: one year at a time, columns
  limited to the benchmarks scored in the rows shown.
- Every number is traceable to a first-party source URL that loads today.
- Catalog mistakes still fail at API import with a message naming the record.

## Non-goals

- A timeline or trend chart.
- Making Mistral or Cohere current providers (tier cards, current lineup).
  That is a separate decision about the current catalog.
- Other providers (Inflection, Microsoft Phi, AI21, NVIDIA, …).
- Models released before 2022-11-30.
- Price history beyond the launch price (later changes go in the note as
  text, not as data).
- Changes to the Private tab. Its Older card is small and stays as built.
- Pagination or lazy loading of the API payload.

## Anti-goals

- **A number not read from its source.** Every score, price and spec is read
  from the cited page during the backfill, never filled from memory or
  inferred. A missing disclosure stays missing.
- A score copied from a model family onto snapshots the provider did not name.
- A third-party number presented as provider-published.
- A current model's score hidden because its benchmark is archived.
- A history model presented as current (tier cards, tier lineup check).

## Approaches considered

1. **Static Python modules per provider, in stages (chosen).** Same pattern as
   the existing catalog; mistakes fail at import with the record named; each
   stage is one reviewable change. Cost: repetitive record code for ~2,000
   scores, eased by small helpers.
2. **JSON data files** loaded through the same pydantic types. Less verbose,
   but adds a second storage format and a loader with its own tests; only
   worth it if the data were script-generated.
3. **Scraper/parser for provider pages.** Rejected: sources are a mix of live
   pages, archive snapshots, PDFs and model cards with different layouts; a
   scraper for a one-time backfill costs more than manual entry and still
   needs every number checked by a person.

## Part 1 — Code (one stage, before any data)

### Data layout

- New package `backend/app/model_benchmarks/history/` with one module per
  provider (`openai.py`, `anthropic.py`, …, `mistral.py`, `cohere.py`) and
  `benchmarks.py` for the legacy benchmark definitions. Each provider module
  exposes `MODELS` and `SCORES` tuples; `benchmarks.py` exposes `BENCHMARKS`.
- `catalog.py` concatenates them into `CATALOG` (providers, models,
  benchmarks, scores). `validate_catalog` runs on the merged catalog, as today.
- `catalog.py` keeps today's current lineup and the 25 Part A restored
  records; it does not grow with history data.
- Shared helpers (`_source`, score/pricing builders) move to a small module
  both `catalog.py` and `history/` import, if needed to avoid duplication
  (builder's call on exact shape).
- `Mistral` and `Cohere` `ProviderRecord`s are added (id `mistral`, `cohere`).
- `ModelRecord.context_window_tokens: int | None` (`> 0` when set); payload
  type in `lib/model-benchmarks.ts` follows.

### Validation (`validation.py`)

- `HISTORY_ONLY_PROVIDER_IDS = frozenset({"mistral", "cohere"})`, disjoint
  from `APPROVED_PROVIDER_IDS`.
- Provider roster: catalog provider ids must equal
  `APPROVED_PROVIDER_IDS | HISTORY_ONLY_PROVIDER_IDS`.
- Tier lineup check (every tier has a current model) runs over
  `APPROVED_PROVIDER_IDS` only.
- Every model of a history-only provider must be archived.
- Every model's `release_date` ≥ 2022-11-30 (applies to all models; holds
  today).
- **New guard:** a score of a non-archived model on an archived benchmark is
  an error. This closes the tier-card hiding risk (tier cards show only
  non-archived benchmarks). Holds today: the only score on an archived
  benchmark is `grok-4-5` on `deep-swe-1-0`, and `grok-4-5` is archived.
- Everything else (ids, ranges, source provider match, pricing rules, source
  dates) applies to history records unchanged.

### Frontend (Public tab, Older models card)

`components/ModelBenchmarkCatalog.tsx` and `lib/model-benchmarks.ts`:

- **Year chips** above the Older card's table: one chip per release year
  present among the Older models after the provider and search filters, newest
  first, plus **All**. Single select. Each chip shows its model count.
- Default: the newest year present. If the selected year disappears under a
  filter change, fall back to the newest year present.
- Rows: the Older models of the selected year (or all), grouped under year
  header rows (`2023 · 96 models`), release date descending within a year.
- Columns: benchmarks of the current track with at least one score among the
  rows shown. Today's `benchmarksWithResults(…, models.older, …)` already does
  this once the year filter is applied before it.
- Sorting by a benchmark sorts within each year group.
- Specs & Pricing view: same chips and grouping.
- Archived benchmark headers keep Part A's "archived" marker.
- Tier cards and the Private tab are unchanged.
- Specs view renders a missing context window as "—".

### Tests

Backend (`test_model_benchmark_validation.py`):
- history-only provider with a current model fails; with only archived
  models passes and is exempt from the tier lineup;
- unknown provider still fails;
- release before 2022-11-30 fails;
- current model scored on an archived benchmark fails.

Frontend (`model-benchmark-catalog` tests, fixture data):
- chips list the years present, newest first, with counts; default newest;
- selecting a year limits rows and columns; All shows every year grouped;
- provider filter that removes the selected year falls back to newest;
- sort applies within year groups; Specs view uses the same chips.

## Part 2 — Data (one stage per provider)

### What counts as a release

A model that the provider made available under its own API model id or as its
own weights release, released on or after 2022-11-30:

- each size, each dated snapshot, and each base and instruct/chat variant
  released separately is its own record;
- coding, vision and reasoning variants of a family are included;
- **excluded:** embedding, reranking, moderation/guard classifiers, and
  models that only generate images, audio or video, or only transcribe
  speech (designer's call: the catalog compares text and multimodal
  language models).
- A model already in the catalog (current or archived) is not duplicated.
- **One record per distinct model** (designer's call). An alias that points
  at a dated snapshot (`gpt-4o` → `gpt-4o-2024-05-13`) is not its own record;
  the alias is mentioned in the snapshot's `tier_reason`/notes. `-latest`
  pointer ids are not records. `-exp` and `-preview` ids released publicly
  under their own id (`o1-preview`, `gemini-exp-1206`) are records.
- Quantized or reformatted weights (AWQ, GPTQ, GGUF, FP8 repos) are not
  releases; they are run configurations (Part B's Private tab).
- Availability counts through the provider's own API or platform (Vertex AI
  for Google included) or provider-published weights.
- **Which publisher is "the provider"** (designer's call): the provider's own
  org, its research arm or its predecessor org account counts. THUDM releases
  (ChatGLM-6B, ChatGLM2/3, GLM-4-9B; repos now under `zai-org`) count for
  `zai`; Cohere For AI / Cohere Labs (Aya) for `cohere`. LLaMA 1 counts for
  `meta` as `open_weight`, with the research-only, on-request license stated
  in `tier_reason`.

Expected size: the "~300 models" estimate from the conversation is low.
Applied literally the rule gives roughly 600–1,000 records (Qwen sizes and
lines, Code Llama, Mistral open and API lines, every snapshot). The rule is
binding, not the estimate.

### Records

- `archived_at`: the date the stage adds the record (designer's call: the
  field means "left this catalog's current lineup"; history models were never
  in it, and a sourced retirement date per model is not worth the research).
- `tier`: the tier the model held **at release**, relative to its provider's
  lineup then (GPT-4 was frontier in 2023). `tier_reason` says so.
- `verified_at` and each source's `verified_at`: the date the value was read.
- Specs (context window, modalities, weights status, availability): from the
  provider's first-party documentation or model card, live or archived.
- Pricing: launch price, `reported`, from the archived pricing page closest
  after release; later changes in `note`. No snapshot → `not_reported`, with
  the model's announcement as `pricing.source`. Weights-only → 
  `not_applicable`, as today. **Per-character launch prices** (early Claude,
  PaLM 2, Gemini 1.0/1.5; owner-approved): `not_reported`, with the published
  per-character price quoted in `note` and the archived pricing page as
  `pricing.source`; no conversion to tokens. Non-USD prices follow the existing
  exchange-rate rules, using a rate dated at launch.
- Specs that were never disclosed: any first-party page (docs, API
  reference, model card, live or archived) counts. If no first-party page
  gives a context window, the record carries none: `context_window_tokens`
  becomes `int | None` (still `> 0` when set), shown as "—" in the Specs view
  (designer's call; a Part 1 change). Modalities are always derivable from
  the provider's docs.
- Scores: on the record the provider's table names. A family-level table that
  names no snapshot goes on the snapshot that was current when the table was
  published (the launch snapshot), not on every snapshot. Snapshots without
  their own published scores show specs and pricing only.
- **Several setups for one model and benchmark** (designer's call): the score
  is the provider's headline number, the one in its main results table; if
  that table itself gives several, the first one listed. The other reported
  numbers go into the score's setup as text (`Also reported: 83.7 (5-shot)`),
  never as data.
- Setup (shots, CoT, pass@k, …) is recorded per score, as the December
  refresh does; one column per benchmark regardless of setup variant.
- Non-percentage metrics (MT-Bench 1–10, perplexity) fit the existing
  `unit`, `minimum`/`maximum` and `direction` fields.
- **Models already in the catalog** (designer's call): the 25 Part A archived
  models get their legacy-benchmark scores in their provider's stage. The
  current lineup is off limits in Part C: no legacy-benchmark scores are
  added to current models, so no legacy benchmark is un-archived and the tier
  cards stay as curated.
- Benchmark variants that are different datasets (MMLU vs MMLU-Pro vs
  MMLU-Redux, HumanEval vs HumanEval+) are separate benchmarks.
- An archived URL is a `web.archive.org/web/<timestamp>/<original>` link;
  `publisher` and `provider_id` stay the provider.

### Legacy benchmark definitions (`history/benchmarks.py`)

- **Depth (owner-approved):** scores come from the provider's release post,
  its model card, and the **main results tables** of its technical report.
  Appendix tables and per-subject / per-language breakdowns are skipped.
- Safety and bias benchmarks (TruthfulQA, ToxiGen, BBQ, …) are excluded
  (designer's call): they fit no `BenchmarkCategory`, and the catalog compares
  capability.
- Added as archived (`archived_at` = stage date) only when at least one
  history score uses it. Each has full `info`, `official_source` (the
  benchmark's paper or official page, `provider_id=None`), track and
  category from the existing enums.
- If a current model also reports a legacy benchmark later, that benchmark
  is un-archived in that change (the new guard forces this).

### Stages

One stage per provider, in this order (designer's call: largest story first):
OpenAI, Anthropic, Google, Meta, Mistral, Cohere, Alibaba, DeepSeek, xAI,
Z.ai, Moonshot, MiniMax. A large provider may be split by year (builder's
call). Each stage:

1. List the provider's releases since 2022-11-30 and their sources.
2. Enter models, legacy benchmarks the stage needs, and scores, each value
   read from the cited page.
3. **Verification pass:** a separate reviewer (fresh agent) re-opens every
   source and checks every value, id and date against it; mismatches are
   fixed before the stage is shown to the owner.
4. Bump `CATALOG_VERSION` / `LAST_VERIFIED_AT`.
5. Owner reviews; commit only after the owner approves (trailer
   `Authored-By: EaV Solution <eav782021@gmail.com>`).

### Data tests

- Per stage: a test pinning the stage's model ids (explicit list), so a later
  edit cannot silently drop a history record.
- Invariant tests cover the rest (validation runs at import); individual
  score values are not duplicated into tests.

## Left to the builder

- Exact helper shapes for history records.
- Splitting a large provider stage by year.
- Chip and year-header markup, within the existing table accessibility
  pattern.
- How the per-stage source list is gathered and kept during the work (it is
  working material, not committed data).
