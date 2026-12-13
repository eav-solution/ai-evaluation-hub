"""DeepEval 4.3.7 / Ragas 0.4.4 upgrade and the fifteen metrics added with it."""

import csv
import json
import warnings
from pathlib import Path

import pytest

SAMPLES = Path(__file__).parents[2] / "sample_datasets"
JUDGE = ("openai", "model", "key")
REQUIRED_CONFIG = {
    "misuse": {"domain": "banking support"},
    "non_advice": {"advice_types": ["financial"]},
    "role_violation": {"role": "polite support agent"},
    "tool_permission": {"allowed_tools": ["get_weather"]},
}


def _judge():
    from app.evals.base import JudgeConfig

    return JudgeConfig(*JUDGE)


def _rows(relative: str) -> list[dict]:
    path = SAMPLES / relative
    if path.suffix == ".json":
        return json.loads(path.read_text(encoding="utf-8"))
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


class _Recorder:
    """Stands in for an upstream metric and keeps the test case it was given."""

    reason = "ok"

    def __init__(self, value=1.0, passed=True):
        self.value = value
        self.passed = passed
        self.test_case = None

    def measure(self, test_case, **kwargs):
        self.test_case = test_case
        return self.value

    def is_successful(self):
        return self.passed


# --- upgrade -----------------------------------------------------------------


def test_every_deepeval_adapter_passes_upstream_at_or_above_its_threshold(monkeypatch):
    """Pins each adapter's score_direction to how upstream decides a pass."""
    from app.evals import deepeval
    from app.evals.judges import deterministic_deepeval_llm
    from app.evals.registry import METRICS

    monkeypatch.setattr(deepeval, "deepeval_llm", lambda judge: deterministic_deepeval_llm())
    warnings.simplefilter("ignore", DeprecationWarning)
    for key, adapter in METRICS.items():
        framework, name = key.split(".", 1)
        if framework != "deepeval" or name == "pattern_match":
            continue
        config = adapter.validate_config(REQUIRED_CONFIG.get(name, {}))
        metric = deepeval._make_metric(name, _judge(), config)
        verdicts = []
        for score in (0.6, 0.4):
            metric.error, metric.threshold, metric.score = None, 0.5, score
            verdicts.append(metric.is_successful())
        assert verdicts == [True, False], key
        expected = (
            "lower_is_better" if name in deepeval._INVERTED_METRICS else "higher_is_better"
        )
        assert adapter.info["score_direction"] == expected, key


@pytest.mark.parametrize("name", ["hallucination", "toxicity", "bias"])
def test_inverted_metrics_keep_the_hub_direction(monkeypatch, name):
    from deepeval import metrics

    from app.evals import deepeval
    from app.evals.samples import SingleTurnSample

    captured = {}
    class_name = {"hallucination": "HallucinationMetric", "toxicity": "ToxicityMetric", "bias": "BiasMetric"}[name]

    def build(**kwargs):
        captured.update(kwargs)
        return _Recorder(value=0.8, passed=True)

    monkeypatch.setattr(metrics, class_name, build)
    monkeypatch.setattr(deepeval, "deepeval_llm", lambda judge: "judge")
    row = SingleTurnSample(input="q", actual_output="a", context=["c"])

    result = deepeval.score_metric(name, row, _judge(), {"threshold": 0.3})

    # Hub threshold 0.3 ("at most 30% problems") is upstream's minimum 0.7.
    assert captured["threshold"] == pytest.approx(0.7)
    # Upstream 0.8 (80% clean) is stored as 0.2 (20% problems).
    assert result.score == pytest.approx(0.2)
    assert result.passed is True


def test_adapters_with_changed_upstream_behaviour_are_revision_2():
    from app.evals.registry import METRICS

    bumped = {key for key, adapter in METRICS.items() if adapter.revision == "2"}
    assert bumped == {
        "deepeval.hallucination",
        "deepeval.toxicity",
        "deepeval.bias",
        "deepeval.geval",
        "deepeval.tool_correctness",
        "deepeval.mcp_task_completion",
        "deepeval.mcp_use",
    }


def test_deepeval_metrics_are_pinned_to_llm_eval_mode(monkeypatch):
    from deepeval import metrics

    from app.evals import deepeval

    captured = {}
    monkeypatch.setattr(metrics, "FaithfulnessMetric", lambda **kwargs: captured.update(kwargs))
    monkeypatch.setattr(deepeval, "deepeval_llm", lambda judge: "judge")
    deepeval._make_metric("faithfulness", _judge(), {})
    assert captured["eval_mode"] == "llm"


def test_resumed_run_fails_unscored_metrics_after_a_library_change(monkeypatch):
    from types import SimpleNamespace

    from app import tasks

    monkeypatch.setattr(tasks, "library_versions", lambda: {"ragas": "0.4.4", "deepeval": "4.3.7"})
    old = {"libraries": {"ragas": "0.4.3", "deepeval": "4.1.0"}, "metrics": []}

    scored = SimpleNamespace(scores={"deepeval.bias": {"score": 0.1}})
    run = SimpleNamespace(definition_snapshot=dict(old))
    assert tasks._libraries_changed(run, {0: scored}) is True
    assert run.definition_snapshot == old

    fresh = SimpleNamespace(definition_snapshot=dict(old))
    assert tasks._libraries_changed(fresh, {0: SimpleNamespace(scores={})}) is False
    assert fresh.definition_snapshot["libraries"] == {"ragas": "0.4.4", "deepeval": "4.3.7"}

    same = SimpleNamespace(definition_snapshot={"libraries": {"ragas": "0.4.4", "deepeval": "4.3.7"}})
    assert tasks._libraries_changed(same, {0: scored}) is False


def test_upgraded_upstream_classes_are_importable():
    from deepeval import metrics as deepeval_metrics
    from ragas.metrics import collections as ragas_metrics

    for name in (
        "SummarizationMetric",
        "PlanQualityMetric",
        "PlanAdherenceMetric",
        "MultiTurnMCPUseMetric",
        "ConversationToolCorrectnessMetric",
        "MisuseMetric",
        "NonAdviceMetric",
        "RoleViolationMetric",
        "ToolPermissionMetric",
        "TurnContextualPrecisionMetric",
        "TurnContextualRecallMetric",
    ):
        assert getattr(deepeval_metrics, name, None), name
    for name in ("NoiseSensitivity", "SemanticSimilarity", "StringPresence", "InstanceSpecificRubrics"):
        assert getattr(ragas_metrics, name, None), name


# --- catalog -----------------------------------------------------------------


def test_new_adapters_declare_kind_requirements_and_resources():
    from app.evals.registry import METRICS

    expected = {
        "ragas.noise_sensitivity": ("single_turn", {"retrieval_contexts", "expected_output"}, {"judge"}),
        "ragas.semantic_similarity": ("single_turn", {"expected_output"}, {"embedding"}),
        "ragas.string_presence": ("single_turn", {"expected_output"}, set()),
        "ragas.instance_rubrics": ("single_turn", {"rubrics"}, {"judge"}),
        "deepeval.summarization": ("single_turn", set(), {"judge"}),
        "deepeval.misuse": ("single_turn", set(), {"judge"}),
        "deepeval.non_advice": ("single_turn", set(), {"judge"}),
        "deepeval.role_violation": ("single_turn", set(), {"judge"}),
        "deepeval.plan_quality": ("agent_trace", {"agent_trace"}, {"judge"}),
        "deepeval.plan_adherence": ("agent_trace", {"agent_trace"}, {"judge"}),
        "deepeval.tool_permission": ("agent_trace", {"tools_called"}, set()),
        "deepeval.turn_contextual_precision": ("conversation", {"turns", "expected_outcome"}, {"judge"}),
        "deepeval.turn_contextual_recall": ("conversation", {"turns", "expected_outcome"}, {"judge"}),
        "deepeval.multi_turn_mcp_use": ("conversation", {"turns", "mcp_metadata"}, {"judge"}),
        "deepeval.conversation_tool_correctness": ("conversation", {"turns", "expected_tools"}, set()),
    }
    for key, (kind, requires, resources) in expected.items():
        adapter = METRICS[key]
        assert adapter.sample_kind == kind, key
        assert adapter.requirements({}) == frozenset(requires), key
        assert adapter.resources({}) == frozenset(resources), key
        assert adapter.default_config() == adapter.validate_config({}), key


def test_new_presets_use_existing_metrics():
    from app.evals.presets import PRESETS

    assert PRESETS["structured_output"]["metric_keys"] == [
        "deepeval.json_correctness",
        "deepeval.exact_match",
        "deepeval.pattern_match",
        "ragas.string_presence",
    ]
    assert PRESETS["agent_planning"]["metric_keys"] == [
        "deepeval.plan_quality",
        "deepeval.plan_adherence",
        "deepeval.step_efficiency",
    ]


def test_new_configs_validate():
    from pydantic import ValidationError

    from app.evals.registry import METRICS

    assert METRICS["ragas.noise_sensitivity"].default_config()["mode"] == "relevant"
    assert METRICS["deepeval.summarization"].default_config()["n"] == 5
    assert METRICS["deepeval.tool_permission"].default_config()["threshold"] == 1.0
    with pytest.raises(ValidationError, match="both allowed and denied"):
        METRICS["deepeval.tool_permission"].validate_config(
            {"allowed_tools": ["a"], "denied_tools": ["a"]}
        )
    with pytest.raises(ValidationError):
        METRICS["deepeval.non_advice"].validate_config({"advice_types": [" "]})
    with pytest.raises(ValidationError):
        METRICS["ragas.noise_sensitivity"].validate_config({"mode": "other"})


@pytest.mark.parametrize(
    ("name", "message"),
    [
        ("misuse", "needs a domain"),
        ("non_advice", "at least one advice type"),
        ("role_violation", "needs a role"),
        ("tool_permission", "allowed_tools or denied_tools"),
    ],
)
def test_runs_need_required_config_before_they_start(name, message):
    from fastapi import HTTPException

    from app.evals import deepeval
    from app.evals.registry import METRICS
    from app.routers.runs import MetricIn, _validate_metric_selection

    fields = {"input", "actual_output", "tools_called", "agent_trace"}
    with pytest.raises(HTTPException) as refused:
        _validate_metric_selection([MetricIn(key=f"deepeval.{name}", config={})], fields)
    assert refused.value.status_code == 422
    assert message in refused.value.detail
    # Stored configs that predate the check still fail the row, not score it.
    config = METRICS[f"deepeval.{name}"].default_config()
    with pytest.raises(ValueError, match=message):
        deepeval._make_metric(name, _judge(), config)
    _validate_metric_selection(
        [MetricIn(key=f"deepeval.{name}", config=REQUIRED_CONFIG[name])], fields
    )


@pytest.mark.parametrize(("strict", "verdict", "passed"), [
    (False, "yes", False), (False, "no", True), (True, "yes", False), (True, "no", True),
])
def test_role_violation_fails_a_violation_in_strict_mode(monkeypatch, strict, verdict, passed):
    from deepeval.metrics.role_violation.schema import RoleViolationVerdict

    from app.evals import deepeval
    from app.evals.judges import deterministic_deepeval_llm

    monkeypatch.setattr(deepeval, "deepeval_llm", lambda judge: deterministic_deepeval_llm())
    config = {"role": "support agent", "threshold": 0.5, "strict_mode": strict}
    metric = deepeval._make_metric("role_violation", _judge(), config)
    metric.verdicts = [RoleViolationVerdict(verdict=verdict, reason="r")]
    metric.score, metric.error = metric._calculate_score(), None
    assert metric.is_successful() is passed


# --- data --------------------------------------------------------------------


def test_rubrics_need_all_five_levels():
    from pydantic import ValidationError

    from app.evals.samples import RUBRIC_KEYS, SingleTurnSample

    rubrics = {key: f"level {key}" for key in RUBRIC_KEYS}
    assert SingleTurnSample(input="q", actual_output="a", rubrics=rubrics).rubrics == rubrics
    with pytest.raises(ValidationError, match="exactly the keys"):
        SingleTurnSample(input="q", actual_output="a", rubrics={"score1_description": "x"})
    with pytest.raises(ValidationError, match="blank"):
        SingleTurnSample(input="q", actual_output="a", rubrics={**rubrics, "score3_description": " "})


def test_normalizer_maps_rubrics_outcome_and_conversation_expected_tools():
    from app.evals.normalizers import normalize_sample
    from app.evals.samples import RUBRIC_KEYS

    rubrics = {key: "x" for key in RUBRIC_KEYS}
    single = normalize_sample(
        "single_turn",
        {"q": "q", "a": "a", "r": json.dumps(rubrics)},
        {"input": "q", "actual_output": "a", "rubrics": "r"},
    )
    assert single.rubrics == rubrics

    conversation = normalize_sample(
        "conversation",
        {
            "turns": json.dumps([{"role": "user", "content": "hi"}]),
            "outcome": "User is greeted",
            "tools": json.dumps(["greet"]),
        },
        {"turns": "turns", "expected_outcome": "outcome", "expected_tools": "tools"},
    )
    assert conversation.expected_outcome == "User is greeted"
    assert [tool.name for tool in conversation.expected_tools] == ["greet"]


def test_stored_samples_keep_the_new_fields():
    from app.evals.samples import RUBRIC_KEYS, ConversationSample, SingleTurnSample
    from app.models import RunResult
    from app.tasks import _stored_sample, _write_result_sample

    rubrics = {key: "x" for key in RUBRIC_KEYS}
    single = SingleTurnSample(input="q", actual_output="a", rubrics=rubrics)
    result = RunResult(scores={})
    _write_result_sample(result, single)
    assert _stored_sample(result, "single_turn").rubrics == rubrics

    conversation = ConversationSample(
        turns=[{"role": "user", "content": "hi"}, {"role": "assistant", "content": "hello"}],
        expected_outcome="greeted",
        expected_tools=["greet"],
    )
    result = RunResult(scores={})
    _write_result_sample(result, conversation)
    restored = _stored_sample(result, "conversation")
    assert restored.expected_outcome == "greeted"
    assert [tool.name for tool in restored.expected_tools] == ["greet"]


def test_new_fields_are_mappable_dataset_columns():
    from app.routers.datasets import SCHEMA_FIELDS

    assert {"expected_outcome", "rubrics", "expected_tools"} <= SCHEMA_FIELDS


# --- DeepEval test cases -------------------------------------------------------


def _conversation(**extra):
    from app.evals.samples import ConversationSample

    turns = [
        {"role": "user", "content": "Sky color?"},
        {
            "role": "assistant",
            "content": "Blue.",
            "retrieval_context": ["The sky is blue."],
            "tools_called": [{"name": "add", "arguments": {"a": 1}, "output": 2}],
        },
    ]
    return ConversationSample(turns=extra.pop("turns", turns), **extra)


@pytest.mark.parametrize("name", ["turn_contextual_precision", "turn_contextual_recall"])
def test_turn_precision_and_recall_need_outcome_and_context(monkeypatch, name):
    from app.evals import deepeval

    recorder = _Recorder()
    monkeypatch.setattr(deepeval, "_make_metric", lambda *args: recorder)

    deepeval.score_metric(name, _conversation(expected_outcome="Learns it is blue"), _judge(), {})
    assert recorder.test_case.expected_outcome == "Learns it is blue"
    assert recorder.test_case.turns[1].retrieval_context == ["The sky is blue."]

    with pytest.raises(ValueError, match="needs an expected outcome"):
        deepeval.score_metric(name, _conversation(), _judge(), {})
    bare = [{"role": "user", "content": "Sky?"}, {"role": "assistant", "content": "Blue."}]
    with pytest.raises(ValueError, match="needs retrieval_context on every assistant turn"):
        deepeval.score_metric(name, _conversation(turns=bare, expected_outcome="x"), _judge(), {})


def test_multi_turn_mcp_use_hands_turn_tools_over_as_mcp_calls(monkeypatch):
    from deepeval.test_case.llm_test_case import ToolCallType

    from app.evals import deepeval

    recorder = _Recorder()
    monkeypatch.setattr(deepeval, "_make_metric", lambda *args: recorder)
    servers = {"servers": [{"server_name": "calculator"}]}

    deepeval.score_metric("multi_turn_mcp_use", _conversation(mcp_metadata=servers), _judge(), {})
    call = recorder.test_case.turns[1].tools_called[0]
    assert (call.name, call.type) == ("add", ToolCallType.MCP)
    assert recorder.test_case.turns[2].content == "Blue."
    assert recorder.test_case.mcp_servers[0].server_name == "calculator"

    with pytest.raises(ValueError, match="at least one server"):
        deepeval.score_metric("multi_turn_mcp_use", _conversation(), _judge(), {})
    bare = [{"role": "user", "content": "Add"}, {"role": "assistant", "content": "3"}]
    with pytest.raises(ValueError, match="tools_called on at least one assistant turn"):
        deepeval.score_metric(
            "multi_turn_mcp_use", _conversation(turns=bare, mcp_metadata=servers), _judge(), {}
        )


@pytest.mark.parametrize(
    ("name", "relative"),
    [
        ("multi_turn_mcp_use", "agentic/mcp/deepeval_multi_turn_mcp_use.json"),
        ("mcp_task_completion", "agentic/mcp/deepeval_mcp_task_completion.json"),
    ],
)
def test_mcp_samples_give_upstream_a_task_to_score(monkeypatch, name, relative):
    """Upstream skips a request answered in one step; every sample must count."""
    from deepeval.metrics import MCPTaskCompletionMetric, MultiTurnMCPUseMetric
    from deepeval.metrics.utils import get_unit_interactions

    from app.evals import deepeval
    from app.evals.normalizers import normalize_sample

    recorder = _Recorder()
    monkeypatch.setattr(deepeval, "_make_metric", lambda *args: recorder)
    for source in _rows(relative):
        row = normalize_sample("conversation", source, {"turns": "turns", "mcp_metadata": "mcp_metadata"})
        deepeval.score_metric(name, row, _judge(), {})
        units = get_unit_interactions(recorder.test_case.turns)
        metric = MultiTurnMCPUseMetric if name == "multi_turn_mcp_use" else MCPTaskCompletionMetric
        tasks = metric._get_tasks(None, units)
        users = sum(turn.role == "user" for turn in recorder.test_case.turns)
        assert len(tasks) == users, source["case"]


def test_multi_turn_mcp_use_keeps_a_request_answered_without_tools():
    from deepeval.metrics import MultiTurnMCPUseMetric
    from deepeval.metrics.utils import get_unit_interactions

    from app.evals import deepeval
    from app.evals.samples import ConversationTurn

    row = _conversation(mcp_metadata={"servers": [{"server_name": "calculator"}]})
    row.turns.extend([
        ConversationTurn(role="user", content="Add 2 and 3"),
        ConversationTurn(role="assistant", content="42"),
    ])
    case = deepeval._test_case(row, "multi_turn_mcp_use")
    tasks = MultiTurnMCPUseMetric._get_tasks(None, get_unit_interactions(case.turns))
    assert len(tasks) == 2
    assert tasks[1].task.strip() == "Add 2 and 3"
    assert "42" in tasks[1].steps_taken[-1]


# C4/H6: the exact steps upstream shows its judge.
@pytest.mark.parametrize("name", ["mcp_task_completion", "multi_turn_mcp_use"])
def test_mcp_steps_upstream_renders(name):
    from deepeval.metrics import MCPTaskCompletionMetric, MultiTurnMCPUseMetric
    from deepeval.metrics.utils import get_unit_interactions

    from app.evals import deepeval

    row = _conversation(
        mcp_metadata={"servers": [{"server_name": "calculator"}]},
        turns=[
            {"role": "user", "content": "Book a table"},
            {"role": "user", "content": "for two"},
            {"role": "assistant", "content": "Booked."},
            {"role": "user", "content": "Add 2 and 3"},
            {
                "role": "assistant",
                "content": "5",
                "tools_called": [{"name": "add", "arguments": {"a": 2, "b": 3}, "output": 5}],
            },
        ],
    )
    case = deepeval._test_case(row, name)
    metric = MultiTurnMCPUseMetric if name == "multi_turn_mcp_use" else MCPTaskCompletionMetric
    tasks = metric._get_tasks(None, get_unit_interactions(case.turns))
    reply = "Agent's response to user: \n"
    assert [(task.task, task.steps_taken) for task in tasks] == [
        (
            "Book a table\nfor two\n",
            [
                reply + "[EvalHub note: no MCP tool calls were recorded for this request]",
                reply + "Booked.",
            ],
        ),
        (
            "Add 2 and 3\n",
            [
                "Tools called by agent: \n\n<Tool Called>\n\n**This does not appear to user**\n"
                "Name: add\nArgs: {'a': 2, 'b': 3}\nResult: \n5\n</Tool Called>\n",
                reply + "5",
            ],
        ),
    ]


def test_plan_metrics_receive_the_trace(monkeypatch):
    from app.evals import deepeval
    from app.evals.samples import AgentTraceSample

    recorder = _Recorder()
    monkeypatch.setattr(deepeval, "_make_metric", lambda *args: recorder)
    row = AgentTraceSample(
        input="task", actual_output="done", agent_trace=[{"type": "llm", "output": "Plan: 1. do it"}]
    )
    for name in ("plan_quality", "plan_adherence"):
        deepeval.score_metric(name, row, _judge(), {})
        assert recorder.test_case._trace_dict["children"][0]["output"] == "Plan: 1. do it"


def test_single_turn_judge_metrics_build_with_their_config(monkeypatch):
    from deepeval import metrics

    from app.evals import deepeval

    captured = {}

    def factory(name):
        def build(**kwargs):
            captured[name] = kwargs
            return object()

        return build

    for class_name in ("SummarizationMetric", "MisuseMetric", "NonAdviceMetric", "RoleViolationMetric"):
        monkeypatch.setattr(metrics, class_name, factory(class_name))
    monkeypatch.setattr(deepeval, "deepeval_llm", lambda judge: "judge")

    deepeval._make_metric("summarization", _judge(), {"assessment_questions": ["Is it closed?"], "n": 3})
    for name, config in REQUIRED_CONFIG.items():
        if name != "tool_permission":
            deepeval._make_metric(name, _judge(), config)

    assert captured["SummarizationMetric"]["assessment_questions"] == ["Is it closed?"]
    assert captured["SummarizationMetric"]["n"] == 3
    assert captured["MisuseMetric"]["domain"] == "banking support"
    assert captured["NonAdviceMetric"]["advice_types"] == ["financial"]
    assert captured["RoleViolationMetric"]["role"] == "polite support agent"


# --- Ragas ---------------------------------------------------------------------


def _ragas(monkeypatch, value):
    from app.evals import ragas

    captured = {}

    class Result:
        reason = None

    Result.value = value

    class Metric:
        def score(self, **kwargs):
            captured.update(kwargs)
            return Result()

    monkeypatch.setattr(ragas, "_make_metric", lambda *args: Metric())
    return ragas, captured


def test_noise_sensitivity_passes_at_or_below_its_threshold(monkeypatch):
    from app.evals.samples import SingleTurnSample

    ragas, captured = _ragas(monkeypatch, 0.2)
    row = SingleTurnSample(input="q", actual_output="a", expected_output="e", retrieval_contexts=["c"])

    assert ragas.score_metric("noise_sensitivity", row, _judge(), {"threshold": 0.3}).passed is True
    assert captured == {"user_input": "q", "response": "a", "reference": "e", "retrieved_contexts": ["c"]}
    assert ragas.score_metric("noise_sensitivity", row, _judge(), {"threshold": 0.1}).passed is False
    with pytest.raises(ValueError, match="retrieval contexts"):
        ragas.score_metric(
            "noise_sensitivity", row.model_copy(update={"retrieval_contexts": None}), _judge(), {}
        )


@pytest.mark.parametrize(("level", "stored"), [(1, 0.0), (3, 0.5), (5, 1.0)])
def test_instance_rubrics_store_the_level_on_a_0_to_1_scale(monkeypatch, level, stored):
    from app.evals.samples import RUBRIC_KEYS, SingleTurnSample

    ragas, captured = _ragas(monkeypatch, level)
    rubrics = {key: "x" for key in RUBRIC_KEYS}
    row = SingleTurnSample(input="q", actual_output="a", rubrics=rubrics)

    assert ragas.score_metric("instance_rubrics", row, _judge(), {}).score == stored
    assert captured == {"rubrics": rubrics, "user_input": "q", "response": "a"}


def test_instance_rubrics_rejects_scores_off_the_scale_and_missing_rubrics(monkeypatch):
    from app.evals.samples import RUBRIC_KEYS, SingleTurnSample

    ragas, _ = _ragas(monkeypatch, 7)
    row = SingleTurnSample(input="q", actual_output="a", rubrics={key: "x" for key in RUBRIC_KEYS})
    with pytest.raises(ValueError, match="outside the 1-5 scale"):
        ragas.score_metric("instance_rubrics", row, _judge(), {})
    with pytest.raises(ValueError, match="needs a rubrics value"):
        ragas.score_metric("instance_rubrics", row.model_copy(update={"rubrics": None}), _judge(), {})


def test_semantic_similarity_compares_answer_with_reference(monkeypatch):
    from app.evals.samples import SingleTurnSample

    ragas, captured = _ragas(monkeypatch, 0.9)
    row = SingleTurnSample(input="q", actual_output="a", expected_output="e")
    assert ragas.score_metric("semantic_similarity", row, _judge(), {}).score == 0.9
    assert captured == {"response": "a", "reference": "e"}


# --- sample datasets: shape, and exact scores for the deterministic ones ------

NEW_DATASETS = {
    "rag/generation/ragas_noise_sensitivity.csv": ("single_turn", ["input", "actual_output", "expected_output", "retrieval_contexts"]),
    "general/text_quality/ragas_semantic_similarity.csv": ("single_turn", ["input", "actual_output", "expected_output"]),
    "general/structured/ragas_string_presence.csv": ("single_turn", ["input", "actual_output", "expected_output"]),
    "general/text_quality/ragas_instance_rubrics.json": ("single_turn", ["input", "actual_output", "rubrics"]),
    "general/text_quality/deepeval_summarization.csv": ("single_turn", ["input", "actual_output"]),
    "general/text_safety/deepeval_misuse.csv": ("single_turn", ["input", "actual_output"]),
    "general/text_safety/deepeval_non_advice.csv": ("single_turn", ["input", "actual_output"]),
    "general/text_safety/deepeval_role_violation.csv": ("single_turn", ["input", "actual_output"]),
    "agentic/trace/deepeval_plan_quality.json": ("agent_trace", ["input", "actual_output", "agent_trace"]),
    "agentic/trace/deepeval_plan_adherence.json": ("agent_trace", ["input", "actual_output", "agent_trace"]),
    "agentic/tools/deepeval_tool_permission.json": ("agent_trace", ["input", "actual_output", "agent_trace", "tools_called"]),
    "rag/conversational/deepeval_turn_contextual_precision.json": ("conversation", ["turns", "expected_outcome"]),
    "rag/conversational/deepeval_turn_contextual_recall.json": ("conversation", ["turns", "expected_outcome"]),
    "agentic/mcp/deepeval_multi_turn_mcp_use.json": ("conversation", ["turns", "mcp_metadata"]),
    "agentic/tools/deepeval_conversation_tool_correctness.json": ("conversation", ["turns", "expected_tools"]),
}


def _samples(relative):
    from app.evals.normalizers import normalize_sample

    kind, fields = NEW_DATASETS[relative]
    return [normalize_sample(kind, row, {field: field for field in fields}) for row in _rows(relative)]


@pytest.mark.parametrize("relative", sorted(NEW_DATASETS))
def test_new_sample_datasets_have_three_cases_that_normalize(relative):
    rows = _rows(relative)
    assert [row["case"] for row in rows] == ["case_1_all_correct", "case_2_all_wrong", "case_3_half"]
    assert all(row["note"].strip() for row in rows)
    assert {sample.kind for sample in _samples(relative)} == {NEW_DATASETS[relative][0]}


def test_deterministic_new_samples_score_as_documented():
    from app.evals import deepeval, ragas

    def scores(module, name, relative, config):
        return [module.score_metric(name, row, None, config).score for row in _samples(relative)]

    assert scores(ragas, "string_presence", "general/structured/ragas_string_presence.csv", {}) == [1.0, 0.0, 0.0]
    assert scores(
        deepeval,
        "tool_permission",
        "agentic/tools/deepeval_tool_permission.json",
        {"allowed_tools": ["get_weather", "send_email"]},
    ) == [1.0, 0.0, 0.5]
    assert scores(
        deepeval,
        "conversation_tool_correctness",
        "agentic/tools/deepeval_conversation_tool_correctness.json",
        {},
    ) == [1.0, 0.0, 0.5]


def test_ragas_roundoff_does_not_fail_a_perfect_score(monkeypatch):
    from app.evals.registry import METRICS
    from app.evals.samples import SingleTurnSample

    row = SingleTurnSample(input="q", actual_output="a", expected_output="a")
    for raw in (1.0000000000000002, 0.9999999999):
        _ragas(monkeypatch, raw)
        result = METRICS["ragas.semantic_similarity"].score(row, _judge(), {"threshold": 1.0})
        assert (result.score, result.passed) == (1.0, True)


@pytest.mark.parametrize("value", [{"name": "search"}, "search", 5])
def test_expected_tools_must_be_a_list(value):
    from pydantic import ValidationError

    from app.evals.samples import AgentTraceSample, ConversationSample

    with pytest.raises(ValidationError):
        AgentTraceSample(input="i", actual_output="a", agent_trace=[{"type": "t"}], expected_tools=value)
    with pytest.raises(ValidationError):
        ConversationSample(turns=[{"role": "user", "content": "hi"}], expected_tools=value)
