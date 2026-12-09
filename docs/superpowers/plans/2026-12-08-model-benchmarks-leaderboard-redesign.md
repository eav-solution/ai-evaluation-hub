# Model Benchmarks Leaderboard Redesign Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the model-by-benchmark tables on the Model Benchmarks page (Public Text & Code / Multimodal, Private) with per-benchmark leaderboard cards grouped by category, so no benchmark view scrolls sideways.

**Architecture:** Pure ranking/bar/grouping helpers go in `lib/model-benchmarks.ts`. A presentational `BenchmarkLeaderboard` (category sections of cards with ranked `<ol>` rows) knows nothing about Public vs Private; each container (`ModelBenchmarkCatalog`, `PrivateBenchmarkCatalog`) filters, ranks and builds rows. `ModelBenchmarkMatrix` shrinks to the Specs & Pricing table only.

**Tech Stack:** Next.js 16, React 19, TypeScript, vitest + Testing Library, plain CSS in `frontend/app/globals.css`.

**Spec:** `docs/superpowers/specs/2026-12-06-model-benchmarks-leaderboard-redesign-design.md` (read it with this plan).

## Global Constraints

- Frontend only; API payloads and backend untouched. Reasoning Benchmark page untouched.
- No new dependencies.
- Category order and exact labels: `Coding`, `Reasoning`, `Mathematics`, `General knowledge`, `Instruction following`, `Long context`, `Multimodal understanding`. Empty categories skipped; benchmarks keep catalog order inside a category.
- Section heading copy: `"<Category label> · <count>"`.
- Card subline copy: `"<unit> · higher is better"` / `"<unit> · lower is better"`.
- Top N = 5; buttons `"Show all <n>"` / `"Show less"`.
- Copy: card empty `"No scores match these filters"`; whole view empty `"No models match these filters"`; hint `"This provider has only older models."` + button `"Show older models"`; older row marker `"Older · <year>"`; Private empty `"No private results yet."` (unchanged).
- Keep accessible names: `"View <benchmark> score for <model>"`, `"View details for <model>"`, Private `"View <benchmark> result for <model> <configuration label>"`.
- Competition ranking (1, 2, 2, 4), ties ordered by label; best first per `direction`.
- Grid: `repeat(auto-fill, minmax(300px, 1fr))`.
- Run tests from `frontend/`: `npx vitest run <files>`; typecheck `npx tsc --noEmit`.
- Commits: ask the owner before every commit; message ends with `Authored-By: EaV Solution <eav782021@gmail.com>` (no Co-Authored-By line).

## Review Focus

1. Ties: two models with the same value get the same rank and the next rank skips (1, 2, 2, 4) — test in Task 1 (`rankRows`).
2. Bar on odd ranges: value outside `minimum..maximum` clamps to 0–100; `minimum === maximum` gives 100, never `NaN` — test in Task 1 (`barPercent`).
3. A selected release year that the other filters empty falls back to the newest remaining year; `None` stays `None` — test in Task 3.
4. Choosing an older-only provider (Mistral/Cohere) with selector `None` shows the hint, not just "No models match", and the hint button reveals them — test in Task 3.
5. Long model / configuration names do not widen a card past the grid column (no horizontal scroll at 1024px and 375px) — checked in Task 6 in the browser.

---

### Task 1: Ranking, bar and category helpers

**Files:**
- Modify: `frontend/lib/model-benchmarks.ts`
- Test: `frontend/tests/model-benchmark-utils.test.ts`

**Interfaces:**
- Produces:
  - `CATEGORY_ORDER: BenchmarkCategory[]` and `categoryLabel(category: BenchmarkCategory): string` (labels from Global Constraints).
  - `groupBenchmarksByCategory<T extends {benchmark: BenchmarkDefinition}>(items: T[]): Array<{category: BenchmarkCategory; label: string; items: T[]}>` — category order above, input order kept inside, empty categories omitted.
  - `rankRows<T>(items: T[], value: (item: T) => number, label: (item: T) => string, direction: ScoreDirection): Array<{item: T; rank: number}>` — best first, competition ranks, ties by `label` `localeCompare`.
  - `barPercent(value: number, benchmark: Pick<BenchmarkDefinition, "minimum" | "maximum" | "direction">): number` — 0..100, flipped for `lower_is_better`.
  - `directionLabel(direction: ScoreDirection): "higher is better" | "lower is better"`.

- [ ] **Step 1: Write failing tests** in `model-benchmark-utils.test.ts`:
  - `rankRows([{n:"b",v:70},{n:"a",v:70},{n:"c",v:90},{n:"d",v:50}], x=>x.v, x=>x.n, "higher_is_better")` → names `["c","a","b","d"]`, ranks `[1,2,2,4]`.
  - same input with `"lower_is_better"` → names `["d","a","b","c"]`, ranks `[1,2,2,4]`.
  - `barPercent(50, {minimum:0, maximum:200, direction:"higher_is_better"}) === 25`; `barPercent(50, {minimum:0, maximum:200, direction:"lower_is_better"}) === 75`; `barPercent(250, {0,100,higher}) === 100`; `barPercent(-5, {0,100,higher}) === 0`; `barPercent(3, {minimum:3, maximum:3, direction:"higher_is_better"}) === 100`.
  - `groupBenchmarksByCategory` on items in categories `[reasoning, coding, reasoning, mathematics]` → categories `["coding","reasoning","mathematics"]`, reasoning items in input order, labels `"Coding"`, `"Reasoning"`, `"Mathematics"`.
- [ ] **Step 2: Run** `npx vitest run tests/model-benchmark-utils.test.ts` — Expected: FAIL (not exported).
- [ ] **Step 3: Implement** the five exports in `lib/model-benchmarks.ts`.
- [ ] **Step 4: Run** the same file — Expected: PASS.
- [ ] **Step 5: Ask the owner, then commit** `feat(model-benchmarks): add leaderboard ranking and bar helpers`.

### Task 2: `BenchmarkLeaderboard` component

**Files:**
- Create: `frontend/components/BenchmarkLeaderboard.tsx`
- Modify: `frontend/app/globals.css` (card grid, card, row, badge, bar styles in the page's existing visual language)
- Test: `frontend/tests/benchmark-leaderboard.test.tsx`

**Interfaces:**
- Consumes: Task 1 helpers; `BenchmarkInfoButton` from `components/BenchmarkInfoModal.tsx`.
- Produces:
  ```ts
  export type LeaderboardRow = {
    key: string;
    rank: number;
    label: ReactNode;          // model name button (Public) or text (Private)
    badges?: ReactNode;        // tier badge, "Older · 2024" marker, precision
    value: number;
    unit: string;
    barPercent: number;
    scoreAriaLabel: string;
    onSelectScore: () => void;
    extra?: ReactNode;         // Private delta line
  };
  export type LeaderboardEntry = {benchmark: BenchmarkDefinition; rows: LeaderboardRow[]};
  export function BenchmarkLeaderboard(props: {entries: LeaderboardEntry[]; onOpenInfo: (b: BenchmarkDefinition) => void}): ReactNode;
  export function TierBadge(props: {tier: ModelTier}): ReactNode; // visible "F"/"M"/"L", sr-only + title full tier name
  ```
  Rows arrive already ranked; the component only slices top 5 and renders.

- [ ] **Step 1: Write failing tests** (build entries inline, no fixture needed):
  - renders one `region`/section per category with heading `"Coding · 2"` and `"Reasoning · 1"`, in that order, for entries in categories `[reasoning, coding, coding]`.
  - each card has an `h3` with the benchmark name, the subline `"% · higher is better"`, and an info button that calls `onOpenInfo` with that benchmark.
  - a card with 7 rows shows 5 `listitem`s and a button `"Show all 7"` with `aria-expanded="false"`; clicking it shows 7 rows, button `"Show less"`, `aria-expanded="true"`, `aria-controls` = the list's id.
  - a card with 5 rows has no Show all button.
  - a card with 0 rows shows `"No scores match these filters"`.
  - score button has accessible name `scoreAriaLabel`, text `"68 %"`, and click calls `onSelectScore`; rank `"1"` visible in the row.
  - bar element has `aria-hidden="true"` and inline `width: 25%` for `barPercent: 25`.
  - `TierBadge tier="mid_range"` exposes accessible text `"Mid-range"`.
  - archived benchmark card shows the existing `"Archived"` marker.
- [ ] **Step 2: Run** `npx vitest run tests/benchmark-leaderboard.test.tsx` — Expected: FAIL (module missing).
- [ ] **Step 3: Implement** the component: `<section aria-labelledby>` + `<h2>` per category, grid of `<article aria-labelledby>` cards with `<h3>`, `<ol id>` rows; per-card expanded state in the card; existing `.sr-only` for the tier name; bar width via inline style. CSS: grid from Global Constraints; card `min-width: 0`; row label `overflow: hidden; text-overflow: ellipsis; white-space: nowrap` with `title` = plain name.
- [ ] **Step 4: Run** the same file — Expected: PASS.
- [ ] **Step 5: Ask the owner, then commit** `feat(model-benchmarks): add benchmark leaderboard cards`.

### Task 3: Public Text & Code / Multimodal views use the leaderboard

**Files:**
- Modify: `frontend/components/ModelBenchmarkCatalog.tsx`
- Modify: `frontend/app/globals.css` (tier and older selectors, hint line)
- Test: `frontend/tests/model-benchmark-catalog.test.tsx`, `frontend/tests/model-benchmark-fixture.ts` (extend only if a test needs more data)

**Interfaces:**
- Consumes: Task 1 helpers, Task 2 `BenchmarkLeaderboard`, `TierBadge`, `LeaderboardEntry`; existing `filterModels`, `groupByReleaseYear`, `pickReleaseYear`, `releaseYear`, `isArchived`, `benchmarksWithResults`.
- Produces: state `olderSelection: string` (`"none"` default, `"all"`, or a year) and the resolved older model list, both reused by Task 4's Specs table.

Behaviour (spec "Controls (Public)" and "Leaderboard view"):
- Tier segmented control (`role="group"`, `aria-label="Tier"`, buttons `All`/`Frontier`/`Mid-range`/`Lite` with `aria-pressed`) feeds `filters.tier` into `filterModels` (stop forcing `tier: "all"`).
- Older selector (`role="group"`, `aria-label="Older models"`): `None`, `All (<n>)`, then `"<year> (<n>)"` per `groupByReleaseYear(filteredOlder)`. Resolved: `"none"` → no older; else `pickReleaseYear(selection, years)` (empty years → none).
- Included models = filtered current + resolved older. Entries: current-track benchmarks not archived, plus archived benchmarks of the track that `benchmarksWithResults` finds for the included older models. Rows per benchmark = included models with a score, `rankRows` by score value, label = display name.
- Row: `label` = existing model button (`"View details for <model>"` → `setDetailSelection({kind:"model",…})`); `badges` = `TierBadge` + `"Older · <releaseYear>"` for archived; `scoreAriaLabel` = `"View <benchmark> score for <model>"`; score click opens the score detail as today.
- No included models → `"No models match these filters"` (role `status`) instead of the leaderboard.
- Hint when `olderSelection === "none"`, `providerId !== "all"`, and every catalog model of that provider is archived.
- Remount the leaderboard with `key={view + JSON.stringify(filters) + resolvedOlder}` so card expansion resets.
- Remove tier sections, the Older models section and year chips, `MatrixSort` state, `updateSort`, sort reset in `selectView`.

- [ ] **Step 1: Rewrite tests** in `model-benchmark-catalog.test.tsx`: delete the tier-table, column, sort and Older-card tests (they test removed UI) and add:
  - Text & Code shows category sections and one card per non-archived text_code benchmark; Multimodal switches to multimodal cards.
  - a card lists only models with a score, best first; on the fixture's lower-is-better benchmark the lowest value is rank 1.
  - Tier `Lite` leaves only lite models in every card; Provider and Search filter rows the same way.
  - Older selector default `None`: no archived model rows, archived benchmark card absent; `All` adds archived rows with `"Older · <year>"` and shows the archived benchmark card with `"Archived"`.
  - selecting a year shows only that year's older models; then filtering by a provider without models in that year falls back to the newest remaining year (Review Focus 3).
  - provider whose models are all archived + `None` → hint text; clicking `"Show older models"` selects `All` and shows that provider's rows (Review Focus 4; add an archived-only provider to the fixture if none exists).
  - filters matching nothing → `"No models match these filters"`.
  - keep, adapted to cards: loading/single request/retry tests, score and model detail selection, info modal keeps filters, stale catalog review marker, context-window dash in details.
- [ ] **Step 2: Run** `npx vitest run tests/model-benchmark-catalog.test.tsx` — Expected: new tests FAIL.
- [ ] **Step 3: Implement** the behaviour above in `ModelBenchmarkCatalog.tsx` (Specs view may stay on its old rendering until Task 4).
- [ ] **Step 4: Run** `npx vitest run tests/model-benchmark-catalog.test.tsx && npx tsc --noEmit` — Expected: PASS, no type errors.
- [ ] **Step 5: Ask the owner, then commit** `feat(model-benchmarks): show public benchmarks as leaderboard cards`.

### Task 4: Specs & Pricing as one table

**Files:**
- Modify: `frontend/components/ModelBenchmarkMatrix.tsx` (benchmark columns, sort header, sort icon and `MatrixSort` removed; Specs only)
- Modify: `frontend/components/ModelBenchmarkCatalog.tsx` (Specs view)
- Test: `frontend/tests/model-benchmark-matrix.test.tsx`, `frontend/tests/model-benchmark-catalog.test.tsx`

**Interfaces:**
- Consumes: Task 3 filtered current models and resolved older models; `groupByReleaseYear`, `formatContextWindow`.
- Produces: `ModelSpecsTable(props: {current: ModelRecord[]; older: Array<{year: string; models: ModelRecord[]}>; providers: ProviderRecord[]; onSelectModel: (s: Extract<DetailSelection, {kind: "model"}>) => void}): ReactNode` exported from `ModelBenchmarkMatrix.tsx` (file rename is optional, builder's call).

- [ ] **Step 1: Rewrite tests:** matrix tests keep the specs/pricing, context-window dash, model button tests; delete benchmark column and sort tests; add: a `Tier` column header with `"Frontier"` cell; model cell shows name button + provider only (no tier/weights spans) and still `"Additional pricing bands available"` when bands > 1; older year sub-heading row `"2025"` (a `<th colSpan>` row) precedes that year's models. Catalog test: Specs view lists current models by name, then with Older `All` the year rows, and the tier/provider filters apply.
- [ ] **Step 2: Run** `npx vitest run tests/model-benchmark-matrix.test.tsx tests/model-benchmark-catalog.test.tsx` — Expected: new tests FAIL.
- [ ] **Step 3: Implement** `ModelSpecsTable` and wire the Specs view to it.
- [ ] **Step 4: Run** the same files and `npx tsc --noEmit` — Expected: PASS.
- [ ] **Step 5: Ask the owner, then commit** `feat(model-benchmarks): merge specs and pricing into one table`.

### Task 5: Private tab uses the leaderboard

**Files:**
- Modify: `frontend/components/PrivateBenchmarkCatalog.tsx`
- Test: `frontend/tests/private-benchmark-catalog.test.tsx`

**Interfaces:**
- Consumes: Task 1 `rankRows`, `barPercent`; Task 2 `BenchmarkLeaderboard`, `LeaderboardEntry`; existing `scoreDelta`, `publicScoreFor`, `formatDelta`, `deltaPrecision`, `PrivateDetails`.

Behaviour (spec "Private tab"):
- Entries: track benchmarks with at least one private result, counted before provider/search filters (archived benchmarks included, marked by the card).
- Rows: configurations whose model passes `filterModels({tier:"all", providerId, query})` and that have a result for the benchmark; `rankRows` by result value; label text `"<model> · <configuration label>"`, `badges` = precision (muted), `extra` = today's delta span (`"Public 61.2 (+3.1)"` with `favorable`/`unfavorable`/neutral class, or `"Public —"`); `scoreAriaLabel` = `"View <benchmark> result for <model> <configuration label>"`; click opens `PrivateDetails`.
- Track with no private results → `"No private results yet."`; results exist but no configuration passes filters → `"No models match these filters"`.
- Remove Current/Older split and table rendering.

- [ ] **Step 1: Rewrite tests:** replace row/column/Older-section assertions with card equivalents; keep all delta tests (values, favourable on lower-is-better, unfavourable, neutral/rounds-to-zero, precision); keep details, focus return, info modal, error/retry, empty-state tests; add: archived benchmark card shows `"Archived"`; ranking best first; search matching nothing shows `"No models match these filters"`.
- [ ] **Step 2: Run** `npx vitest run tests/private-benchmark-catalog.test.tsx` — Expected: new tests FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run** `npx vitest run && npx tsc --noEmit` — Expected: all PASS.
- [ ] **Step 5: Ask the owner, then commit** `feat(model-benchmarks): show private results as leaderboard cards`.

### Task 6: CSS cleanup and browser check

**Files:**
- Modify: `frontend/app/globals.css`

- [ ] **Step 1: Remove dead CSS** for selectors no component uses any more (`.model-benchmark-tier-section`, `.model-benchmark-tier-empty`, `.model-benchmark-year-chips`, `.model-benchmark-year-group`, `.model-benchmark-sort-button`, score-column matrix rules, Private table rules): `grep` each selector in `components/` first; delete only those with no match. Keep `.model-benchmark-matrix` rules used by the Specs table.
- [ ] **Step 2: Run** `npx vitest run && npx tsc --noEmit` — Expected: PASS.
- [ ] **Step 3: Browser check** at `http://localhost:3000` (dev server mounts source; sign in with a throwaway account created via "Create an account" on localhost): on Public Text & Code, Multimodal, Older `All`, and Private, at 1280×800 and the `mobile` preset, run `document.documentElement.scrollWidth <= window.innerWidth` and `[...document.querySelectorAll('.leaderboard-card')].every(c => c.scrollWidth <= c.clientWidth)` (use the card class you chose) — Expected: both `true`. Screenshot each for the owner.
- [ ] **Step 4: Ask the owner, then commit** `style(model-benchmarks): drop table-only styles`.
