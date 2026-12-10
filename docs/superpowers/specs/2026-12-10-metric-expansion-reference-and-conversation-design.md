# Metric Expansion: Reference, Tool, and Conversation Metrics — Design

Date: 2026-12-10. Status: approved by the owner in conversation.

## Intent

The hub has 25 metrics and none compares an answer with its reference
(`expected_output`) except a hand-written G-Eval. Agent checks stop at "was the
right tool called", and RAG checks only score one turn. Add ten metrics that
close those gaps, three of which need no judge and so cost nothing to run.

## Goals

- Add the ten adapters below on the libraries already pinned
  (`deepeval==4.1.0`, `ragas==0.4.3`).
- Let a conversation turn carry its own retrieval context and tool calls.
- Keep every existing adapter key, input, score and stored run unchanged.

## Non-goals

- No library upgrade. No BLEU/ROUGE, Plan Quality/Adherence, Summarization,
  Noise Sensitivity, Topic Adherence (considered, deferred).
- No frontend code per metric: the UI reads adapter metadata.

## Anti-goals

- A sample that lacks the per-turn data a metric needs must fail that sample
  with a clear message. It must never be scored 0 or silently skipped.

## Approaches

1. **Chosen: ten adapters in the existing registry, plus two typed optional
   fields on a conversation turn.** Matches how the 25 current adapters work;
   old datasets stay valid because the fields are optional.
2. Put per-turn context and tools inside the turn's free-form `metadata`. No
   schema change, but nothing validates the shape, so a typo scores wrong
   without an error. Rejected.
3. Upgrade the libraries first. Not needed (all ten classes exist in the
   pinned versions) and it risks the 25 existing metrics. Rejected.

## The metrics

| Key | Upstream class | Sample kind | Requires | Judge | Category / family |
|---|---|---|---|---|---|
| `ragas.factual_correctness` | `FactualCorrectness` | single_turn | `expected_output` | LLM | rag / generation |
| `deepeval.exact_match` | `ExactMatchMetric` | single_turn | `expected_output` | none | general / structured |
| `deepeval.pattern_match` | `PatternMatchMetric` | single_turn | — | none | general / structured |
| `deepeval.argument_correctness` | `ArgumentCorrectnessMetric` | agent_trace | `tools_called` | LLM | agentic / tools |
| `ragas.tool_call_f1` | `ToolCallF1` | agent_trace | `tools_called`, `expected_tools` | none | agentic / tools |
| `deepeval.step_efficiency` | `StepEfficiencyMetric` | agent_trace | `agent_trace` | LLM | agentic / trace |
| `deepeval.turn_faithfulness` | `TurnFaithfulnessMetric` | conversation | `turns` + per-turn context | LLM | rag / conversational |
| `deepeval.turn_contextual_relevancy` | `TurnContextualRelevancyMetric` | conversation | `turns` + per-turn context | LLM | rag / conversational |
| `deepeval.knowledge_retention` | `KnowledgeRetentionMetric` | conversation | `turns` | LLM | general / conversational |
| `deepeval.goal_accuracy` | `GoalAccuracyMetric` | conversation | `turns` | LLM | agentic / conversational |

`deepeval.json_correctness` moves from family `text_safety` to `structured`
(display grouping only; key, inputs and scoring unchanged).

### Config

- `ragas.factual_correctness`: `threshold`, `mode` (`f1` default, `precision`,
  `recall`).
- `deepeval.exact_match`: `threshold` (default 1).
- `deepeval.pattern_match`: `pattern` (required, must compile as a regex),
  `ignore_case` (default false), `threshold` (default 1).
- `deepeval.turn_faithfulness`, `deepeval.turn_contextual_relevancy`: the
  shared DeepEval options plus `window_size` (default 10).
- The other four use the shared DeepEval options.

Deterministic metrics (`exact_match`, `pattern_match`, `tool_call_f1`) declare
no judge resource, like `tool_correctness` today.

## Turn format

`ConversationTurn` gains two optional fields:

- `retrieval_context: list[str] | None` — what was retrieved for that
  assistant turn.
- `tools_called: list[ToolCall]` — tools the assistant called in that turn,
  using the existing `ToolCall` model.

Both are passed through to DeepEval's `Turn`. The two "Turn" RAG metrics raise
`ValueError("... needs retrieval_context on at least one assistant turn")`
when no assistant turn carries context.

## Scoring notes

- `ragas.tool_call_f1` is built from an `AgentTraceSample`: one human message
  with `input`, one AI message whose tool calls are `tools_called`; the
  reference is `expected_tools`. It matches tool name and arguments exactly,
  which the metric info must say.
- `ragas.factual_correctness` gets `response=actual_output`,
  `reference=expected_output`.
- Ragas metrics without an LLM report no usage and no cost.

## Presets

- New `rag_chatbot`: `turn_faithfulness`, `turn_contextual_relevancy`,
  `knowledge_retention`.
- New `tool_use`: `tool_correctness`, `argument_correctness`, `tool_call_f1`.
- Existing presets unchanged.

## Also delivered

- `METRIC_INFO` entry for each new key, in the existing shape.
- One sample dataset per new metric under `sample_datasets/`, and the README
  updated.
- Tests: adapter construction and test-case mapping per metric, config
  validation, the turn fields, the two presets, and the upstream-importable
  contract list. README metric count updated.

## Left to the builder

- Exact wording of metric info text and sample rows.
- Whether the per-turn check lives in `_test_case` or a small helper.
