# Model Benchmarks page: leaderboard redesign

Date: 2026-12-06
Status: draft, awaiting approval (revised after builder check)

## Intent

The Model Benchmarks page (`/w/<workspace>/model-benchmarks`, Public and
Private tabs) shows scores as a model-by-benchmark table. The Text & Code
view has 18 benchmark columns, so the user must scroll sideways to read it.
The user finds this tiring and handed the redesign over in full.

The question the user most often brings to this page is **"which model is
best at benchmark X?"** (chosen over "what is model Y good at" and "compare
A vs B"). The page should answer that at a glance, with no horizontal
scrolling.

Facts that shape the design (catalog after merging `feat/model-history`,
commit 125cbfc on main):

- 26 active benchmarks: Text & Code 18 (Coding 11, Reasoning 4, General
  knowledge 2, Mathematics 1), Multimodal 8 (all Multimodal understanding).
- 33 current models (Frontier 11, Mid-range 10, Lite 12); 858 older
  (archived) models released 2022-2026 (2022: 2, 2023: 84, 2024: 302,
  2025: 337, 2026: 133); 12 providers, two of them (Mistral, Cohere) with
  older models only; 55 archived benchmarks; 3,844 scores in all.
- Current models fill about 22% of current model x benchmark cells; the
  rest read "Not reported". Most of the width the user scrolls through is
  empty.
- The merged backfill added release-year chips to the Older models section
  (`releaseYear`, `groupByReleaseYear`, `pickReleaseYear` in
  `lib/model-benchmarks.ts`) and nullable `context_window_tokens`
  (`formatContextWindow`). This redesign keeps both.

## Goals

- Every benchmark view (Public Text & Code, Public Multimodal, Private Text &
  Code, Private Multimodal) fits the page width with no horizontal scroll at
  desktop widths (>= 1024px) and on mobile.
- For any benchmark, the ranking of models is readable without clicking.
- Keep every piece of information the page shows today reachable: score
  details and sources, model details, benchmark info, pricing and specs,
  archived models and benchmarks, private-vs-public deltas.

## Non-goals

- A cross-benchmark model profile or a side-by-side compare view (option B /
  C in the conversation). A "Compare" feature may come later; nothing here
  should block it, nothing here builds it.
- Backend or catalog data changes. The API payloads stay as they are.
- Reasoning Benchmark page. Untouched.
- Specs & Pricing view layout (see below): it stays a table.

## Anti-goals

- Hiding a benchmark because it has few scores. A benchmark with one score
  still gets its card.
- Ranking that ignores direction. A `lower_is_better` benchmark must rank
  low values first.
- Making the user click to see who is top on a benchmark.

## Approaches considered

1. **Card grid grouped by category (chosen).** One card per benchmark, cards
   grouped under category headings, each card a ranked list of the models
   that have a score. Whole view visible by vertical scroll only; empty
   cells disappear naturally. Trade-off: one model's scores across
   benchmarks are spread over many cards.
2. **Master-detail.** Benchmark list on the left, one large leaderboard on
   the right. Roomy per benchmark, but shows one benchmark at a time; an
   overview takes 18 clicks. Rejected.
3. **Transposed table** (benchmarks as rows, models as columns). Still 10 to
   33 model columns, still scrolls sideways. Rejected.

The user chose the "best at X" question (leaderboard) and handed the how to
the designer; approach 1 is the designer's call, announced to the user
without objection.

## Design

### Page frame (unchanged)

`ModelBenchmarkTabs` keeps the page header and the Public / Private source
tabs. Inside each tab, the controls bar keeps its current look: view tabs
(Text & Code / Multimodal / Specs & Pricing) on the left, filters on the
right, catalog version and last verified right-aligned at the bottom
(Public only).

### Controls (Public)

- View tabs: Text & Code, Multimodal, Specs & Pricing (unchanged).
- New **Tier** filter: segmented buttons All / Frontier / Mid-range / Lite.
  Default All. `ModelFilters.tier` already exists and `filterModels` already
  honours it; today the page forces `tier: "all"` and splits by tier instead.
- Provider select and Search full model name (unchanged).
- New **Older models** selector replacing the separate "Older models"
  section and its year chips: segmented buttons `None` (default) · `All` ·
  one per release year that has older models passing the other filters,
  newest first, each labelled with its count ("2025 (337)"), like today's
  chips. The selected older models join the current models in the ranking.
  Reuse `groupByReleaseYear` / `pickReleaseYear`; a selected year that the
  filters empty falls back as `pickReleaseYear` does today.
- **Older-only provider hint.** If the provider filter selects a provider
  whose models are all older (Mistral, Cohere) while the selector is `None`,
  show a status line "This provider has only older models." with a button
  "Show older models" that sets the selector to `All`.

The three tier sections (Frontier / Mid-range / Lite tables) and the Older
models section go away in the Text & Code and Multimodal views.

### Leaderboard view (Text & Code, Multimodal)

```
── Coding · 11 ───────────────────────────────────────────────
┌ SWE-bench Pro          ⓘ ┐ ┌ Terminal-Bench 4.1     ⓘ ┐ ┌ …
│ % · higher is better     │ │ % · higher is better     │
│ 1  Opus 5.5  [F]  68.0 ██│ │ 1  GPT-6     [F]  72.0 ██│
│ 2  GPT-6     [F]  61.2 █▊│ │ 2  Opus 5.5  [F]  70.1 ██│
│ 3  …                     │ │                          │
│ Show all 9               │ │                          │
└──────────────────────────┘ └──────────────────────────┘
── Reasoning · 4 ─────────────────────────────────────────────
```

- **Grouping.** Benchmarks of the current track, grouped by `category`, one
  section per category with a heading "<Category label> · <count>".
  Category order: Coding, Reasoning, Mathematics, General knowledge,
  Instruction following, Long context, Multimodal understanding (skip empty
  categories). Benchmarks inside a category keep catalog order.
- **Grid.** CSS grid, `repeat(auto-fill, minmax(300px, 1fr))`: about three
  cards per row on a normal desktop, one on mobile. No fixed card count per
  row.
- **Card header.** Benchmark display name, the existing `BenchmarkInfoButton`
  (opens `BenchmarkInfoModal`), and a muted line "<unit> · higher is
  better" / "lower is better". Archived benchmarks show the existing
  "Archived" marker.
- **Rows.** Only models that pass the filters and have a score for that
  benchmark. Each row: rank, model name (button, opens the model detail
  panel exactly like today's model button), a small tier badge (F / M / L
  with full tier name as accessible label and title), and the score (button,
  opens the score detail panel exactly like today's score button), followed
  by a bar.
- **Ranking.** Sort by value, best first, using `direction`; ties share a
  rank (competition ranking: 1, 2, 2, 4), tie order by display name. Reuse
  `sortModelsByScore` with order derived from direction.
- **Bar.** Length = position of the value within the benchmark's
  `minimum`..`maximum`, flipped for `lower_is_better` so a longer bar always
  means better. Clamp to 0..100%. Purely visual (`aria-hidden`); the number
  is the source of truth.
- **Top N.** Show the top 5 rows; if there are more, a "Show all <n>" button
  expands that one card in place ("Show less" collapses). Expansion state is
  per card and resets when view or filters change.
- **Empty card.** A benchmark with no matching scores under the current
  filters still renders its card with a muted "No scores match these
  filters". With no filters active this only happens for a benchmark with no
  scores at all.
- **Whole-view empty.** If no model passes the filters, show the existing
  status message style: "No models match these filters".
- **Older models.** Older models chosen by the selector join the ranking in
  every card with an "Older · <release year>" marker on the row. Archived
  benchmarks are shown only when at least one included older model has a
  score for them (same rule as today's `benchmarksWithResults`), grouped by
  category like the rest; with the selector at `None` they are hidden. The
  tier filter applies to older models too.
- **Sort controls** in column headers go away: each card is already sorted.
  The `MatrixSort` state and `updateSort` / `selectView` sort reset are
  removed with them.

### Specs & Pricing view (Public)

Stays a table: it is real tabular data with 8 fixed columns. Keep today's
columns and cells. Tier filter, provider, search and older-models checkbox
apply. Instead of three tier tables plus an Older table, one table with a
Tier column: current models sorted by name, then the older models chosen by
the selector, grouped under a year sub-heading row per release year (newest
first, release date desc inside a year, as the Older section does today).
Context window uses `formatContextWindow`. The model cell slims
to name button + provider; tier moves to its column; "Additional pricing
bands available" stays. On narrow screens this table may still scroll
sideways; acceptable, the goal targets the benchmark views.

### Private tab

Same leaderboard card layout and component, with Private data:

- Controls: view tabs Text & Code / Multimodal (unchanged), Provider and
  Search (unchanged). No tier filter, no older-models selector (private
  configurations are not tiered or archived today).
- Cards: benchmarks with at least one private result, counted before the
  provider and search filters, grouped by category as above. Empty rules
  match Public (designer's call): a card whose results the filters hide
  shows "No scores match these filters"; if no configuration passes the
  filters, the whole view shows "No models match these filters" (today it
  renders blank).
- Rows: one per run configuration with a result; label "<model name> ·
  <configuration label>" with precision as a muted suffix. Ranked by private
  value with the same direction and tie rules.
- Each row also shows the public delta as today: "Public 61.2 (+3.1)" with
  the existing favourable / unfavourable / neutral colouring, or "Public —".
- Score button opens the existing `PrivateDetails` panel; model-name click
  does nothing new (keep it plain text, as today).
- The "Current models" / "Older models" split in the Private tab goes away;
  older configurations rank in the same cards.
- Empty state "No private results yet." unchanged.

### Shared component

One presentational `BenchmarkLeaderboard` (grid of category sections of
`LeaderboardCard`s) used by both tabs. It takes benchmarks plus, per
benchmark, an already-ranked list of rows: `{key, rank, label, badges,
value, unit, bar, onSelectScore, onSelectLabel?, extra?}`. Ranking and
filtering stay in each tab's container / `lib/model-benchmarks.ts`; the card
does not know about public vs private.

`ModelBenchmarkMatrix` remains only for the Specs & Pricing table (rename or
trim is the builder's call). Private's own table rendering is removed.

### Accessibility

- Each category is a `<section>` with an `<h2>`; each card is an `<article>`
  (or section) labelled by its benchmark name heading (`<h3>`).
- Ranked rows are an ordered list (`<ol>`); rank is visible and not only
  implied.
- Buttons keep today's accessible names: "View <benchmark> score for
  <model>" and "View details for <model>". Show all / Show less use
  `aria-expanded` and `aria-controls`.
- Tier badge has an accessible name (e.g. "Frontier"). Bars are
  `aria-hidden`.

### Tests

Existing tests in `frontend/tests/model-benchmark-*.test.tsx` and
`private-benchmark-catalog.test.tsx` target table rows, column headers and
tier sections; they will be rewritten for the card layout. Must be covered:

- ranking by direction (higher and lower is better) and tie ranks;
- top-5 collapse and Show all;
- tier, provider, search filters and the older-models selector (None, All,
  a year, fallback), including archived benchmark visibility and the
  older-only provider hint;
- empty card and whole-view empty messages;
- score and model buttons open the right detail panel; info button opens the
  modal;
- private rows show delta text and colour classes as today;
- bar width clamps and flips for lower-is-better (unit test on the helper).

## Left to the builder

- File and component names, and whether `ModelBenchmarkMatrix` is renamed.
- Exact visual styling of cards, badges and bars within the existing CSS
  language in `app/globals.css` (colours, radius, spacing as the rest of the
  page).
- Whether the bar helper lives in `lib/model-benchmarks.ts` (preferred) or
  the component.
- How to remove the dead CSS for the old tier sections and matrix columns.
