# Full system review — 2026-12-19

Base: `main` at `621af22` (pulled 6 commits: catalog audit 12/17–12/19, private Qwen4-35B results, 64k rechecks, private-catalog filters).
Method: five read-only reviewers (public catalog, private catalog + benchmark UI, metrics, run scoring/reports, UI copy/docs) plus test runs. Top findings were re-checked by hand.
Labels: **V** = verified (code/computation/source), **S** = suspected, verify before acting.
Short paths: `C` = `backend/app/model_benchmarks/catalog.py`, `PC` = `backend/app/model_benchmarks/private_catalog.py`, `H/` = `backend/app/model_benchmarks/history/`.

## 0. Test status

| Suite | Result | Cause |
| --- | --- | --- |
| Frontend vitest | 239 pass / **5 fail** | `78a2350` changed UI, not tests |
| Frontend `tsc` + build | clean | — |
| Backend pytest (pinned deepeval 4.3.7 / ragas 0.4.4) | 774 pass / **6 fail** | `ff2a442`, `e49058d`, `a03e931` changed data, not tests |
| Backend pytest (local `backend/.venv`) | 730 pass / 50 fail | venv stale: deepeval 4.1.0, ragas 0.4.3 |

- **V** Frontend: `tests/private-benchmark-catalog.test.tsx:53,64,70,117` and `tests/model-benchmark-catalog.test.tsx:199`. Private page now defaults to "Current" models, so archived-model configurations are hidden. `title` attributes were removed in favour of the CSS `data-tip`. Decide whether hiding archived configs is intended, then fix tests or code.
- **V** Backend: `test_model_benchmark_catalog.py` expects 33 current models (now 36), version/last-verified `2026-12-06` (now `2026-12-19`), and `gpt-6-2-astra` in `CURRENT_MODEL_IDS`. The OSWorld labelling test catches a real data gap (§2.2). `test_model_benchmarks_api.py:34` still asserts the private catalog is empty (now 6 configurations, 21 results).
- **V** `backend/.venv` stale. Under deepeval 4.1.0 Hallucination/Toxicity/Bias are lower-is-better upstream, so the hub's inversion would be wrong. It only fails loudly because 4.1.0 rejects `eval_mode`. No runtime version guard.

## 1. Run scoring and reports (numbers users see)

1. **V High** — Errored rows/metrics silently leave every summary. `backend/app/tasks.py:250-279` keeps only non-null scores. `RunSummary` stores no scored/excluded count. Run status is "completed" unless *every* row failed (`tasks.py:1020-1021`). Example: 100 rows, 5 scored, 95 errored → mean 0.9, **"100% pass"**, while "Failures only" lists 95 rows.
2. **V Med** — Bad outcomes raised as errors (so dropped by #1) instead of scoring 0/fail: Exact Match with empty answer (whitespace-only scores 0), Tool Permission with zero tool calls (`deepeval.py:650-651`, upstream gives 1.0), Agent Loop Detection with empty final output.
3. **V Med** — Cancelled runs and runs that die in the outer `except` never get summaries (`_summarize` only at `tasks.py:1019`). 99/100 scored → "No successful metric scores."
4. **V Med** — A metric that errored on every row loses its summary card silently (`tasks.py:259`).
5. **V Med** — Cells with `passed == null` (errors, "Scoring…", no threshold) render green: `frontend/components/RunReport.tsx:649`.
6. **V Med** — Score histogram pools every metric's raw score (`backend/app/routers/runs.py:474-483`): ignores direction (perfect toxicity 0.0 lands in worst bucket) and counts metric-scores, not rows (3 metrics × 100 rows = 300 bars total vs "Row results (100)"). All bars green, y-axis "Count".
7. **V Low-Med** — Inverted-metric threshold float error: `backend/app/evals/deepeval.py:183-184` uses `1 - threshold`; `1 - 0.7 = 0.30000000000000004`. Hallucination 7/10 with threshold 0.7 shows 0.7 but `passed=False`. Fix: round.
8. **V Low** — HTML report "Mean scores" uses raw means for lower-is-better metrics (`backend/app/reports.py:306-313`), the in-app chart inverts them (`RunReport.tsx:455-468`). Opposite pictures of one run.
9. **V Med** — HTML report renders contexts/turns/traces/details via `|tojson` in `<pre>` (`backend/app/templates/report.html:86,97-127`): non-ASCII escaped (`Ti\u1ebfng Vi\u1ec7t`). Vietnamese unreadable.
10. **V Low** — Pass-rate rounding: UI `toFixed(0)` (199/200 → "100%"), HTML `%.1f` (99.5%).
11. **V Low** — "Latency" = hub preprocessing time for static rows, model call time for endpoint rows; same column.
12. **V Low** — Threshold behind each pass rate never shown; config text "Pass threshold from 0 to 1" ignores that lower-is-better metrics use it as a maximum.
13. **V Low** — Cancel turns in-flight rows into errors but doesn't bump `progress_done` (`runs.py:641-645`): shows 5/10 with 6 results. Results error banner never clears after a successful retry once a run is finished (`RunReport.tsx:408-419`). Download failures silent.
14. **V Low** — Row "#" 0-based (`RunReport.tsx:626`, `report.html:81`, CSV, generation "Unit 0"); pager 1-based. Unknown `sort` key silently ignored instead of 422.
15. **S Low** — `csv_safe` (`reports.py:217-222`) checks only the first character; `" =HYPERLINK(...)"` passes for importers that trim.

Checked clean: bucket edges (0.0→0, 0.4→2, 1.0→4), README results contract, pagination stability, retry counters, CSV injection on first char, XSS, NaN display.

## 2. Metrics (`backend/app/evals/`)

1. **V High** — Agent Loop Detection is documented as binary ("1 when no loop, otherwise 0", example "search→search→search = 0.00", `metric_info.py:760-788`). Upstream is a weighted mean: repetition 0.40, stagnation 0.35, cycles 0.25. Three identical calls score **0.8 and pass**; six score 0.6 and pass.
2. **V High** — With default threshold 0.5 (`base.py:135`) one kind of loop can never fail (floor 0.6). Sample row R3 (`check_order_status` × 6) passes.
3. **V Med** — Loop detection scores 1.0 when event `type` isn't exactly `"tool"`/`"llm"` (`samples.py:57` free string). Ten `{"type":"tool_call"}` events → 1.0. Required names undocumented.
4. **V Med** — DeepEval judge calls set no `temperature` (`judges.py:249-289`): ~35 judge metrics at provider default (often 1.0). Ragas pins 0.01.
5. **V Med** — `MetricConfigForm.tsx:7-16,163-171`: enum fields (Factual Correctness `mode`, Noise Sensitivity `mode`) render as free text (typo → 422); field descriptions never shown (incl. "passes at or **below** threshold" for Hallucination/Toxicity/Bias/Noise Sensitivity); `exclusiveMinimum` ignored (threshold 0 allowed → 422); clearing `task` sends `""` → 422.
6. **V Med** — Hallucination alias only covers `contexts` (`registry.py:160`): datasets mapping `retrieval_contexts` alone are refused, though the scorer falls back to them (`deepeval.py:671-675`).
7. **V Low-Med** — Tool Correctness formula text ("matched expected / expected", `metric_info.py:789-817`) omits: extra calls not penalised, `input_parameters` gives 0.5 partial credit, `should_exact_match` also enforces order.
8. **V Low-Med** — Safety metric directions mixed and confusing: Misuse/Non-Advice/Role Violation/PII Leakage higher-is-better, Toxicity/Bias/Hallucination lower. "Role violation = 1" means *no* violation.
9. **V Low-Med** — JSON schema metric uses `extra="forbid"` (`json_schema.py:152`) and rejects `1.0` for `integer`; JSON Schema allows both by default. Undocumented.
10. **V Low** — Tool Call F1 keys args by Python hash: `{"f": true}` matches `{"f": 1}` (`ragas.py:80-89`).
11. **V Low** — Conversation Tool Correctness drops tool calls in assistant turns before the first user turn (`deepeval.py:54,631-632`).
12. **V Low** — `required_data` gaps: `turn_contextual_precision`/`recall` omit `turns[].retrieval_context`; `multi_turn_mcp_use` omits `turns[].tools_called`.
13. **V Low** — Default thresholds inconsistent: Exact/Pattern Match 1.0, String Presence/Tool Call F1 none (no pass rate). JSON Correctness pinned to `eval_mode="llm"` → judge call per invalid row; its `threshold` does nothing (strict mode default).
14. **V Low** — Pattern is stripped too (`deepeval.py:88`), docs say only answer. G-Eval text promises token-probability weighting the hub can't provide. ContextRelevance judge exceptions surface as "judge did not return both ratings".
15. **S Low** — Blank `expected_output` → `""` sent to judge for Factual Correctness / Context Precision/Recall instead of erroring. Negative cosine in Semantic Similarity would become an error.
16. **Low** — Naming: "Context Relevancy" vs "Context relevance"; G-Eval/Prompt Alignment/Hallucination filed under "Text Safety"; British/American spelling mix.

Checked clean: README counts (50 = RAG 14 + agentic 14 + general 22; the 8 named deterministic metrics), Tool Call F1 math, Exact Match/String Presence normalisation, inversion + strict mode under 4.3.7, NaN handling, wrapper argument mapping, conversation aggregation, presets.

## 3. Private benchmark catalog (`PC`) and benchmark UI

All 21 values equal their stated k/n (e.g. 23/30 = 76.67, 28/30 = 93.33, 166/198 = 83.84, 12512/14042 = 89.10). Problems are labelling and comparability:

1. **V Med** — Configuration `qwen4-35b-a3b-ninfer-32k-high` (`PC:93-100`, "· 32k", max_tokens 32768) now holds AIME-24/AIME-26/GPQA values that include 64k re-runs. Only truncated-*wrong* items were re-run, so the method can only raise scores. UI shows them under "32k".
2. **V Med** — Notes call responses that consumed the full 64k "genuine miss, not budget" (`PC:361-362,408-409`, generalised at `PC:109-110`); that is budget truncation by definition. AIME-26 truncation is still 3/30 after the recheck, not stated (AIME-24 claims 0/30).
3. **V Med** — Stale notes: `PC:282` "3.8-27B full-14k twin: 79.33" (now 87.73); `PC:411` "Same protocol as AIME24 73.33" (now 76.67, protocol changed); `PC:319` "16k re-runs queued" (done, superseded); `PC:129-132` LiveCodeBench 16k/high note sits on the *medium* configuration.
4. **V Med** — Temperature contradiction: config says 0.0 (`PC:76-79`), its MBPP result says "temp 0.2" (`PC:252`).
5. **V Med** — MMLU card ranks the thinking-off row (3,990-item subset, log-likelihood) against full 14,042 generative rows (`PrivateBenchmarkCatalog.tsx:141`); its own note says "compare within config only".
6. **V Med** — Price-vs-score chart drops $0 models (`BenchmarkLeaderboard.tsx:54,125` use `row.price ?`): `glm-4-7-flash` ($0/$0) is counted as "without a reported price".
7. **S Med** — MathVista 58.3: note says "testmini has 0 MCQ rows" (`PC:294`), testmini has ~540 MCQ of 1000; the note's example golds are MCQ options. Likely the same MCQ-detection failure that voided the first MMMU run. MATH-500 65.4 (`PC:312`) implausibly low next to AIME 76–93 with 0.8% truncation — extractor/equivalence suspect.
8. **S Low** — MBPP "500 (full sanitized subset)" (`PC:167`): sanitized set is 427; 500 is the full test split. DocVQA "5340" vs 5,349 (`PC:306`). IFEval loose prompt-level identical 87.25 for both models while strict differs.
9. **V Low** — Run dates inconsistent (AIME-25 date moved without value change; 3.8 MMLU rescored 12-18 but dated 12-04). Raw-data paths (`~/llmbench/...`) and scripts not in repo; `artifact_url` null on all 21 results.
10. **V Low** — Private page filter counts come from the public catalog ("Current + older (895)") though only 2 models have private results; choosing a year says "No models match" instead of "no private results". Year option means different things on Public vs Private pages. Search matches model name only, not the config label shown.
11. **V Low** — New `data-tip` tooltip is `:hover`-only (no `:focus-within`), shows even when not truncated, may overflow the right column; `TierBadge` still has a native `title` → double tooltip.
12. **V Low** — 19/21 private results sit on benchmarks archived 2026-12-06; `validate_private_catalog` doesn't check archived benchmarks, run_at ≥ release, or archived models. Page never shows `last_updated_at`. Mixed precision ("89.1" next to "88.95"); notes mix 0.975 vs 97.5%, 65k vs 64k.

## 4. Public benchmark catalog (`C`, `H/`)

Catalog: 12 providers, 895 models (36 current), 84 benchmarks, 3,871 scores. Range, direction, duplicates, dates, price math, URLs all clean; ~200 headline numbers match from memory; 6 fetched sources for the 12/17–12/19 additions match except as noted.

1. **V Med** — Wrong "official source" on benchmark definitions: GPQA Diamond and AIME 2026 cite the Z.ai GLM-5.2 blog (2026-06-16), so the benchmarks appear "published" after 100+ scores from 2024. DeepSWE 1.0 cites xAI's Grok 4.5 post. OSWorld 2.1's source is titled "OSWorld 2.0".
2. **V Med** — Two OSWorld 2.1 rows lack Subset/Scoring/Harness labels (`C:3512` muse-glimmer-1-5 32.1, `C:3613` deepseek-v4-1-flash 83.3, subset only in free text). Board mixes partial-credit and binary scoring (Ember 1.1: 75.7 partial / 39.1 binary) — Glimmer's 32.1 likely binary (S).
3. **V Med** — DeepSeek-V4.1-Flash (`C:1834`) mixes 1214 and 1017 snapshot scores (TB 4.1 61.1 is 1214; TB 4.0 42.3, HLE, DeepSWE… are 1017; the 1214 card lists 1017 at 39.2 on TB 4.1). release_date still 2026-09-10; 1214 card's published_at inferred from its name.
4. **V Med** — GPT-6.3 Astra missing VIDEO input (`C:1100`); launch page says audio and video.
5. **V Med** — Helium vs Hydrogen deltas use mismatched setups: Helium card lists Hydrogen at 59.7 / 52.9 (TB 4.1 / TB-Science); catalog keeps 57.0 / 51.4 (`C:3851,3880`) → displays +3.0 / +9.6 instead of +0.3 / +8.1.
6. **V Med** — SimpleQA definition says "without browsing" (`H/benchmarks.py:194`) but the top five rows used search (grok-4-fast 95.0, grok-4-0709 94.0, gpt-4o-search-preview 90.0, glm-4-32b-0414 88.1, gpt-4o-mini-search 88.0); best closed-book is 54.3. CharXiv mixes tool/no-tool rows; o3/o4-mini AIME 2025 used Python.
7. **V Low-Med** — Grok 3 / Grok 3 mini are text-only (`H/xai.py:144,160`) yet have MMMU scores (`:292,:308`).
8. **S Med** — o3-mini (`H/openai_2025.py:619-622`): GPQA 77.0 / Codeforces 2073 match the April o3/o4-mini post, not the cited Jan-31 launch (high effort: 79.7 / 2130); SWE-bench 48.9 equals o1's value. Muse Ember 1.1 FrontierCode 29.7 (`C:3466`) unconfirmed; row is "2.0.1-AA" filed under 2.0.
9. **V Low-Med** — Muse Ember 1.1 cached-input price missing (`C:1480-1482`, source says $0.002/1M).
10. **V Low-Med** — Five current models have zero scores (qwen4-max, glm-5-4, grok-4-20-multi-agent, qwen4-35b-a3b, deepseek-v3-2) — invisible in leaderboards. deepseek-v3-2 (`C:1862`) is "current" though its own note says the pricing page no longer lists it; verified_at 2026-08-15 (>90 days).
11. **V Low** — Release/source date oddities: DeepSeek Coder/LLM release dates are arXiv dates (`H/deepseek.py:217-271`, comments say Oct/Nov 2023); Gemma 3 270M, Qwen2.5-Coder sizes, Gemma 4 12B, Code Llama 70B cite sources older than the model; Gemini 1.0/1.5 "v5" links carry v1 dates (`H/google.py:73-74,88-89`). Claude 3.5 Sonnet (Oct)/3.5 Haiku/3.7 Sonnet context window None (`H/anthropic.py:322`).
12. **S Low** — Tier/price inversions (kimi-k3 mid $3/$15 > kimi-k3-1-pro frontier $2/$10; qwen3-8-27b lite > qwen3-7-plus mid); identical prices glm-5-4/glm-5-3 and grok-4-7/grok-4-6 (copy-paste?). 43 xAI history sources on `spacexsi.com` vs `x.ai` in current catalog. DROP human 96.0 vs paper 96.42.
13. **Low** — Replacement policy inconsistent (Muse Ember stays current beside Ember 1.1; GPT-6.2 Astra archived). AA Intelligence Index, Vals Index, GPQA, BrowseComp filed under general_knowledge. `LAST_VERIFIED_AT` (12-05) no longer latest; three archive dates coexist. gpt-oss weights-only but have `api_model_id`.
14. **V** Validation gaps (`backend/app/model_benchmarks/validation.py`): no verified_at ≥ published_at, no score-source vs benchmark-source date order (would catch #1), no modality-vs-track check (#7), no weights/availability check, no price sanity, FX check never compares USD vs source × rate, `is None` checks at lines 111/179/194/289 unreachable. OSWorld labelling rule lives only in tests, so the catalog serves while tests fail.

## 5. Docs, UI copy, config

High:
1. **V** `docs/user-guide/user-guide.md:36,39` says map "`contexts`"; mapper offers only "Retrieval contexts" (`retrieval_contexts`) and "Trusted context" (`context`).
2. **V** Settings suggests `http://localhost:11434/v1` / `host.docker.internal` (`SettingsPanel.tsx:155,160-164`) but `ALLOW_PRIVATE_ENDPOINTS=false` (default) refuses both with "Endpoint resolves to a private or non-public address". Not documented anywhere.
3. **V** Dataset delete error says "Delete those runs first" (`routers/datasets.py:178,205`); no UI can delete a run.
4. **V** Guide calls the page "Model Benchmarks" (`user-guide.md:74,138-142`); nav says "Public Benchmarks". Private Benchmarks undocumented.
5. **V** Private page says "Owner-run evidence" / "Your own runs of the same benchmarks" (`app/w/[workspace]/private-benchmarks/page.tsx:8,10`); README and code: static repo catalog, same for every user.
6. **V** README frontend checks (`npm test`, `npm run build` in `web`, lines 98-102) can't work: `web` is now a production standalone image.

Medium:
7. Guide screenshots stale (old nav, old benchmark table, old upload form, dev "N" badge); alt text says "score table".
8. Guide says report shows median; UI/HTML show only mean + pass rate.
9. Guide "move to **Configure**" — no such step. GenerateWizard "then save" — no save step (auto-save).
10. Endpoint template placeholders (`{{input}}`, `{{turns}}`, …, `endpoints.py:39-63`) undocumented; default body sends only `{{input}}` even for conversations.
11. `FERNET_KEY` not enforced (`docker-compose.yml:105` defaults empty) → "Save connection" fails with plain 500.
12. Frontend hard-codes 5,000 rows and 51 MB while `.env.example` presents them as tunable.
13. Judge/generator model list fixed to 2025-era IDs (`frontend/lib/model-options.ts:3-22`), no free text.
14. Guide: only answer-relevancy needs embeddings — Semantic Similarity too (embedding-only).
15. "Verifying…" shown for OpenAI/Anthropic keys that are never verified.
16. Raw `static` / `endpoint` / "ingestion" leak into UI and HTML; raw metric keys (`ragas.faithfulness`) in summary cards, table headers, sort, HTML.
17. Size errors don't state limits (50 MiB dataset, 20 MiB / 10 docs); JSON non-array root shows "Could not read this file"; invalid JSON in endpoint headers/body shows raw `SyntaxError`; row errors expose raw exception text (`tasks.py:774,854,883,931,986`, S).
18. Settings inputs have placeholders, no labels (a11y).

Low: `role="tablist"` misuse; vague button names ("HTML", "Remove", `alt="result image"`); "New benchmark" eyebrow on New evaluation; label casing ("LLM Connection" vs sentence case; "EvalHub" vs "AI Evaluation Hub"); plurals ("Generate 1 records", "1 rows"); backend grammar ("needs a input"), leaked field name `endpoint_config`; "Mcp" family label; number formats ("5000" vs "5,000"); README "press Ctrl+C" after `-d`; hard-coded `postgres:postgres` in test URL; `.env.example` omits `JWT_EXPIRE_MINUTES`, `EVALUATION_LEASE_SECONDS`, `WEB_PORT`; `sample_datasets/README.md` in Vietnamese with a table broken by a blank line at line 87; Vietnamese comments in compose/Dockerfile/next.config/globals.css; personal tailnet hostname + LAN IP in `frontend/next.config.ts:9`; unused `frontend_node_modules` volume; model-spec popup titled "Benchmark details" and prints pricing status twice; failed Remove/download silent; `setError(String(reason))` shows "Error: …".

## Suggested order

1. Green the suites: update the 11 stale tests (after deciding archived-config visibility), add the OSWorld labels, rebuild `backend/.venv` from `requirements.txt`, add a startup version guard for deepeval/ragas.
2. Run-score honesty: store scored/errored counts, show them beside mean/pass rate, summarise cancelled/failed runs, grey not green for null `passed`, round the inverted threshold.
3. Agent Loop Detection: fix the description and the default threshold (or document the 0.6 floor).
4. Private catalog: split the mixed-budget results into their own configuration (or relabel), clean stale notes, re-check MathVista and MATH-500 extraction.
5. Public catalog: fix benchmark official sources, DeepSeek-V4.1-Flash snapshot mix, Astra video, Helium/Hydrogen baseline, SimpleQA/CharXiv tool variants; add the missing validation rules.
6. Docs: `contexts` mapping, `ALLOW_PRIVATE_ENDPOINTS`, page names, private page copy, README test commands, screenshots.

## Fix status (2026-12-19)

Fixed on branch `fix/full-system-review`; after the fixes the backend suite passes 818/818 and frontend vitest 270/270, and `tsc`, `next build`, `ruff` and migration `0007` up/down are clean. Each item was re-verified before fixing. Exceptions:

- **Not a bug (verified against sources):** DROP human 96.0 (arXiv abstract), o3-mini values (launch-page chart), DeepSeek-V4.1-Flash rows (each labelled with its snapshot), Muse Ember 1.1 FrontierCode 29.7, CharXiv shared column (documented in its definition), `spacexsi.com` (x.ai redirects there), identical GLM/Grok prices (official pricing pages), Helium vs Hydrogen (each row matches its own card; Helium rows now note Hydrogen's card values), `generation.py` `max_tokens` (LangChain sends `max_completion_tokens`).
- **Skipped, raw run data not in the repo:** MATH-500 65.4, DocVQA item count, identical IFEval loose scores, run dates, raw-data paths and `artifact_url`. MathVista keeps 58.3 with its note corrected and flagged for re-check.
- **Skipped, unverified or an editorial call:** Grok 3 MMMU vs text-only API modality, Claude 3.5/3.7 context windows, DeepSeek Coder release date, Gemini arXiv v5 dates, archiving `deepseek-v3-2` (would leave DeepSeek without a current lite model), Gemini Hydrogen kept current, zero-score current models, screenshot refresh (app not running).
- **Rejected:** a validation rule against private results on archived benchmarks (private re-runs of legacy benchmarks are intended).
