# Model Benchmarks Archive and Private Tab Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Never delete model-benchmark records (archive them into an Older models card, restoring what the December refresh removed) and add a Private tab for owner-run results by run configuration, compared against public scores.

**Architecture:** Both catalogs stay static, validated-at-import Python modules in `backend/app/model_benchmarks/`. Archiving is an `archived_at` date on models and benchmarks; the frontend splits current vs archived per card. Private results live in `private_catalog.py`, served by a second endpoint, rendered by a new `PrivateBenchmarkCatalog` component under a page-level Public/Private tab bar.

**Tech Stack:** FastAPI + pydantic v2 (frozen records), pytest; Next.js 16 app router, React 19, TypeScript, vitest + Testing Library.

**Spec:** `docs/superpowers/specs/2026-12-05-private-model-benchmarks-design.md`

## Global Constraints

- **Every commit stops for the owner's explicit approval first.** Never `git commit` without it.
- Every commit message ends with exactly `Authored-By: EaV Solution <eav782021@gmail.com>` (no Claude Co-Authored-By line).
- Restore baseline is commit `e68ba9d`, named explicitly; never "HEAD".
- `archived_at` for every restored record: `date(2026, 12, 5)`.
- Restored records keep their original `verified_at` dates.
- Never delete a model, benchmark or score; replace by setting `archived_at`.
- Tab names `Public` / `Private`; URL `?tab=private`, anything else = Public.
- Private eyebrow "Owner-run evidence", subtitle "Your own runs of the same benchmarks, by configuration."; Public keeps "Provider-reported evidence" and its current subtitle.
- Private empty state text: "No private results yet. Add them in `backend/app/model_benchmarks/private_catalog.py`."
- Card title for archived: "Older models" (Public) / "Older models" and "Current models" (Private).
- `private_catalog.py` ships with empty `configurations` and `results` — no fabricated data.
- Backend test command: `docker compose run --rm --no-deps -e TEST_DATABASE_URL=postgresql+psycopg://postgres:postgres@postgres:5432/evalhub_test api python -m pytest <path> -q`
- Frontend test command: `docker compose run --rm --no-deps web npm test -- <path>`

## Review Focus

1. A private configuration of an **archived** model: lands in the Private Older card and still shows its public delta (public scores of archived models exist). Test in Task 6.
2. A private result on an **archived benchmark** for a **current** model: the column appears in the Current card with the archived marker. Test in Task 6.
3. A provider filter or search that matches no archived model: the Older card disappears (no empty-state text), while tier cards keep their "No … models match" message. Test in Task 5.
4. Sorting by a benchmark while the Older card is shown: sort applies inside each card; Older falls back to release-date-descending when unsorted. Test in Task 5.
5. Zero delta (`private == public`): neutral, neither favourable nor unfavourable colouring. Test in Task 6.

---

### Task 0: Commit the pending December refresh

**Files:** the 5 modified files already in the working tree (`backend/app/model_benchmarks/catalog.py`, `validation.py`, `backend/tests/test_model_benchmark_catalog.py`, `test_model_benchmark_validation.py`, `test_model_benchmarks_api.py`).

- [ ] **Step 1: Run the model-benchmark backend tests on the working copy**

Run the backend test command with `tests/test_model_benchmark_catalog.py tests/test_model_benchmark_validation.py tests/test_model_benchmarks_api.py`.
Expected: all pass. If not, stop and report to the owner — do not fix the refresh inside this plan.

- [ ] **Step 2: Ask the owner for approval, then commit only those 5 files**

```bash
git add backend/app/model_benchmarks/catalog.py backend/app/model_benchmarks/validation.py backend/tests/test_model_benchmark_catalog.py backend/tests/test_model_benchmark_validation.py backend/tests/test_model_benchmarks_api.py
git commit -m "feat(model-benchmarks): December 2026 catalog refresh" -m "Authored-By: EaV Solution <eav782021@gmail.com>"
```

---

### Task 1: `archived_at` field and archive-aware validation

**Files:**
- Modify: `backend/app/model_benchmarks/types.py` (`ModelRecord`, `BenchmarkDefinition`)
- Modify: `backend/app/model_benchmarks/validation.py` (`_validate_model_roster`, new archive check)
- Modify: `backend/app/model_benchmarks/catalog.py` (module docstring only)
- Test: `backend/tests/test_model_benchmark_validation.py`

**Interfaces:**
- Produces: `ModelRecord.archived_at: date | None = None`, `BenchmarkDefinition.archived_at: date | None = None`.

- [ ] **Step 1: Write the failing tests** (use `make_valid_catalog()` and `_replace_model` from the existing file)

```python
def test_archived_model_does_not_count_toward_the_tier_lineup():
    catalog = make_valid_catalog()
    lite = next(m for m in catalog.models if m.id == "openai-lite")
    archived = lite.model_copy(update={"archived_at": CATALOG_DATE})
    invalid = _replace_model(catalog, catalog.models.index(lite), archived)
    with pytest.raises(ValueError, match="at least one model in every tier"):
        validate_catalog(invalid)

def test_archived_model_alongside_a_current_one_is_valid():
    # append a copy of openai-lite with id "openai-lite-old", archived_at=CATALOG_DATE
    validate_catalog(catalog_with_extra_archived_model)

def test_rejects_archived_before_release():
    # archived_at = release_date - 1 day -> ValueError match "archived before its release date"

def test_rejects_archived_after_catalog_verification():
    # archived_at = last_verified_at + 1 day -> ValueError match "archived after catalog verification date"

def test_archived_on_release_day_is_valid(): ...
```

Import `CATALOG_DATE` from `model_benchmark_fixtures`.

- [ ] **Step 2: Run them — expect FAIL** (`archived_at` is an unknown field under `extra="forbid"`).

- [ ] **Step 3: Implement**
  - Add the two fields.
  - `_validate_model_roster`: tier set per provider computed over `model.archived_at is None` only.
  - New checks inside `_validate_model_roster`: `archived_at < release_date` → `f"model {id!r} archived before its release date"`; `archived_at > catalog.last_verified_at` → `f"model {id!r} archived after catalog verification date"`. Same upper-bound rule for benchmarks in `_validate_benchmarks` (`f"benchmark {id!r} archived after catalog verification date"`).
  - `catalog.py` docstring: add a paragraph — "To replace a model or benchmark, set `archived_at` on the old record and add the new one. Never delete a record: archived records feed the Older models card."

- [ ] **Step 4: Run the validation, catalog and API test files — expect PASS.**

- [ ] **Step 5: Ask approval, commit** `feat(model-benchmarks): archive models and benchmarks instead of deleting`

---

### Task 2: Restore records removed by the refresh

**Files:**
- Modify: `backend/app/model_benchmarks/catalog.py`
- Test: `backend/tests/test_model_benchmark_catalog.py`, `backend/tests/test_model_benchmarks_api.py`

**Interfaces:**
- Consumes: `archived_at` from Task 1.

Source of truth: `git show e68ba9d:backend/app/model_benchmarks/catalog.py`. Copy the removed records (and any source constants they need) into the current file; do not alter their values except as listed below.

Removed model ids (25): `claude-haiku-4-5 claude-opus-4-8 claude-sonnet-5 deepseek-v4-flash gemini-3-1-flash-lite gemini-3-1-pro gemini-3-5-flash glm-4-5-air glm-5-1 glm-5-2 gpt-5-6-luna gpt-5-6-sol gpt-5-6-terra grok-4-3 grok-4-5 kimi-k2-5 kimi-k2-7-code llama-3-2-3b-instruct llama-4-maverick llama-4-scout minimax-m2-5 minimax-m2-7 qwen3-6-flash qwen3-6-plus qwen3-7-max`.
Removed benchmarks (3): `deep-swe-1-0` (restore, archived), `deep-swe-1-1-openai-release-table` and `swe-bench-verified-anthropic-scaffold` (renames — do **not** restore).

Before editing, confirm these lists by loading both catalogs (e.g. `git show e68ba9d:… > /tmp/old_catalog.py` inside the container and diffing `{m.id for m in CATALOG.models}`); if they differ, stop and report.

- [ ] **Step 1: Write the failing tests**

```python
RESTORED_MODEL_IDS = frozenset({...the 25 ids above...})
RENAMED = {"deep-swe-1-1-openai-release-table": "deep-swe-1-1",
           "swe-bench-verified-anthropic-scaffold": "swe-bench-verified"}

def test_refresh_removals_are_restored_as_archived():
    models = {m.id: m for m in CATALOG.models}
    assert RESTORED_MODEL_IDS <= models.keys()
    assert all(models[i].archived_at == date(2026, 12, 5) for i in RESTORED_MODEL_IDS)
    deep_swe_1_0 = next(b for b in CATALOG.benchmarks if b.id == "deep-swe-1-0")
    assert deep_swe_1_0.archived_at == date(2026, 12, 5)
    assert not {b.id for b in CATALOG.benchmarks} & RENAMED.keys()

def test_renamed_variant_scores_moved_to_shared_columns():
    scores = {(s.model_id, s.benchmark_id): s for s in CATALOG.scores}
    assert scores[("claude-haiku-4-5", "swe-bench-verified")].value == 73.3
    assert scores[("gpt-5-6-luna", "deep-swe-1-1")].value == 67.2
    assert scores[("gpt-5-6-sol", "deep-swe-1-1")].value == 72.7
    assert scores[("gpt-5-6-terra", "deep-swe-1-1")].value == 69.6
    # each has non-empty setup (covered by test_every_score_discloses_its_setup)

def test_current_lineup_is_unchanged_by_the_restore():
    current = {m.id for m in CATALOG.models if m.archived_at is None}
    assert current == CURRENT_MODEL_IDS  # the 33 ids of the Task 0 commit, listed literally
```

Verify the haiku 73.3 / swe-bench-verified pairing against `e68ba9d` before relying on it; fix the test value if the old file says otherwise.
Update existing tests that assert exact rosters or counts so they assert on **non-archived** models (e.g. `test_shipped_catalog_has_exact_approved_roster`, `test_catalog_reflects_the_december_2026_audit`); `test_model_benchmarks_api.py` model count becomes `33 + 25 = 58`.

- [ ] **Step 2: Run — expect FAIL.**

- [ ] **Step 3: Restore**
  - Each restored model and `deep-swe-1-0`: `archived_at=date(2026, 12, 5)`; original `verified_at` kept.
  - The 4 renamed-variant scores: `benchmark_id` → shared column; `setup` written from the old benchmark's `setup_variant` and standard conditions (one `SetupDetail` per fact, matching the style of existing shared-column scores).
  - Any restored score with empty `setup`: fill it the same way.

- [ ] **Step 4: Run all model-benchmark backend tests — expect PASS** (the catalog validates at import, so the API starting is itself a check).

- [ ] **Step 5: Ask approval, commit** `feat(model-benchmarks): restore models removed by the December refresh as archived`

---

### Task 3: Private catalog backend

**Files:**
- Modify: `backend/app/model_benchmarks/types.py`
- Create: `backend/app/model_benchmarks/private_catalog.py`
- Modify: `backend/app/model_benchmarks/validation.py`
- Modify: `backend/app/routers/model_benchmarks.py`
- Test: `backend/tests/test_model_benchmark_validation.py`, `backend/tests/test_model_benchmarks_api.py`

**Interfaces:**
- Produces (types, all `CatalogRecord`):
  - `RunConfiguration(id: str, model_id: str, label: str, precision: str, engine: str, harness: str, setup: tuple[SetupDetail, ...] = (), notes: str | None = None)` — strings `min_length=1`.
  - `PrivateBenchmarkResult(configuration_id: str, benchmark_id: str, value: float, run_at: date, setup: tuple[SetupDetail, ...] = (), notes: str | None = None, artifact_url: HttpsUrl | None = None)`
  - `PrivateBenchmarkCatalog(last_updated_at: date, configurations: tuple[RunConfiguration, ...], results: tuple[PrivateBenchmarkResult, ...])`
  - `validate_private_catalog(private: PrivateBenchmarkCatalog, public: ModelBenchmarkCatalog) -> None`
  - `PRIVATE_CATALOG` in `private_catalog.py`
  - `GET /api/model-benchmarks/private` → `PrivateBenchmarkCatalog` JSON (`last_updated_at`, `configurations`, `results`).

- [ ] **Step 1: Write the failing tests** — build a private catalog against `make_valid_catalog()` (one configuration on its first model, one result on its first benchmark).

```python
def test_accepts_valid_private_catalog(): validate_private_catalog(private, public)
def test_accepts_empty_private_catalog(): ...
def test_accepts_configuration_of_archived_model(): ...

@pytest.mark.parametrize(("name", "mutate", "message"), [
    ("duplicate config", ..., "duplicate run configuration ID"),
    ("unknown model", ..., "references unknown model"),
    ("unknown configuration", ..., "references unknown run configuration"),
    ("unknown benchmark", ..., "references unknown benchmark"),
    ("duplicate result", ..., "more than one result"),
    ("out of range", ..., "outside benchmark range"),
    ("run after update", ..., "run after private catalog update date"),
])
def test_rejects_invalid_private_catalog(name, mutate, message): ...

def test_reports_every_violation_at_once():
    # two violations -> one ValueError whose message contains both
```

API:

```python
def test_private_benchmarks_requires_login(client):
    assert client.get("/api/model-benchmarks/private").status_code == 401

def test_private_benchmarks_returns_shipped_catalog(client, auth_headers):
    payload = client.get("/api/model-benchmarks/private", headers=auth_headers).json()
    assert payload["configurations"] == [] and payload["results"] == []
    assert payload["last_updated_at"]
```

- [ ] **Step 2: Run — expect FAIL.**

- [ ] **Step 3: Implement**
  - `validate_private_catalog` collects messages into a list and raises one `ValueError("\n".join(messages))` if any — unlike `validate_catalog`, which raises on the first.
  - Every message names the record: configuration id, or `configuration_id`/`benchmark_id` pair.
  - `private_catalog.py`: docstring with the steps — add a configuration if new; add a result; bump `last_updated_at`; never delete (results of archived models stay and show under Older models). `PRIVATE_CATALOG = PrivateBenchmarkCatalog(last_updated_at=date(2026, 12, 5), configurations=(), results=())`; `validate_private_catalog(PRIVATE_CATALOG, CATALOG)` at import.
  - Router: add `@router.get("/private", response_model=PrivateBenchmarkCatalog)` returning `PRIVATE_CATALOG`.

- [ ] **Step 4: Run — expect PASS.**

- [ ] **Step 5: Ask approval, commit** `feat(model-benchmarks): add private owner-run benchmark catalog API`

---

### Task 4: Frontend shared types and helpers

**Files:**
- Modify: `frontend/lib/model-benchmarks.ts`
- Modify: `frontend/tests/model-benchmark-fixture.ts` (add `archived_at: null` to existing records; add one archived model with scores and one archived benchmark)
- Test: `frontend/tests/model-benchmark-utils.test.ts`

**Interfaces:**
- Produces:
  - `ModelRecord.archived_at: string | null`, `BenchmarkDefinition.archived_at: string | null`
  - `RunConfiguration`, `PrivateBenchmarkResult`, `PrivateBenchmarkCatalogPayload` mirroring Task 3 (`notes`, `artifact_url` as `string | null`).
  - `isArchived(record: {archived_at: string | null}): boolean`
  - `sortByReleaseDateDesc(models: ModelRecord[]): ModelRecord[]` (display-name tiebreak)
  - `benchmarksWithResults(benchmarks: BenchmarkDefinition[], pairs: Array<{modelId: string; benchmarkId: string}>, modelIds: Set<string>, track: BenchmarkTrack): BenchmarkDefinition[]` — benchmarks of `track` that have ≥1 pair whose `modelId` is in `modelIds`; catalog order kept.
  - `publicScoreFor(scores: BenchmarkScore[], modelId: string, benchmarkId: string): BenchmarkScore | undefined`
  - `scoreDelta(privateValue: number, publicValue: number, direction: ScoreDirection): {delta: number; favorable: boolean | null}` — `delta = private − public`; `favorable` null when `delta === 0`.

- [ ] **Step 1: Write the failing tests**

```ts
expect(scoreDelta(70, 71.2, "higher_is_better")).toEqual({delta: expect.closeTo(-1.2), favorable: false});
expect(scoreDelta(3, 5, "lower_is_better").favorable).toBe(true);
expect(scoreDelta(5, 5, "higher_is_better").favorable).toBeNull();
expect(sortByReleaseDateDesc([older, newer]).map(m => m.id)).toEqual([newer.id, older.id]);
expect(benchmarksWithResults(benchmarks, pairs, new Set(["m1"]), "text_code").map(b => b.id)).toEqual([...]);
expect(publicScoreFor(scores, "m1", "missing")).toBeUndefined();
```

- [ ] **Step 2: Run — FAIL. Step 3: Implement. Step 4: Run whole frontend suite — PASS** (fixture change must not break existing tests).

- [ ] **Step 5: Ask approval, commit** `feat(model-benchmarks): frontend archive and private catalog helpers`

---

### Task 5: Public tab — Older models card

**Files:**
- Modify: `frontend/components/ModelBenchmarkCatalog.tsx`
- Modify: `frontend/components/ModelBenchmarkMatrix.tsx` (archived marker in benchmark header; release date in row header when `model.archived_at`)
- Modify: `frontend/components/ModelBenchmarkDetails.tsx` (no "Review needed" badge for archived models' dates)
- Modify: `frontend/app/globals.css` (`.benchmark-archived-marker`)
- Test: `frontend/tests/model-benchmark-catalog.test.tsx`

**Interfaces:**
- Consumes: Task 4 helpers. `ModelBenchmarkMatrix` props unchanged: the catalog component now passes an already-filtered `benchmarks` list per card (tier cards: non-archived; Older card: `benchmarksWithResults` over its models). Matrix stops filtering by track itself only if the caller already does — keep exactly one place doing the track filter.

- [ ] **Step 1: Write the failing tests**
  - Archived model absent from Frontier/Mid-range/Lite sections, present in `region` "Older models", which follows them.
  - Two archived models render newest release date first when unsorted.
  - Older card columns include the archived benchmark (with "Archived" marker text) and exclude benchmarks without scores among archived models; tier cards exclude the archived benchmark.
  - Review Focus 3: provider filter matching no archived model → no "Older models" region and no empty message for it.
  - Review Focus 4: clicking a benchmark sort header reorders rows inside the Older card by score.
  - Specs & Pricing view: Older card lists archived models.
  - Opening details of an archived model shows no "Review needed".

- [ ] **Step 2: Run — FAIL. Step 3: Implement. Step 4: Run frontend suite — PASS.**

- [ ] **Step 5: Ask approval, commit** `feat(model-benchmarks): show archived models in an Older models card`

---

### Task 6: Private tab component

**Files:**
- Create: `frontend/components/PrivateBenchmarkCatalog.tsx`
- Create: `frontend/tests/private-benchmark-fixture.ts`
- Create: `frontend/tests/private-benchmark-catalog.test.tsx`
- Modify: `frontend/app/globals.css` (delta line: `.private-benchmark-delta.favorable` / `.unfavorable` / neutral)

**Interfaces:**
- Consumes: Task 4 types/helpers; `BenchmarkInfoModal`; `api()`.
- Produces: `export function PrivateBenchmarkCatalog(): ReactNode`.

Behaviour per spec "Part B → Frontend". The details panel's form (new `DetailSelection` kind vs sibling) is the builder's call.

- [ ] **Step 1: Write the failing tests** (mock `@/lib/api` by URL: `/api/model-benchmarks` → public fixture, `/api/model-benchmarks/private` → private fixture; reuse the dialog stubs from `model-benchmark-catalog.test.tsx`)
  - Loading text, then one row per configuration, row header shows model, provider, label, precision.
  - Cell shows private value + unit and `Public 71.2 (−0.4)`; a result with no public score shows `Public —`.
  - Fixture-only lower-is-better benchmark: smaller private value gets the favourable class.
  - Review Focus 5: equal values → neither favourable nor unfavourable class.
  - Review Focus 1: configuration of an archived model appears under "Older models" with its public delta.
  - Review Focus 2: result on an archived benchmark for a current model → column in "Current models" with "Archived" marker.
  - Columns limited to benchmarks with private results on the current track; switching to Multimodal changes them.
  - Empty private catalog → exact empty-state text from Global Constraints.
  - Either request failing → error notice; Retry refetches both and renders.
  - Clicking a cell opens details with configuration fields, result setup, notes, artifact link, and the public score's setup and source.

- [ ] **Step 2: Run — FAIL. Step 3: Implement. Step 4: Run frontend suite — PASS.**

- [ ] **Step 5: Ask approval, commit** `feat(model-benchmarks): add Private tab catalog view`

---

### Task 7: Page-level Public / Private tabs

**Files:**
- Create: `frontend/components/ModelBenchmarkTabs.tsx` (client; owns the page header and the tab bar)
- Modify: `frontend/app/w/[workspace]/model-benchmarks/page.tsx` → `<Suspense fallback={null}><ModelBenchmarkTabs /></Suspense>` (required by `useSearchParams` in the app router)
- Modify: `frontend/app/globals.css` (tab bar; reuse view-tab look)
- Test: `frontend/tests/model-benchmark-tabs.test.tsx`

**Interfaces:**
- Consumes: `ModelBenchmarkCatalog`, `PrivateBenchmarkCatalog`; `useSearchParams`, `useRouter`, `usePathname` from `next/navigation`.
- Tab switch: `router.replace(\`${pathname}?tab=private\`)` for Private, `router.replace(pathname)` for Public.

- [ ] **Step 1: Write the failing tests** (mock `next/navigation` as in `workspace-nav.test.tsx`; mock both catalog components to render marker text)
  - No param → `tab` "Public" `aria-selected="true"`, eyebrow "Provider-reported evidence", Public catalog rendered.
  - `?tab=private` → Private selected, eyebrow "Owner-run evidence", subtitle exact text, Private catalog rendered.
  - `?tab=foo` → Public.
  - Clicking Private calls `replace` with `/w/acme/model-benchmarks?tab=private`.
  - `role="tablist"` with two `role="tab"` elements.

- [ ] **Step 2: Run — FAIL. Step 3: Implement. Step 4: Run frontend suite — PASS.**

- [ ] **Step 5: Ask approval, commit** `feat(model-benchmarks): add Public and Private tabs`

---

### Task 8: Full verification

- [ ] **Step 1:** `docker compose run --rm --no-deps -e TEST_DATABASE_URL=postgresql+psycopg://postgres:postgres@postgres:5432/evalhub_test api python -m pytest` — all pass.
- [ ] **Step 2:** `docker compose run --rm --no-deps web npm test` — all pass.
- [ ] **Step 3:** `docker compose run --rm --no-deps -v /app/.next web npm run build` — succeeds.
- [ ] **Step 4:** With the stack up, open `http://localhost:3000/w/<workspace>/model-benchmarks`: Public shows Older models with the 25 restored models; `?tab=private` shows the empty state. Screenshot both for the owner.
