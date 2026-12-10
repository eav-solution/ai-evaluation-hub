# Metric Expansion (Reference, Tool, Conversation) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add ten evaluation metrics (reference correctness, tool arguments, multi-turn RAG and goals) to the hub's metric catalog.

**Architecture:** Each metric is one `_adapter(...)` entry in `backend/app/evals/registry.py`, scored by the shared `score_metric` in `evals/deepeval.py` or `evals/ragas.py`. A conversation turn gains two optional typed fields that are passed through to DeepEval's `Turn`. The frontend reads adapter metadata, so it needs no per-metric code.

**Tech Stack:** Python 3.12, FastAPI, pydantic v2, `deepeval==4.1.0`, `ragas==0.4.3`, pytest. Run backend tests with `backend/.venv/bin/python -m pytest` from `backend/`.

**Spec:** `docs/superpowers/specs/2026-12-10-metric-expansion-reference-and-conversation-design.md`

## Global Constraints

- Do not change `requirements.txt`; stay on `deepeval==4.1.0`, `ragas==0.4.3`.
- The 25 existing adapter keys keep their key, inputs, config and scoring. Only `deepeval.json_correctness` changes, and only its `family` (`text_safety` → `structured`).
- New turn fields are optional; every existing dataset must still validate.
- A sample missing per-turn data a metric needs raises `ValueError` for that sample; never score it 0.
- No `git commit` without the owner's explicit approval. Commit messages end with `Authored-By: EaV Solution <eav782021@gmail.com>` and carry no Co-Authored-By line.
- DeepEval is imported lazily inside functions (import triggers telemetry); keep that.

## Review Focus

1. Conversation with tool turns only on some assistant turns: `tools_called` on a `user` turn must be rejected by validation, not passed to DeepEval. (Task 1)
2. Conversation where assistant turns have `retrieval_context: []` (present but empty): the Turn RAG metrics must raise the same clear error as when it is absent. (Task 3)
3. `pattern_match` with an invalid regex such as `"("`: config validation must reject it before a run starts. (Task 2)
4. `tool_call_f1` on a trace with no `expected_tools`: must raise a clear `ValueError`, not divide by zero or score 1. (Task 4)
5. `exact_match` when `expected_output` is missing: must raise a clear `ValueError` rather than compare against `None`. (Task 3)

---

### Task 1: Per-turn retrieval context and tool calls

**Files:**
- Modify: `backend/app/evals/samples.py` (`ConversationTurn`)
- Modify: `backend/app/evals/deepeval.py` (`_deepeval_turns`)
- Test: `backend/tests/test_samples.py`, `backend/tests/test_metric_adapters.py`

**Interfaces:**
- Produces: `ConversationTurn.retrieval_context: list[str] | None = None`, `ConversationTurn.tools_called: list[ToolCall] = []`. `_deepeval_turns(sample)` returns DeepEval `Turn`s carrying `retrieval_context` and `tools_called` (converted with the existing `_deepeval_tool_call`).

- [ ] **Step 1: Write failing tests**

In `test_samples.py`:

```python
def test_conversation_turn_accepts_optional_context_and_tools():
    sample = ConversationSample.model_validate({"turns": [
        {"role": "user", "content": "Refund policy?"},
        {"role": "assistant", "content": "30 days.",
         "retrieval_context": ["Refunds within 30 days."],
         "tools_called": [{"name": "search", "arguments": {"q": "refund"}}]},
    ]})
    assert sample.turns[0].retrieval_context is None
    assert sample.turns[0].tools_called == []
    assert sample.turns[1].retrieval_context == ["Refunds within 30 days."]
    assert sample.turns[1].tools_called[0].name == "search"


@pytest.mark.parametrize("field,value", [
    ("retrieval_context", ["x"]),
    ("tools_called", [{"name": "search"}]),
])
def test_only_assistant_turns_may_carry_context_or_tools(field, value):
    with pytest.raises(ValidationError, match="assistant"):
        ConversationSample.model_validate({"turns": [
            {"role": "user", "content": "hi", field: value},
            {"role": "assistant", "content": "hello"},
        ]})
```

In `test_metric_adapters.py`:

```python
def test_deepeval_turns_carry_context_and_tools():
    from app.evals.deepeval import _deepeval_turns
    sample = ConversationSample.model_validate({"turns": [
        {"role": "user", "content": "Refund policy?"},
        {"role": "assistant", "content": "30 days.",
         "retrieval_context": ["Refunds within 30 days."],
         "tools_called": [{"name": "search", "arguments": {"q": "refund"}}]},
    ]})
    user, assistant = _deepeval_turns(sample)
    assert user.retrieval_context is None and not user.tools_called
    assert assistant.retrieval_context == ["Refunds within 30 days."]
    assert assistant.tools_called[0].name == "search"
    assert assistant.tools_called[0].input_parameters == {"q": "refund"}
```

- [ ] **Step 2: Run, expect FAIL** — `pytest tests/test_samples.py tests/test_metric_adapters.py -k "context_and_tools or only_assistant" -q` (extra fields forbidden).
- [ ] **Step 3: Implement.** Add the two fields to `ConversationTurn` with a `model_validator(mode="after")` raising `ValueError("Only assistant turns may carry retrieval_context or tools_called")`. `ToolCall` is defined above `ConversationTurn` already. Pass both to `Turn(...)` in `_deepeval_turns` (`tools_called=... or None`).
- [ ] **Step 4: Run, expect PASS**; then `pytest tests/test_samples.py tests/test_agent_normalizers.py tests/test_metric_adapters.py -q` all pass.

---

### Task 2: Config models, ten registry entries, metric info

**Files:**
- Modify: `backend/app/evals/base.py` (new config models)
- Modify: `backend/app/evals/registry.py` (ten `_adapter` entries; `json_correctness` family)
- Modify: `backend/app/evals/metric_info.py` (ten `METRIC_INFO` entries)
- Test: `backend/tests/test_metric_contract.py`, `backend/tests/test_metric_config.py`

**Interfaces:**
- Produces config models in `base.py`:
  - `FactualCorrectnessConfig(MetricConfig)`: `mode: Literal["f1", "precision", "recall"] = "f1"`.
  - `ExactMatchConfig(MetricConfig)`: `threshold: float = 1.0` (0–1).
  - `PatternMatchConfig(MetricConfig)`: `pattern: str` (min_length 1, max_length 2000, validator `re.compile` → `ValueError("pattern is not a valid regular expression")`), `ignore_case: bool = False`, `threshold: float = 1.0`.
  - `TurnRagConfig(DeepEvalMetricConfig)`: `window_size: int = 10` (1–100).
- Produces registry keys (key, display name, category, family, `requires`, resources, config, sample_kind):

| Key | Display name | cat / family | requires | resources | config | sample_kind |
|---|---|---|---|---|---|---|
| `ragas.factual_correctness` | Factual Correctness | rag / generation | `expected_output` | judge | `FactualCorrectnessConfig` | single_turn |
| `deepeval.exact_match` | Exact Match | general / structured | `expected_output` | none (`set()`) | `ExactMatchConfig` | single_turn |
| `deepeval.pattern_match` | Pattern Match | general / structured | — | none | `PatternMatchConfig` | single_turn |
| `deepeval.argument_correctness` | Argument Correctness | agentic / tools | `tools_called` | judge | default | agent_trace |
| `ragas.tool_call_f1` | Tool Call F1 | agentic / tools | `tools_called`, `expected_tools` | none | `MetricConfig` | agent_trace |
| `deepeval.step_efficiency` | Step Efficiency | agentic / trace | `agent_trace` | judge | default | agent_trace |
| `deepeval.turn_faithfulness` | Turn Faithfulness | rag / conversational | `turns` | judge | `TurnRagConfig` | conversation |
| `deepeval.turn_contextual_relevancy` | Turn Contextual Relevancy | rag / conversational | `turns` | judge | `TurnRagConfig` | conversation |
| `deepeval.knowledge_retention` | Knowledge Retention | general / conversational | `turns` | judge | default | conversation |
| `deepeval.goal_accuracy` | Goal Accuracy | agentic / conversational | `turns` | judge | default | conversation |

- Each new key has a `METRIC_INFO` entry in the existing shape (meaning, `higher_is_better`, 3 calculation steps, formula, 2 examples, 2 tips, `required_data`). `ragas.tool_call_f1`'s meaning must state that tool name and arguments are matched exactly. The two Turn RAG entries list `turns[].retrieval_context` in `required_data`.

- [ ] **Step 1: Write failing tests.** In `test_metric_contract.py` extend the expected catalog map (`test_current_metric_capability_metadata_matches_the_approved_catalog`) and the key-count constant (`PHASE_5_KEYS`) with the ten rows above, change `json_correctness` to `("general", "structured")`, and add:

```python
def test_reference_and_tool_metrics_need_no_judge_when_deterministic():
    for key in ("deepeval.exact_match", "deepeval.pattern_match", "ragas.tool_call_f1"):
        assert METRICS[key].resources({}) == frozenset()
    assert METRICS["ragas.factual_correctness"].resources({}) == frozenset({"judge"})
```

(Use whatever accessor the existing tests in that file use for resources.) In `test_metric_config.py`:

```python
def test_new_metric_configs_validate():
    assert METRICS["ragas.factual_correctness"].validate_config({})["mode"] == "f1"
    assert METRICS["deepeval.exact_match"].validate_config({})["threshold"] == 1.0
    assert METRICS["deepeval.turn_faithfulness"].validate_config({})["window_size"] == 10
    ok = METRICS["deepeval.pattern_match"].validate_config({"pattern": r"^\d{4}$"})
    assert ok["ignore_case"] is False and ok["threshold"] == 1.0
    for bad in ({}, {"pattern": "("}, {"pattern": ""}):
        with pytest.raises(ValueError):
            METRICS["deepeval.pattern_match"].validate_config(bad)
    with pytest.raises(ValueError):
        METRICS["ragas.factual_correctness"].validate_config({"mode": "bleu"})
```

(Match the existing config-validation call used in that file.)

- [ ] **Step 2: Run, expect FAIL** (`KeyError` on new keys).
- [ ] **Step 3: Implement** the config models, registry entries and info entries. `_adapter` picks `DeepEvalMetricConfig` for deepeval keys by default; pass `config_model` explicitly for the four custom ones and `MetricConfig` for `ragas.tool_call_f1`.
- [ ] **Step 4: Run, expect PASS** — `pytest tests/test_metric_contract.py tests/test_metric_config.py tests/test_metrics.py -q`. Fix any test in `test_metrics.py` that pins the catalog size or the `text_safety` family of `json_correctness`.

---

### Task 3: DeepEval scoring for the eight DeepEval metrics

**Files:**
- Modify: `backend/app/evals/deepeval.py` (`_make_metric`, `_test_case`)
- Test: `backend/tests/test_metric_adapters.py`

**Interfaces:**
- Consumes: Task 1 turns; Task 2 config keys.
- Produces: `score_metric(name, row, judge, config)` works for `exact_match`, `pattern_match`, `argument_correctness`, `step_efficiency`, `turn_faithfulness`, `turn_contextual_relevancy`, `knowledge_retention`, `goal_accuracy`.

Decisions:
- `deterministic_names` gains `exact_match`, `pattern_match` (no judge required).
- Constructors: `ExactMatchMetric(threshold=options.get("threshold", 1.0))`; `PatternMatchMetric(pattern=options["pattern"], ignore_case=options.get("ignore_case", False), threshold=options.get("threshold", 1.0))`; `ArgumentCorrectnessMetric(**reasoned)`; `StepEfficiencyMetric(**reasoned)`; `TurnFaithfulnessMetric(window_size=options.get("window_size", 10), **reasoned)`; same for `TurnContextualRelevancyMetric`; `KnowledgeRetentionMetric(**reasoned)`; `GoalAccuracyMetric(**reasoned)`.
- `_test_case` guards, raised before building the test case:
  - `turn_faithfulness` / `turn_contextual_relevancy`: no assistant turn with a non-empty `retrieval_context` → `ValueError("<Display name> needs retrieval_context on at least one assistant turn")`.
  - `exact_match` with `expected_output is None` → `ValueError("Exact match needs an expected output")`.
  - `argument_correctness` with empty `tools_called` → `ValueError("Argument correctness needs at least one called tool")`.
- `ExactMatchMetric` and `PatternMatchMetric` have no `model`; `usage_snapshot(getattr(metric, "model", None))` already handles that. Confirm their `measure` accepts the `_show_indicator` / `_log_metric_to_confident` kwargs; if not, call `measure(test_case)` for those two.

- [ ] **Step 1: Write failing tests**, following the fake-metric style of `test_deepeval_conversation_constructors_map_validated_config` and `test_deepeval_agentic_metric_constructors_use_validated_config`:

```python
def test_new_deepeval_constructors_map_config(monkeypatch): ...
    # asserts the kwargs above for each of the eight metrics, including
    # window_size=10 default and pattern/ignore_case/threshold pass-through

def test_exact_and_pattern_match_score_without_a_judge():
    row = SingleTurnSample(input="q", actual_output="AB-1234", expected_output="AB-1234")
    assert score_metric("exact_match", row, None, {}).score == 1.0
    miss = SingleTurnSample(input="q", actual_output="AB-1234", expected_output="AB-9999")
    assert score_metric("exact_match", miss, None, {}).passed is False
    assert score_metric("pattern_match", row, None, {"pattern": r"^[A-Z]{2}-\d{4}$"}).score == 1.0
    assert score_metric("pattern_match", row, None, {"pattern": r"^\d+$"}).passed is False

@pytest.mark.parametrize("name", ["turn_faithfulness", "turn_contextual_relevancy"])
@pytest.mark.parametrize("context", [None, []])
def test_turn_rag_metrics_fail_the_row_without_turn_context(monkeypatch, name, context): ...
    # pytest.raises(ValueError, match="retrieval_context on at least one assistant turn")

def test_exact_match_needs_expected_output(): ...      # match="needs an expected output"
def test_argument_correctness_needs_called_tools(monkeypatch): ...  # match="at least one called tool"
def test_new_judged_metrics_require_judge(): ...       # the six judged names, judge=None → ValueError "requires a judge"
```

- [ ] **Step 2: Run, expect FAIL** (`Unknown DeepEval metric`).
- [ ] **Step 3: Implement** per the decisions above.
- [ ] **Step 4: Run, expect PASS** — `pytest tests/test_metric_adapters.py -q`.

---

### Task 4: Ragas scoring for Factual Correctness and Tool Call F1

**Files:**
- Modify: `backend/app/evals/ragas.py`
- Test: `backend/tests/test_metric_adapters.py`

**Interfaces:**
- Produces: `ragas.score_metric` handles `factual_correctness` and `tool_call_f1`; its `judge` parameter becomes `JudgeConfig | None`.

Decisions:
- `factual_correctness`: `FactualCorrectness(llm, mode=config.get("mode", "f1"))`, scored with `response=row.actual_output, reference=row.expected_output`; raise `ValueError("Factual correctness needs an expected output")` when it is `None`.
- `tool_call_f1`: `ToolCallF1()` needs no LLM, so build it without calling `ragas_llm`. Inputs from an `AgentTraceSample`: `user_input=[HumanMessage(content=row.input), AIMessage(content=row.actual_output, tool_calls=[ToolCall(name=t.name, args=t.arguments) ...])]`, `reference_tool_calls=[ToolCall(name=t.name, args=t.arguments) for t in row.expected_tools]` (types from `ragas.messages`). Raise `ValueError("Tool Call F1 needs at least one expected tool")` when `expected_tools` is empty.
- Refactor the per-metric kwargs dict so it is built lazily for the requested metric only (it currently reads `row.retrieval_contexts` for every metric, which an `AgentTraceSample` lacks).
- No LLM → `usage_snapshot(None)` path: usage and cost stay empty.

- [ ] **Step 1: Write failing tests**

```python
def test_tool_call_f1_scores_trace_without_a_judge():
    def trace(called):
        return AgentTraceSample.model_validate({
            "input": "Weather in Hanoi?", "actual_output": "Sunny.",
            "agent_trace": [{"type": "tool", "name": "get_weather"}],
            "tools_called": called,
            "expected_tools": [{"name": "get_weather", "arguments": {"city": "Hanoi"}}],
        })
    exact = score_metric("tool_call_f1", trace([{"name": "get_weather", "arguments": {"city": "Hanoi"}}]), None, {})
    assert exact.metric == "ragas.tool_call_f1" and exact.score == 1.0
    wrong_args = score_metric("tool_call_f1", trace([{"name": "get_weather", "arguments": {"city": "Hue"}}]), None, {})
    assert wrong_args.score == 0.0
    assert score_metric("tool_call_f1", trace([]), None, {"threshold": 0.5}).passed is False

def test_tool_call_f1_needs_expected_tools(): ...        # match="at least one expected tool"
def test_factual_correctness_maps_fields_and_mode(monkeypatch): ...
    # fake FactualCorrectness records (llm, mode) and score kwargs;
    # asserts mode="recall" pass-through, response/reference mapping, metric == "ragas.factual_correctness"
def test_factual_correctness_needs_expected_output(monkeypatch): ...  # match="needs an expected output"
```

- [ ] **Step 2: Run, expect FAIL.**
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run, expect PASS** — `pytest tests/test_metric_adapters.py -q`.

---

### Task 5: Presets, sample datasets, docs, upstream contract

**Files:**
- Modify: `backend/app/evals/presets.py`
- Modify: `backend/tests/test_metrics.py`, `backend/tests/test_metric_upstream_contract.py`
- Create: `sample_datasets/rag/generation/ragas_factual_correctness.csv`, `sample_datasets/general/structured/deepeval_exact_match.csv`, `sample_datasets/general/structured/deepeval_pattern_match.csv`, `sample_datasets/agentic/tools/deepeval_argument_correctness.json`, `sample_datasets/agentic/tools/ragas_tool_call_f1.json`, `sample_datasets/agentic/trace/deepeval_step_efficiency.json`, `sample_datasets/rag/conversational/deepeval_turn_faithfulness.json`, `sample_datasets/rag/conversational/deepeval_turn_contextual_relevancy.json`, `sample_datasets/general/conversational/deepeval_knowledge_retention.json`, `sample_datasets/agentic/conversational/deepeval_goal_accuracy.json`
- Move: `sample_datasets/general/text_safety/deepeval_json_correctness.csv` → `sample_datasets/general/structured/` (with `git mv`)
- Modify: `sample_datasets/README.md`, `README.md` (metric count / list, if stated)

**Interfaces:**
- Produces presets: `rag_chatbot` (display "RAG chatbot", category `rag`, `mode_hint` `static`, keys `deepeval.turn_faithfulness`, `deepeval.turn_contextual_relevancy`, `deepeval.knowledge_retention`) and `tool_use` (display "Tool use", category `agentic`, `static`, keys `deepeval.tool_correctness`, `deepeval.argument_correctness`, `ragas.tool_call_f1`).

- [ ] **Step 1: Write failing tests.** In `test_metrics.py` assert both presets exist with exactly those keys. In `test_metric_upstream_contract.py` add `FactualCorrectness`, `ToolCallF1` to `ragas_names` and the eight DeepEval class names to `deepeval_names`. Add a test that every sample dataset file for a new metric parses into its sample kind: load each new file with the same loader/normalizer path existing sample-dataset tests use (if none exists, validate JSON rows with `EvaluationSample` via `TypeAdapter` after adding `"kind"`), 3–5 rows each, mixing passing and failing cases.
- [ ] **Step 2: Run, expect FAIL.**
- [ ] **Step 3: Implement** presets, datasets (same column/field naming as the neighbouring files in each folder), README rows.
- [ ] **Step 4: Run, expect PASS** — `pytest tests/test_metrics.py tests/test_metric_upstream_contract.py -q`.

---

### Task 6: Whole-suite verification and live check

- [ ] **Step 1:** `cd backend && .venv/bin/python -m pytest -q` → all pass.
- [ ] **Step 2:** `cd frontend && npx tsc --noEmit && npx vitest run` → all pass (frontend untouched; confirms no fixture pinned the old family/count).
- [ ] **Step 3:** With the stack running (`docker compose up`), `GET /api/metrics` lists 35 metrics including the ten new keys and a `structured` family; `GET /api/metrics/presets` (or the route the wizard uses) lists `rag_chatbot` and `tool_use`.
- [ ] **Step 4:** In the browser at `http://localhost:3000`, open New Run → metric step: the Structured family shows Exact Match, Pattern Match, JSON Correctness; Pattern Match shows `pattern` and `ignore_case` inputs.
- [ ] **Step 5:** Run the two judge-free single-turn metrics end to end on `sample_datasets/general/structured/deepeval_exact_match.csv` and confirm scores appear in the report. Judged metrics are covered by unit tests only unless a judge connection is configured locally; report which were and were not exercised live.
- [ ] **Step 6:** Ask the owner before committing.
