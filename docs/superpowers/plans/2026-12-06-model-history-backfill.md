# Model History Backfill Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Fill the Model Benchmarks Older models card with every model released since 2022-11-30 by the 10 approved providers plus Mistral and Cohere, and make the card readable at that size with year chips.

**Architecture:** Part 1 (Tasks 1–4) changes code only: validation rules for history-only providers, the 2022-11-30 floor and a current-model/archived-benchmark guard; a `history/` package merged into `CATALOG`; a nullable context window; year chips and year groups in the Older card. Part 2 (Tasks 5–16) adds data, one provider module per stage, each value read from a first-party source and re-checked by a fresh reviewer before the owner sees it.

**Tech Stack:** FastAPI + pydantic v2 frozen records, pytest; Next.js 16, React 19, TypeScript, vitest + Testing Library.

**Spec:** `docs/superpowers/specs/2026-12-06-model-history-backfill-design.md` (read it with this plan).

## Global Constraints

- Never delete a model, benchmark or score; replace by setting `archived_at`.
- Release floor: no model with `release_date` before `2022-11-30`.
- `HISTORY_ONLY_PROVIDER_IDS = frozenset({"mistral", "cohere"})`; every model of these providers is archived; they are exempt from the tier lineup check.
- No number from memory. Every score, price and spec is read from the cited page during the stage; a missing disclosure stays missing.
- Sources: first-party only — the provider's live page, its `https://web.archive.org/web/<timestamp>/<original>` snapshot, a provider-written technical report or arXiv paper, the provider's own Hugging Face or GitHub model card. Third-party leaderboards never count. `publisher` and `provider_id` stay the provider.
- Score depth: release post, model card, and main results tables of the technical report. Appendix tables and per-subject / per-language breakdowns are skipped. Safety and bias benchmarks (TruthfulQA, ToxiGen, BBQ, …) are excluded.
- One score per (model, benchmark): the provider's headline number from its main results table (first listed if several); other reported numbers go into the score's `setup` as text, e.g. `SetupDetail(label="Also reported", value="83.7 (5-shot)")`.
- Score placement: on the record the table names; a family table naming no snapshot goes on the launch snapshot, never copied onto other snapshots.
- One record per distinct model: aliases pointing at a dated snapshot, `-latest` ids and quantized/reformatted weights repos are not records; publicly released `-preview` / `-exp` ids are.
- Excluded models: embedding, reranking, moderation/guard classifiers, image/audio/video-only generators, speech-to-text-only models.
- `tier`: the tier at release, relative to the provider's lineup then; `tier_reason` says "at release".
- `archived_at` of a history record = its stage's `STAGE_DATE`.
- Pricing: launch price from the archived pricing page closest after release (`reported`), later changes in `note`; no snapshot → `not_reported` with the announcement as `pricing.source`; weights-only → `not_applicable`; per-character prices → `not_reported`, per-character price quoted in `note`, archived pricing page as `pricing.source`, no token conversion.
- Current lineup off limits: no legacy-benchmark scores on non-archived models. The 25 Part A archived models do get legacy scores in their provider's stage.
- Legacy benchmarks are archived definitions, added only when a history score uses them; `official_source` is the benchmark's paper or official page with `provider_id=None`.
- Commits: ask the owner before every commit. Message trailer, last line, exactly: `Authored-By: EaV Solution <eav782021@gmail.com>` (no Claude co-author line). Stage only the files the task names.
- Backend test command: `docker compose run --rm --no-deps -e TEST_DATABASE_URL=postgresql+psycopg://postgres:postgres@postgres:5432/evalhub_test api python -m pytest <path> -q`
- Frontend test command: `docker compose run --rm --no-deps web npm test -- <path>`

## Review Focus

1. Release year read from the date string, not a `Date`: `"2023-12-31"` must group under 2023 in every timezone. Test in Task 4 (`releaseYear`).
2. Sorting by a benchmark in **All** keeps year groups in year order and sorts rows inside each group. Test in Task 4.
3. Model details panel for a model without a context window shows "—", not "null tokens" or a crash. Test in Task 3.
4. Provider filter set to a history-only provider (Mistral): every tier card shows its existing empty state, the Older card shows that provider's models. Test in Task 4.
5. Specs & Pricing view gets the same chips and groups, and a null context window there reads "—". Tests in Tasks 3 and 4.

---

## Part 1 — Code

### Task 1: Validation rules and nullable context window (backend)

**Files:**
- Modify: `backend/app/model_benchmarks/types.py` (`ModelRecord.context_window_tokens`)
- Modify: `backend/app/model_benchmarks/validation.py`
- Modify: `backend/tests/model_benchmark_fixtures.py`
- Test: `backend/tests/test_model_benchmark_validation.py`, `backend/tests/test_model_benchmark_types.py`

**Interfaces:**
- Produces: `validation.HISTORY_ONLY_PROVIDER_IDS: frozenset[str]`, `validation.HISTORY_START: date = date(2022, 11, 30)`; `ModelRecord.context_window_tokens: int | None = Field(gt=0)` (still required, so every record states it; `None` explicitly means undisclosed); fixture `HISTORY_ONLY_IDS = ("mistral", "cohere")` and `make_valid_catalog()` now includes those two providers with no models.

- [ ] **Step 1: Write the failing tests** in `test_model_benchmark_validation.py`:

```python
def test_accepts_the_valid_synthetic_catalog():  # replace existing assertion
    catalog = make_valid_catalog()
    validate_catalog(catalog)
    assert {p.id for p in catalog.providers} == APPROVED_PROVIDER_IDS | HISTORY_ONLY_PROVIDER_IDS

def test_history_only_provider_with_only_archived_models_skips_tier_lineup():
    # one archived frontier model for "mistral", no other tiers -> valid
def test_history_only_provider_model_must_be_archived():
    # same model with archived_at=None
    with pytest.raises(ValueError, match="history-only provider 'mistral' model 'mistral-7b' must be archived"):
        validate_catalog(catalog)

def test_rejects_release_before_chatgpt_launch():
    # first model release_date=date(2022, 11, 29)
    with pytest.raises(ValueError, match="released before 2022-11-30"):
        validate_catalog(catalog)

def test_accepts_release_on_chatgpt_launch_day():  # date(2022, 11, 30) passes

def test_rejects_current_model_score_on_archived_benchmark():
    # archive the synthetic benchmark (archived_at=CATALOG_DATE); models stay current
    with pytest.raises(ValueError, match="current model 'openai-frontier' has a score on archived benchmark 'synthetic-reasoning'"):
        validate_catalog(catalog)

def test_accepts_archived_model_score_on_archived_benchmark():
```

In `test_model_benchmark_types.py`: `context_window_tokens=None` builds; `context_window_tokens=0` raises `ValidationError`.

- [ ] **Step 2: Run** `…pytest tests/test_model_benchmark_validation.py tests/test_model_benchmark_types.py -q` — Expected: new tests FAIL (`ImportError: HISTORY_ONLY_PROVIDER_IDS`).

- [ ] **Step 3: Implement.** In `validation.py`: add the two constants; `_validate_provider_roster` compares against `APPROVED_PROVIDER_IDS | HISTORY_ONLY_PROVIDER_IDS` (keep the "approved provider IDs" wording so `test_rejects_wrong_provider_set` still matches); in `_validate_model_roster` add the floor check (`f"model {model.id!r} released before {HISTORY_START.isoformat()}"`) and the history-only archived check (`f"history-only provider {model.provider_id!r} model {model.id!r} must be archived"`), and run the tier lineup loop over `sorted(APPROVED_PROVIDER_IDS)` only; in `_validate_scores` add `f"current model {model.id!r} has a score on archived benchmark {benchmark.id!r}"` when `model.archived_at is None and benchmark.archived_at is not None`. In `types.py` change the field type. In the fixture, add `HISTORY_ONLY_IDS` and append their `ProviderRecord`s to `providers`.

- [ ] **Step 4: Run** the full backend suite — Expected: all PASS, including the shipped catalog (the guard holds today: only `grok-4-5`, archived, scores on archived `deep-swe-1-0`).

- [ ] **Step 5: Ask the owner, then commit** `feat(model-benchmarks): validate history-only providers, release floor and archived-benchmark scores`.

### Task 2: History package, shared builders, Mistral and Cohere providers

**Files:**
- Create: `backend/app/model_benchmarks/builders.py`
- Create: `backend/app/model_benchmarks/history/__init__.py`
- Modify: `backend/app/model_benchmarks/catalog.py` (helpers at lines ~47–300, `CATALOG` at the end, docstring)
- Test: `backend/tests/test_model_benchmark_catalog.py` (`test_shipped_catalog_has_exact_approved_roster`), `backend/tests/test_model_benchmarks_api.py`

**Interfaces:**
- Consumes: Task 1's `HISTORY_ONLY_PROVIDER_IDS`.
- Produces:
  - `builders.source(title: str, publisher: str, provider_id: str | None, url: str, published_at: date | None, *, verified_at: date) -> SourceReference`
  - `builders.reported_pricing(...)`, `builders.not_reported_pricing(source, note)`, `builders.not_applicable_pricing(source, note)`, `builders.reported_pricing_bands(source, bands)`, `builders.reported_band(...)` — the current `catalog.py` helpers moved verbatim, public names.
  - `history.PROVIDERS: tuple[ProviderRecord, ...]` = Mistral (`id="mistral"`, `display_name="Mistral AI"`, `website="https://mistral.ai"`) and Cohere (`id="cohere"`, `display_name="Cohere"`, `website="https://cohere.com"`).
  - `history.MODELS`, `history.BENCHMARKS`, `history.SCORES` (empty tuples now), `history.STAGE_DATES: tuple[date, ...]` (empty now).
  - Provider stage module contract (Tasks 5–16): `STAGE_DATE: date`, `MODELS: tuple[ModelRecord, ...]`, `SCORES: tuple[BenchmarkScore, ...]`; legacy benchmarks in `history/benchmarks.py` as `BENCHMARKS: tuple[BenchmarkDefinition, ...]`.

- [ ] **Step 1: Update tests:** roster test asserts `== APPROVED_PROVIDER_IDS | HISTORY_ONLY_PROVIDER_IDS`; API test asserts `len(payload["providers"]) == 12` and `len(payload["models"]) == len(CATALOG.models)` (replacing `33 + 25`, which every data stage would break).
- [ ] **Step 2: Run** both files — Expected: FAIL (10 providers).
- [ ] **Step 3: Implement.** Move helpers to `builders.py`; in `catalog.py` import them under their old private names (`from app.model_benchmarks.builders import reported_pricing as _reported_pricing`, …) and keep `_source` as a thin wrapper defaulting `verified_at=PRIOR_VERIFIED_AT`, so the 4,000 lines below stay untouched. `CATALOG` concatenates `PROVIDERS + history.PROVIDERS`, `MODELS + history.MODELS`, `BENCHMARKS + history.BENCHMARKS`, `SCORES + history.SCORES`; `last_verified_at = max((LAST_VERIFIED_AT, *history.STAGE_DATES))` and `catalog_version` = that date's ISO string (current records keep their own `verified_at`). Docstring: history records live in `history/<provider>.py`, one module per stage.
- [ ] **Step 4: Run** the full backend suite — Expected: all PASS.
- [ ] **Step 5: Ask the owner, then commit** `feat(model-benchmarks): add history package and Mistral and Cohere providers`.

### Task 3: Nullable context window (frontend)

**Files:**
- Modify: `frontend/lib/model-benchmarks.ts:67`, `frontend/components/ModelBenchmarkMatrix.tsx:168`, `frontend/components/ModelBenchmarkDetails.tsx:127`
- Test: `frontend/tests/model-benchmark-utils.test.ts`, `frontend/tests/model-benchmark-matrix.test.tsx`, `frontend/tests/model-benchmark-catalog.test.tsx`

**Interfaces:**
- Produces: `ModelRecord.context_window_tokens: number | null`; `formatContextWindow(tokens: number | null): string` in `lib/model-benchmarks.ts`.

- [ ] **Step 1: Write the failing tests:** `formatContextWindow(null) === "—"`, `formatContextWindow(128000) === "128,000 tokens"`; Specs view row of a model with `context_window_tokens: null` shows "—"; opening that model's details shows `Context window` = "—" (Review Focus 3, 5).
- [ ] **Step 2: Run** the three files — Expected: FAIL.
- [ ] **Step 3: Implement** the type change and `formatContextWindow`; use it at both render sites.
- [ ] **Step 4: Run** `npm test` (all) and `npx tsc --noEmit` in the web container — Expected: PASS.
- [ ] **Step 5: Ask the owner, then commit** `feat(model-benchmarks): show undisclosed context windows as a dash`.

### Task 4: Year chips and year groups in the Older card

**Files:**
- Modify: `frontend/lib/model-benchmarks.ts`, `frontend/components/ModelBenchmarkCatalog.tsx` (Older section, lines ~136–235), `frontend/app/globals.css`
- Modify: `frontend/tests/model-benchmark-fixture.ts` (add `historyCatalog`)
- Test: `frontend/tests/model-benchmark-utils.test.ts`, `frontend/tests/model-benchmark-catalog.test.tsx`

**Interfaces:**
- Consumes: `benchmarksWithResults`, `sortByReleaseDateDesc`, `filterModels` (existing).
- Produces in `lib/model-benchmarks.ts`:
  - `releaseYear(model: ModelRecord): string` — `release_date.slice(0, 4)`.
  - `groupByReleaseYear(models: ModelRecord[]): Array<{year: string; models: ModelRecord[]}>` — years newest first, input order kept inside each group.
  - `pickReleaseYear(selected: string, years: string[]): string` — returns `"all"` if `selected === "all"`, `selected` if in `years`, else `years[0]`.

Behaviour (copy fixed):
- Above the Older table: `<div role="group" aria-label="Release year">` of buttons with `aria-pressed`, one per year in `groupByReleaseYear(models.older)`, labelled `"2023 (2)"`, then `"All (3)"`. Selection state lives in the component, default `""` (resolves to newest).
- Groups rendered: the picked year, or every year for All. Each group: `<h3>` `"2023 · 2 models"` (`"1 model"` singular) and its own `ModelBenchmarkMatrix` whose `benchmarks` are `benchmarksWithResults(…, ids of that group's models, view)`; Specs view passes `[]` as today.
- `models.older` is already filtered and sorted, so groups inherit provider/search filters and sort-within-group.
- CSS: reuse `.model-benchmark-view-tabs` button styles for the chips (add the class or share the selector); no new colours.

- [ ] **Step 1: Write the failing tests.** Fixture `historyCatalog` = `archivedCatalog` plus a `mistral` provider and archived models `GPT 2023 A` (`2023-03-14`, scored on `old-bench`), `Mistral 2023` (`provider_id: "mistral"`, `2023-09-27`, `mmlu-pro` = 60) and `GPT 2024` (`2024-12-31`); `archivedAt` stays `"2026-12-01"`.
  - utils: `releaseYear({…release_date: "2023-12-31"}) === "2023"`; `groupByReleaseYear` order and in-group order; `pickReleaseYear("2019", ["2025","2023"]) === "2025"`, `pickReleaseYear("all", …) === "all"` (Review Focus 1).
  - catalog: chip names in order `["2025 (2)", "2024 (1)", "2023 (2)", "All (5)"]`, `2025 (2)` pressed by default, only 2025 rows shown;
  - click `2023 (2)`: rows `GPT 2023 A`, `Mistral 2023`; `Sort by Old Bench` present; heading `2023 · 2 models`;
  - click `All (5)`: headings `2025 · 2 models`, `2024 · 1 model`, `2023 · 2 models` in that order; sort by MMLU-Pro keeps group order and sorts within each — 2025: `GPT Old Frontier`, `GPT Old Lite`; 2023: `Mistral 2023`, then unscored `GPT 2023 A` (Review Focus 2);
  - select `2024`, then search `GPT 2023` → falls back to `2023 (1)` pressed;
  - provider filter `Mistral AI`: each tier card shows its empty state, Older shows `Mistral 2023` (Review Focus 4);
  - Specs & Pricing view: same chip group present (Review Focus 5);
  - existing Older-card tests still pass unchanged (their two models share 2025).
- [ ] **Step 2: Run** the two files — Expected: new tests FAIL.
- [ ] **Step 3: Implement** the helpers and the Older section as specified.
- [ ] **Step 4: Run** `npm test` and `npx tsc --noEmit` — Expected: PASS.
- [ ] **Step 5: Ask the owner, then commit** `feat(model-benchmarks): group older models by release year`.

---

## Part 2 — Data stages

### Stage procedure (every task in Part 2 follows it)

**Files per stage:**
- Create: `backend/app/model_benchmarks/history/<provider>.py`
- Modify: `backend/app/model_benchmarks/history/__init__.py` (append the module's `MODELS`, `SCORES`, `STAGE_DATE`)
- Modify: `backend/app/model_benchmarks/history/benchmarks.py` (create on first stage) when the stage needs legacy benchmarks
- Test: `backend/tests/test_model_history_catalog.py` (create on first stage)

- [ ] **Step 1: Release list.** List every release of the provider from 2022-11-30 up to the stage date that is not already in `CATALOG`, applying Global Constraints (inclusion, one record per model, exclusions). For each: id, display name, API id or weights repo, release date and the source URLs for specs, pricing and scores. Use the provider's live pages, else `web.archive.org` snapshots. Keep this list as working notes outside the repo; it is not committed.
- [ ] **Step 2: Pin ids.** Add the stage's ids to `HISTORY_MODEL_IDS: dict[str, tuple[str, ...]]` in `test_model_history_catalog.py`, keyed by provider id, and the parametrized test:

```python
@pytest.mark.parametrize(("provider_id", "model_ids"), HISTORY_MODEL_IDS.items())
def test_history_stage_models_are_present_and_archived(provider_id, model_ids):
    models = {m.id: m for m in CATALOG.models}
    for model_id in model_ids:
        assert models[model_id].provider_id == provider_id
        assert models[model_id].archived_at is not None
```

Run it — Expected: FAIL (`KeyError`).
- [ ] **Step 3: Enter records.** Write `ModelRecord`s, any legacy `BenchmarkDefinition`s (`archived_at=STAGE_DATE`, full `info`), and `BenchmarkScore`s, reading every value from its cited page while entering it. Scores for the provider's Part A archived models (in `catalog.py`) go in this module's `SCORES`. Use `builders.*` helpers; record shape helpers inside the module are the builder's call.
  Update `test_catalog_reflects_the_december_2026_audit` (`backend/tests/test_model_benchmark_catalog.py:243-244`) to the new `catalog_version` / `last_verified_at` (the stage date).
- [ ] **Step 4: Run** the full backend suite — Expected: PASS (validation at import covers ids, ranges, source provider match, pricing rules, release floor, archived guard).
- [ ] **Step 5: Verification pass.** Dispatch a fresh general-purpose agent with: "Open every source URL in `backend/app/model_benchmarks/history/<provider>.py` (and its entries in `history/benchmarks.py`). For each model, score, price and spec, check the value, model id, date and setup against the page. Check the Global Constraints of `docs/superpowers/plans/2026-12-06-model-history-backfill.md` (sources, depth, headline number, placement, pricing). Report every mismatch with record, field, recorded value, page value and URL. Do not edit." Fix every confirmed mismatch, rerun Step 4.
- [ ] **Step 6: Owner review.** Show the owner: model count, score count, new legacy benchmarks, `not_reported` prices, any release left out and why, and the verification report. Start the frontend to let the owner look at the stage's year in the Older card.
- [ ] **Step 7: Ask the owner, then commit** `feat(model-benchmarks): add <Provider> model history` with only the stage's files.

### Tasks 5–16: one stage each, in this order

Candidate lines below are starting points to verify, not facts; Step 1 decides the list.

- **Task 5 — OpenAI** (`history/openai.py`): GPT-3.5 Turbo and GPT-4 snapshots, GPT-4 Turbo / Vision previews, GPT-4o and mini snapshots, o-series, GPT-4.1, GPT-4.5, gpt-oss, later releases absent from the catalog. Creates `history/benchmarks.py` and `test_model_history_catalog.py`. May split by year.
- **Task 6 — Anthropic** (`history/anthropic.py`): Claude 1 / Instant, Claude 2 / 2.1, Claude 3, 3.5, 3.7 and later releases absent from the catalog; legacy scores for Anthropic's Part A archived models.
- **Task 7 — Google** (`history/google.py`): PaLM 2 API models, Gemini 1.0 / 1.5 / 2.0 / 2.5 and experimental ids, Gemma families (open weights). Per-character prices apply to PaLM 2 and Gemini 1.0/1.5. May split by year.
- **Task 8 — Meta** (`history/meta.py`): LLaMA 1 (`open_weight`, research-only on-request licence stated in `tier_reason`), Llama 2, Code Llama, Llama 3.x; base and chat/instruct separately; no Llama Guard.
- **Task 9 — Mistral** (`history/mistral.py`): open and API lines, every model archived (history-only).
- **Task 10 — Cohere** (`history/cohere.py`): Command line, Command R / R+, Aya from Cohere For AI / Cohere Labs; every model archived (history-only).
- **Task 11 — Alibaba** (`history/alibaba.py`): Qwen through Qwen3 sizes, Coder, Math and VL lines; non-USD prices follow existing exchange-rate rules with a rate dated at launch. May split by generation.
- **Task 12 — DeepSeek** (`history/deepseek.py`).
- **Task 13 — xAI** (`history/xai.py`): Grok-1 open weights onward.
- **Task 14 — Z.ai** (`history/zai.py`): THUDM releases (ChatGLM-6B, ChatGLM2/3, GLM-4-9B; repos now under `zai-org`) count as first-party.
- **Task 15 — Moonshot** (`history/moonshot.py`).
- **Task 16 — MiniMax** (`history/minimax.py`).

After Task 16: run the full backend and frontend suites; tell the owner the totals and that Part C is complete.
