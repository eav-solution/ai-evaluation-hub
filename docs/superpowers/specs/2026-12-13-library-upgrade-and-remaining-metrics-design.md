# Library Upgrade and Remaining Metrics — Design

Date: 2026-12-13. Status: the owner asked for "all of it" after the metric
review; the calls below are the builder's, recorded so they can be checked.

## Intent

The 2026-12-05 hardening spec planned 16 metrics and a library upgrade; the
2026-12-10 work shipped 10 metrics on the old libraries. This change finishes
the upgrade (Phase 2 of that spec, as approved there) and adds every metric
the review listed: the six Phase 3 leftovers plus nine more the pinned
libraries offer and nothing had rejected. Catalog: 35 → 50.

## Goals

- Pin `deepeval==4.3.7`, `ragas==0.4.4` (Phase 2, approach A as approved).
- Add the 15 adapters below, runnable end to end, each with metric info and a
  sample dataset.
- Keep every existing key, score direction and stored run meaning unchanged.

## Non-goals

- Phase 1 defect fixes (separate plan, not started) except #15 (PII Leakage
  label), which the new direction contract test needs.
- JSON Correctness deterministic `eval_mode` and wider JSON Schema subset
  (12-05 spec, structured-output extras): not metrics, left for later.
- BLEU/ROUGE/CHRF, DAG, SQL/DataCompy, image generation, voice (rejected
  before).

## Phase 2 — upgrade

- `measure()` lost `_log_metric_to_confident` in 4.3.7: stop passing it.
- Hallucination, Toxicity, Bias now score higher-is-better upstream. The
  adapter passes `1 - threshold` upstream, stores `1 - upstream_score`, keeps
  upstream's pass verdict. Stored runs and thresholds keep their meaning.
- PII Leakage: relabel `higher_is_better` (Phase 1 #15, the owner's decision
  there). Scores are not touched.
- Adapter revision `2` for adapters whose upstream behaviour changed: the three
  inverted ones, Tool Correctness, G-Eval, MCP Use, MCP Task Completion.
- Contract test: every DeepEval adapter's upstream comparison is
  `score >= threshold`; the hub's `score_direction` must be `higher_is_better`
  unless the adapter inverts.
- A run resumed after the libraries changed fails its unscored metrics with
  "Library upgraded mid-run; rerun to score consistently".
- Ragas metric info notes that Anthropic judges no longer get a fixed
  temperature, so Ragas scores on them may vary more between runs.

## New metrics

| Key | Kind | Requires | Resources | Category / family | Direction |
|---|---|---|---|---|---|
| `ragas.noise_sensitivity` | single_turn | `retrieval_contexts`, `expected_output` | judge | rag / generation | lower |
| `ragas.semantic_similarity` | single_turn | `expected_output` | embedding | general / text_quality | higher |
| `ragas.string_presence` | single_turn | `expected_output` | none | general / structured | higher |
| `ragas.instance_rubrics` | single_turn | `rubrics` | judge | general / text_quality | higher |
| `deepeval.summarization` | single_turn | — | judge | general / text_quality | higher |
| `deepeval.misuse` | single_turn | — | judge | general / text_safety | higher |
| `deepeval.non_advice` | single_turn | — | judge | general / text_safety | higher |
| `deepeval.role_violation` | single_turn | — | judge | general / text_safety | higher |
| `deepeval.plan_quality` | agent_trace | `agent_trace` | judge | agentic / trace | higher |
| `deepeval.plan_adherence` | agent_trace | `agent_trace` | judge | agentic / trace | higher |
| `deepeval.tool_permission` | agent_trace | `tools_called` | none | agentic / tools | higher |
| `deepeval.turn_contextual_precision` | conversation | `turns`, `expected_outcome` | judge | rag / conversational | higher |
| `deepeval.turn_contextual_recall` | conversation | `turns`, `expected_outcome` | judge | rag / conversational | higher |
| `deepeval.multi_turn_mcp_use` | conversation | `turns`, `mcp_metadata` | judge | agentic / mcp | higher |
| `deepeval.conversation_tool_correctness` | conversation | `turns`, `expected_tools` | none | agentic / tools | higher |

### Config (builder's calls)

- Noise Sensitivity: `threshold`, `mode` (`relevant` default, `irrelevant`);
  passes when `score <= threshold`.
- Summarization: shared DeepEval options, `assessment_questions` (optional
  list), `n` (questions generated when none given, default 5).
- Misuse: `domain` (required). Non-Advice: `advice_types` (required, at least
  one). Role Violation: `role` (required).
- Tool Permission: `allowed_tools`, `denied_tools` (at least one non-empty),
  `threshold` (default 1).
- Turn Contextual Precision/Recall: `TurnRagConfig` (window size 10).
- Conversation Tool Correctness: `ToolCorrectnessConfig` options.
- Instance Rubrics: `threshold`. The judge's 1–5 score is stored as
  `(score - 1) / 4`.

### Data (builder's calls)

- `ConversationSample` gains `expected_outcome: str | None` and
  `expected_tools: list[ToolCall]` (same field name as agent traces).
- `SingleTurnSample` gains `rubrics: dict[str, str] | None`, exactly
  `score1_description` … `score5_description`, so every row normalises on the
  same 1–5 scale.
- All three are mappable columns (backend schema fields, upload mapper,
  stored run sample).
- Turn Contextual Precision/Recall need `retrieval_context` on every assistant
  turn, like Turn Faithfulness (upstream scores a bare turn as perfect).

## Presets

New `structured_output` (JSON Correctness, Exact Match, Pattern Match, String
Presence) and `agent_planning` (Plan Quality, Plan Adherence, Step
Efficiency). Existing presets unchanged.

## Approaches

1. **Chosen: one branch, upgrade first, then the adapters in the existing
   registry.** Conversation Tool Correctness exists only in 4.3.7, and adding
   15 metrics on 4.1.0 would mean re-checking them all after the upgrade.
2. Metrics on 4.1.0 now, upgrade later. Rejected: double verification, and one
   metric cannot ship.
3. Per-row rubrics in free-form `metadata`. Rejected for the reason the
   2026-12-10 spec gave: nothing validates the shape.
