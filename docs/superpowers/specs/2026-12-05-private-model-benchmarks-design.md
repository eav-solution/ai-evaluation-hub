# Model Benchmarks: Archive and Private Tab — Design

**Date:** 2026-12-05 · **Status:** Draft, awaiting user approval

## Intent

Two linked changes to the Model Benchmarks page.

1. **Archive, never delete.** Today a catalog refresh deletes replaced models
   and benchmarks. From now on nothing is deleted: a replaced record is marked
   archived and shown in an **Older models** card, so the page shows how models
   developed over time. This applies to Public and Private alike.
2. **Private tab.** Next to today's catalog (**Public**, provider-published
   scores), a **Private** tab holds benchmark results the owner ran
   themselves, to **verify** published scores and to **fill gaps**: benchmarks a
   provider never published, and run configurations a provider never tests
   (quantization at X or Y bits, a given serving engine, …).

This is parts A and B of a three-part effort. Part C, backfilling every model
since ChatGPT's launch (2022-11-30), is a separate data project with its own
brainstorm; it will pour its data into the archive built here.

## Decisions (user-approved, chat 2026-12-05)

- Tab names `Public` and `Private`.
- Private covers the same benchmark list as Public; each result is tied to a
  run configuration.
- Private results are produced **outside** the hub (lm-eval-harness, vLLM,
  llama.cpp, …) and recorded in a **static Python catalog file**. No upload,
  no DB, the hub does not run benchmarks.
- The private file is **committed to the public repository**. "Private" means
  "run by the owner", not secret.
- Public and Private never delete models (or benchmarks); old ones move to an
  Older models card, to compare development over time.
- The models and benchmarks the pending catalog refresh removed are restored
  into the archive.
- Order: A (archive) and B (Private) now, in this design; C (history since
  2022-11-30) later, separately.

## Goals

- A refresh replaces the current lineup without losing any model, benchmark or
  score.
- Older models are browsable with the same matrix, filters and details as
  current ones, ordered by release date.
- Own results sit next to the matching public score with the signed
  difference, so a verification reads at a glance.
- Several configurations of one model show side by side (bf16 vs Q8 vs Q4…).
- Catalog mistakes fail at API import with a message naming the record — the
  existing contract.

## Non-goals

- Part C (models and benchmarks from before this catalog existed).
- Trend charts. Comparison over time is the same matrix, older rows below.
- Upload UI, DB storage, running benchmarks from the hub.
- Several runs of one (configuration, benchmark) pair, variance. A re-run
  replaces the value; git history keeps the old one.
- A "discrepancy" flag with a threshold; the signed delta is shown, the reader
  judges it.
- Private configurations for models absent from the public catalog. A
  quantized build is a configuration of a public model.
- Merging the Reasoning Benchmark page into this one.
- An automated guard against deleting records. The rule lives in the catalog
  docstrings and review.

## Anti-goals

- Losing history: a refresh that drops a model, benchmark or score.
- An archived model presented as current (in a tier card, or counted toward
  the per-provider tier lineup).
- A private value presented as provider-published, or vice versa.
- A delta shown without access to both setups (public setup vs private
  configuration): they may not be comparable.
- Fabricated data. The private catalog ships empty.

## Approaches considered

How results get into the hub:

1. **Static Python catalog, run outside (chosen).** Same pattern as
   `model_benchmarks` and `reasoning_benchmarks`; cheapest; each new result is
   a code edit.
2. Upload result files (lm-eval JSON). Rejected for now: DB tables, upload
   API, a parser per harness. Upgrade path if editing the file gets tedious.
3. The hub runs benchmarks. Rejected: a separate project (datasets, scorers,
   GPU for quantized models).

Where private results live: a gitignored local file was offered; the user chose
committing to the public repo.

What happens to private results when the public catalog replaces a model or
benchmark: (a) delete them too, (b) private keeps its own copy of the details,
(c) public keeps the record, archived. The user chose (c), extended to "nothing
is ever deleted", which also removes the dangling-id problem.

## Prerequisite

`backend/app/model_benchmarks/` has ~2,600 lines of uncommitted catalog,
validation and test changes (the December refresh). Part A builds on that
working copy: the restore step re-adds what it removed. The plan's first step
commits the refresh as it stands, stopping for the owner's approval before the
commit. Further catalog edits after that follow the archive rule.

## Part A — Archive

### Data

`types.py`:

- `ModelRecord.archived_at: date | None = None`
- `BenchmarkDefinition.archived_at: date | None = None`

A record is archived when the field is set; the date is when it left the
current lineup. Scores, sources, pricing and specs stay as recorded (pricing
reads as "as of its verified date").

`catalog.py` docstring: replace a model or benchmark by setting `archived_at`
on the old one and adding the new one; never delete a record.

### Validation (`validation.py`)

- Per-provider tier lineup (`_validate_model_roster`, every provider has every
  tier) counts **non-archived** models only.
- `archived_at` must not be before the model's `release_date` and not after
  `last_verified_at`.
- Everything else (unique ids, score references, ranges, sources, pricing)
  applies to archived records unchanged.

### Restore

**Baseline:** commit `e68ba9d` (today's `HEAD`). Name it explicitly in the
plan and tests — once the refresh is committed, `HEAD` no longer holds the old
records.

Re-add to the working-copy `catalog.py`, with `archived_at = 2026-12-05`, every
record present at `e68ba9d` but absent from the working copy, with its scores
and sources as at `e68ba9d`. Measured: **25 models** (e.g. `claude-opus-4-8`,
`llama-4-scout`, `gpt-5-6-sol`, `glm-5-1`, `kimi-k2-5`; 8 of them have scores,
the rest carry specs and pricing only), **3 benchmarks**, **31 scores**.

Benchmarks:

- `deep-swe-1-0`: restored as an archived benchmark.
- `deep-swe-1-1-openai-release-table` and `swe-bench-verified-anthropic-scaffold`:
  **treated as renames** (designer's call). The refresh folded these setup
  variants into the shared columns `deep-swe-1-1` and `swe-bench-verified`,
  with setup disclosed per score, and a working-copy test locks that in. Their
  4 scores (claude-haiku-4-5; gpt-5-6-luna, sol, terra) move to the shared
  columns; each gets setup details written from the old benchmark's
  `setup_variant` and standard conditions, so `test_every_score_discloses_its_setup`
  passes. No duplicate column headers in Older models.

Restored records keep their original `verified_at` dates. Archived records do
not raise the "Review needed" badge.

**What "never delete" covers** (designer's call): records disappearing. Edits
to a record that keeps its id — a tier move (`kimi-k2-6` Mid-range → Lite,
`minimax-m3` Frontier → Mid-range), new pricing or specs, a new source — are
updates; git keeps the earlier values. Versioned snapshots are out of scope.

The test that checks the restore lists the removed ids explicitly (not computed
from git), so it does not depend on repository state.

### API

No new endpoint. `GET /api/model-benchmarks` returns archived records with the
new field.

### Frontend (Public tab)

- Tier cards (Frontier, Mid-range, Lite) show **non-archived** models only.
- New card **Older models** below them: all archived models, regardless of
  tier, default order release date descending; each row also shows its tier
  and release date. Provider filter and search apply. Empty → hidden.
- Columns: a tier card shows non-archived benchmarks of the current track. The
  Older card shows every benchmark of the track (archived or not) that has at
  least one score among its models. An archived benchmark's header carries an
  "archived" marker.
- Specs & Pricing view: Older card lists archived models with the same
  columns.
- Sorting by a benchmark works inside each card, as today.

## Part B — Private tab

All backend code in `backend/app/model_benchmarks/` (it owns the benchmark
definitions the results point at).

### Data (`types.py`, using `CatalogRecord`)

- `RunConfiguration(id, model_id, label, precision, engine, harness, setup: tuple[SetupDetail, ...] = (), notes: str | None = None)`
  - `model_id`: a model in the public `CATALOG` (current or archived).
  - `label`: short display name, e.g. `"Q4_K_M · llama.cpp"`.
  - `precision`: free text — `"bf16"`, `"Q8_0"`, `"AWQ 4-bit"`, `"API"`.
  - `engine`: free text — `"vLLM 0.9"`, `"llama.cpp b5000"`, `"Provider API"`.
  - `harness`: free text — `"lm-eval-harness 0.4.9"`.
  - `setup`: anything else (hardware, context length, temperature…).
- `PrivateBenchmarkResult(configuration_id, benchmark_id, value, run_at: date, setup: tuple[SetupDetail, ...] = (), notes: str | None = None, artifact_url: HttpsUrl | None = None)`
  - `setup`: per-run details (shots, sample count, seed…).
  - `artifact_url`: optional link to raw logs or a results file.
- `PrivateBenchmarkCatalog(last_updated_at: date, configurations, results)`.

`private_catalog.py`: docstring with the steps (add a configuration if new, add
a result, bump `last_updated_at`; never delete — results of archived models stay
and show in Older models); builds `PRIVATE_CATALOG`; calls
`validate_private_catalog(PRIVATE_CATALOG, CATALOG)` at import. Ships with
empty `configurations` and `results`.

### Validation

`validate_private_catalog(private, public)` raises one `ValueError` listing
every violation:

- duplicate configuration ids;
- configuration `model_id` not in the public catalog;
- result with unknown configuration or benchmark;
- more than one result per (configuration, benchmark);
- value outside the benchmark's `[minimum, maximum]`;
- `run_at` after `last_updated_at`.

Empty configurations/results are valid. Because public records are never
deleted, a valid private catalog stays valid across public refreshes.

### API

`GET /api/model-benchmarks/private` in `routers/model_benchmarks.py`,
`response_model=PrivateBenchmarkCatalog`, same `get_current_user` dependency.

### Frontend

`app/w/[workspace]/model-benchmarks/page.tsx`: tab bar under the h1,
`Public | Private`, `role="tablist"`. Selected tab in the URL (`?tab=private`,
default Public) so reload and links keep it; a small client component handles
it. Eyebrow/subtitle follow the tab — Public: "Provider-reported evidence";
Private: "Owner-run evidence", "Your own runs of the same benchmarks, by
configuration."

`lib/model-benchmarks.ts`: payload types mirroring the backend; pure helpers
`publicScoreFor(scores, modelId, benchmarkId)` and
`scoreDelta(privateValue, publicValue, direction)` → `{delta, favorable}`
(`delta = private − public`, `favorable` respects `direction`). Also the
current/archived split helpers Part A needs.

`components/PrivateBenchmarkCatalog.tsx` (client):

- Fetches `/api/model-benchmarks` and `/api/model-benchmarks/private` in
  parallel; loading / error + Retry like `ModelBenchmarkCatalog`.
- View toggle `Text & Code | Multimodal` (no Specs view), same markup/CSS as
  the public view tabs. Provider filter and search as in Public.
- Two cards: **Current models** (configurations of non-archived models) and
  **Older models** (configurations of archived models, by model release date
  descending). Empty card hidden.
- Columns per card: benchmarks of the track with at least one private result
  in that card; archived benchmarks marked as in Part A.
- Rows: one per configuration, ordered by model display name then label
  (Older: release date first). Row header: model, provider, configuration
  label, precision.
- Cell: private value with the benchmark unit; second line
  `Public 71.2 (−0.4)` when a public score exists for that model and
  benchmark, else `Public —`. Delta coloured by `favorable`.
- Click a cell → details panel: configuration (all fields), result setup,
  notes, artifact link, and the public score's setup and source when present.
- Benchmark header info button reuses `BenchmarkInfoModal`.
- Empty state (no results at all, or none on this track): "No private results
  yet. Add them in `backend/app/model_benchmarks/private_catalog.py`."

CSS: reuse `.model-benchmark-*` matrix/table classes; add only the delta line,
tab bar and archived marker.

## Testing

Backend:
- `test_model_benchmark_validation.py`: tier lineup ignores archived models (a
  provider whose only Lite model is archived fails); `archived_at` bounds;
  valid private catalog passes; each private violation raises naming the
  record.
- `test_model_benchmark_catalog.py`: every id removed by the refresh (explicit
  list from `e68ba9d`) is present and archived, except the two renamed
  benchmarks, whose 4 scores sit on the shared columns; current lineup
  unchanged by the restore.
- `test_model_benchmarks_api.py`: archived field in the payload; `/private` is
  401 unauthenticated and 200 with the empty shipped catalog.

Frontend:
- Public: archived models absent from tier cards, present in Older models in
  release-date order; Older columns include archived benchmarks with scores;
  filters apply to Older.
- `tests/private-benchmark-catalog.test.tsx` with a fixture: row per
  configuration; value and delta; `Public —`; lower-is-better delta is
  favourable when smaller (fixture-only benchmark); Current/Older split; empty
  state; error + Retry; details panel.
- `scoreDelta` in `model-benchmark-utils.test.ts`.
- Page: default Public; `?tab=private` selects Private.

## Left to the builder

- Whether the Private details panel extends `ModelBenchmarkDetails` with a new
  `DetailSelection` kind or is a sibling component.
- Delta number formatting (follow the benchmark unit's decimals).
- Tab and archived-marker markup, within the accessibility contract above.
- How the restore is done mechanically (extracting records from `HEAD`).
