import pytest


def test_ragas_adapter_maps_fields_and_threshold(monkeypatch):
    from app.evals import ragas
    from app.evals.base import EvalRow, JudgeConfig

    captured = {}

    class Result:
        value = 0.8
        reason = "grounded"

    class Metric:
        def score(self, **kwargs):
            captured.update(kwargs)
            return Result()

    monkeypatch.setattr(ragas, "_make_metric", lambda *args: Metric())
    result = ragas.score_metric(
        "faithfulness",
        EvalRow(
            input="question",
            actual_output="answer",
            expected_output=None,
            retrieval_contexts=["context"],
        ),
        JudgeConfig("openai", "model", "key"),
        {"threshold": 0.7},
    )
    assert captured == {
        "user_input": "question",
        "response": "answer",
        "retrieved_contexts": ["context"],
    }
    assert result.score == 0.8
    assert result.passed is True


def test_ragas_context_relevance_maps_retrieval_fields(monkeypatch):
    from app.evals import ragas
    from app.evals.base import EvalRow, JudgeConfig

    captured = {}

    class Result:
        value = 0.75
        reason = "relevant"

    class Metric:
        def score(self, **kwargs):
            captured.update(kwargs)
            return Result()

    monkeypatch.setattr(ragas, "_make_metric", lambda *args: Metric())
    result = ragas.score_metric(
        "context_relevance",
        EvalRow(
            input="question",
            actual_output="answer",
            retrieval_contexts=["retrieved"],
        ),
        JudgeConfig("openai", "model", "key"),
        {"threshold": 0.7},
    )

    assert captured == {
        "user_input": "question",
        "retrieved_contexts": ["retrieved"],
    }
    assert result.score == 0.75
    assert result.passed is True


def test_ragas_out_of_scale_rubric_answer_keeps_judge_usage(monkeypatch):
    from app.evals import ragas
    from app.evals.base import EvalRow, JudgeConfig, MetricScoringError
    from app.evals.judges import UsageTracker

    tracker = UsageTracker(provider="openai", model="model")

    class Result:
        value = 9
        reason = "off scale"

    class Metric:
        llm = type("LLM", (), {"_evalhub_usage_tracker": tracker})()

        def score(self, **kwargs):
            tracker.input_tokens, tracker.output_tokens = 7, 3
            tracker.observed = True
            return Result()

    monkeypatch.setattr(ragas, "_make_metric", lambda *args: Metric())
    with pytest.raises(MetricScoringError, match="outside the 1-5 scale") as error:
        ragas.score_metric(
            "instance_rubrics",
            EvalRow(
                input="q",
                actual_output="a",
                rubrics={f"score{n}_description": "x" for n in range(1, 6)},
            ),
            JudgeConfig("openai", "model", "key"),
        )
    assert error.value.usage == {"input_tokens": 7, "output_tokens": 3}


def test_deepeval_adapter_uses_metric_success(monkeypatch):
    from app.evals import deepeval
    from app.evals.base import EvalRow, JudgeConfig
    from app.evals.judges import UsageTracker

    class Metric:
        reason = "clean"
        model = type("Model", (), {})()
        model._evalhub_usage_tracker = UsageTracker(
            provider="openai_compatible", model="model"
        )

        def measure(self, test_case, **kwargs):
            assert test_case.actual_output == "answer"
            assert test_case.context is None
            assert test_case.retrieval_context == ["legacy context"]
            self.model._evalhub_usage_tracker.record_response(
                type(
                    "Response",
                    (),
                    {
                        "usage": type(
                            "Usage",
                            (),
                            {"prompt_tokens": 5, "completion_tokens": 2},
                        )()
                    },
                )()
            )
            # DeepEval 4.2+ scores toxicity higher-is-better.
            return 0.9

        def is_successful(self):
            return True

    monkeypatch.setattr(deepeval, "_make_metric", lambda *args: Metric())
    result = deepeval.score_metric(
        "toxicity",
        EvalRow(
            input="question",
            actual_output="answer",
            retrieval_contexts=["legacy context"],
        ),
        JudgeConfig("openai", "model", "key"),
        {"threshold": 0.5},
    )
    assert result.score == pytest.approx(0.1)
    assert result.passed is True
    assert result.usage == {"input_tokens": 5, "output_tokens": 2}
    assert result.estimated_cost is None


def test_deepeval_hallucination_keeps_legacy_context_fallback(monkeypatch):
    from app.evals import deepeval
    from app.evals.base import EvalRow, JudgeConfig

    class Metric:
        reason = "checked"

        def measure(self, test_case, **kwargs):
            assert test_case.context == ["legacy context"]
            assert test_case.retrieval_context == ["legacy context"]
            return 0.2

        def is_successful(self):
            return True

    monkeypatch.setattr(deepeval, "_make_metric", lambda *args: Metric())
    deepeval.score_metric(
        "hallucination",
        EvalRow(
            input="question",
            actual_output="answer",
            retrieval_contexts=["legacy context"],
        ),
        JudgeConfig("openai", "model", "key"),
        {"threshold": 0.5},
    )


def test_deepeval_phase_2_metric_constructors_use_validated_config(monkeypatch):
    from deepeval import metrics

    from app.evals import deepeval
    from app.evals.base import JudgeConfig

    captured = {}

    class Metric:
        pass

    def factory(name):
        def build(**kwargs):
            captured[name] = kwargs
            return Metric()

        return build

    monkeypatch.setattr(deepeval, "deepeval_llm", lambda judge: "judge")
    for class_name in (
        "ContextualRelevancyMetric",
        "PromptAlignmentMetric",
        "JsonCorrectnessMetric",
        "PIILeakageMetric",
    ):
        monkeypatch.setattr(metrics, class_name, factory(class_name))

    judge = JudgeConfig("openai", "model", "key")
    deepeval._make_metric(
        "contextual_relevancy",
        judge,
        {"threshold": 0.6, "include_reason": False, "strict_mode": True},
    )
    deepeval._make_metric(
        "prompt_alignment",
        judge,
        {
            "threshold": 0.4,
            "include_reason": True,
            "strict_mode": False,
            "prompt_instructions": ["Be concise"],
        },
    )
    deepeval._make_metric(
        "json_correctness",
        judge,
        {
            "threshold": 0.5,
            "include_reason": False,
            "strict_mode": True,
            "expected_schema": {
                "type": "object",
                "properties": {"answer": {"type": "string"}},
                "required": ["answer"],
            },
        },
    )
    deepeval._make_metric(
        "pii_leakage",
        judge,
        {"threshold": 0.3, "include_reason": True, "strict_mode": False},
    )

    assert captured["ContextualRelevancyMetric"] == {
        "threshold": 0.6,
        "model": "judge",
        "async_mode": False,
        "eval_mode": "llm",
        "include_reason": False,
        "strict_mode": True,
    }
    assert captured["PromptAlignmentMetric"]["prompt_instructions"] == ["Be concise"]
    schema_model = captured["JsonCorrectnessMetric"]["expected_schema"]
    assert schema_model.model_validate_json('{"answer":"yes"}').answer == "yes"
    assert captured["PIILeakageMetric"]["threshold"] == 0.3


def test_unsupported_judge_provider():
    from app.evals.base import JudgeConfig
    from app.evals.judges import ragas_llm

    with pytest.raises(ValueError, match="Unsupported judge provider"):
        ragas_llm(JudgeConfig("unknown", "model", "key"))


def test_deepeval_agentic_metric_constructors_use_validated_config(monkeypatch):
    from deepeval import metrics
    from deepeval.test_case import ToolCallParams

    from app.evals import deepeval
    from app.evals.base import JudgeConfig

    captured = {}

    class Metric:
        pass

    def factory(name):
        def build(**kwargs):
            captured[name] = kwargs
            return Metric()

        return build

    for class_name in (
        "TaskCompletionMetric",
        "ToolCorrectnessMetric",
        "AgentLoopDetectionMetric",
    ):
        monkeypatch.setattr(metrics, class_name, factory(class_name))
    monkeypatch.setattr(deepeval, "deepeval_llm", lambda judge: "judge")

    deepeval._make_metric(
        "task_completion",
        JudgeConfig("openai", "model", "key"),
        {
            "threshold": 0.6,
            "include_reason": False,
            "strict_mode": True,
            "task": "Book the flight",
        },
    )
    deepeval._make_metric(
        "tool_correctness",
        None,
        {
            "threshold": 0.7,
            "include_reason": True,
            "strict_mode": False,
            "evaluation_params": ["input_parameters", "output"],
            "should_exact_match": True,
            "should_consider_ordering": True,
        },
    )
    deepeval._make_metric(
        "agent_loop_detection",
        None,
        {
            "threshold": 0.8,
            "include_reason": True,
            "strict_mode": False,
            "repetition_threshold": 4,
            "similarity_threshold": 0.9,
            "check_tool_repetition": True,
            "check_reasoning_stagnation": False,
            "check_call_graph_cycles": True,
        },
    )

    assert captured["TaskCompletionMetric"]["model"] == "judge"
    assert captured["TaskCompletionMetric"]["task"] == "Book the flight"
    assert captured["ToolCorrectnessMetric"]["evaluation_params"] == [
        ToolCallParams.INPUT_PARAMETERS,
        ToolCallParams.OUTPUT,
    ]
    assert captured["ToolCorrectnessMetric"]["model"].get_model_name() == (
        "evalhub-deterministic"
    )
    assert captured["ToolCorrectnessMetric"]["should_exact_match"] is True
    assert captured["AgentLoopDetectionMetric"]["repetition_threshold"] == 4
    assert captured["AgentLoopDetectionMetric"]["similarity_threshold"] == 0.9
    assert captured["AgentLoopDetectionMetric"]["check_reasoning_stagnation"] is False


@pytest.mark.parametrize(
    "metric_name", ["task_completion", "tool_correctness", "agent_loop_detection"]
)
def test_deepeval_agentic_scoring_converts_tools_and_trace(monkeypatch, metric_name):
    from app.evals import deepeval
    from app.evals.base import JudgeConfig
    from app.evals.samples import AgentTraceSample

    captured = {}

    class Metric:
        reason = "complete"

        def measure(self, test_case, **kwargs):
            captured["test_case"] = test_case
            return 0.9

        def is_successful(self):
            return True

    monkeypatch.setattr(deepeval, "_make_metric", lambda *args: Metric())
    sample = AgentTraceSample.model_validate(
        {
            "input": "Find weather",
            "actual_output": "Sunny",
            "agent_trace": [
                {
                    "type": "agent",
                    "name": "planner",
                    "children": [{"type": "tool", "name": "weather"}],
                }
            ],
            "tools_called": [
                {
                    "name": "weather",
                    "arguments": {"city": "Paris"},
                    "output": "Sunny",
                }
            ],
            "expected_tools": ["weather"],
        }
    )
    judge = (
        JudgeConfig("openai", "model", "key")
        if metric_name == "task_completion"
        else None
    )

    result = deepeval.score_metric(metric_name, sample, judge, {})

    test_case = captured["test_case"]
    assert test_case.tools_called[0].input_parameters == {"city": "Paris"}
    assert test_case.tools_called[0].output == "Sunny"
    assert test_case.expected_tools[0].name == "weather"
    assert test_case._trace_dict["children"][0]["children"][0]["type"] == "tool"
    assert result.score == 0.9
    assert result.passed is True


def _conversation_sample(**extra):
    from app.evals.samples import ConversationSample

    return ConversationSample.model_validate(
        {
            "kind": "conversation",
            "turns": [
                {"role": "system", "content": "be brief"},
                {"role": "user", "content": "open a.txt"},
                {"role": "tool", "content": "raw bytes"},
                {"role": "assistant", "content": "done"},
            ],
            **extra,
        }
    )


def test_deepeval_conversation_constructors_map_validated_config(monkeypatch):
    from deepeval import metrics

    from app.evals import deepeval
    from app.evals.base import JudgeConfig

    captured = {}

    def factory(name):
        def build(**kwargs):
            captured[name] = kwargs
            return object()

        return build

    names = (
        "ConversationCompletenessMetric",
        "TurnRelevancyMetric",
        "RoleAdherenceMetric",
        "MCPTaskCompletionMetric",
        "MCPUseMetric",
    )
    for name in names:
        monkeypatch.setattr(metrics, name, factory(name))
    monkeypatch.setattr(deepeval, "deepeval_llm", lambda judge: "judge")
    judge = JudgeConfig("openai", "model", "key")

    deepeval._make_metric(
        "conversation_completeness",
        judge,
        {"threshold": 0.7, "window_size": 5},
    )
    deepeval._make_metric(
        "turn_relevancy", judge, {"threshold": 0.6, "window_size": 8}
    )
    for name in ("role_adherence", "mcp_task_completion", "mcp_use"):
        deepeval._make_metric(name, judge, {"threshold": 0.55})

    assert captured["ConversationCompletenessMetric"]["window_size"] == 5
    assert captured["ConversationCompletenessMetric"]["threshold"] == 0.7
    assert captured["TurnRelevancyMetric"]["window_size"] == 8
    assert captured["RoleAdherenceMetric"]["model"] == "judge"
    assert captured["MCPTaskCompletionMetric"]["async_mode"] is False
    assert captured["MCPUseMetric"]["threshold"] == 0.55


def _capture_conversation_case(monkeypatch, metric_name, sample):
    from app.evals import deepeval
    from app.evals.base import JudgeConfig

    captured = {}

    class Metric:
        reason = "ok"
        model = None

        def measure(self, test_case, **kwargs):
            captured["test_case"] = test_case
            return 0.9

        def is_successful(self):
            return True

    monkeypatch.setattr(deepeval, "_make_metric", lambda *args: Metric())
    deepeval.score_metric(
        metric_name,
        sample,
        JudgeConfig("openai", "model", "key"),
        {},
    )
    return captured["test_case"]


def test_conversational_test_case_filters_roles(monkeypatch):
    test_case = _capture_conversation_case(
        monkeypatch, "conversation_completeness", _conversation_sample()
    )

    assert [turn.role for turn in test_case.turns] == ["user", "assistant"]


def test_role_adherence_receives_chatbot_role(monkeypatch):
    test_case = _capture_conversation_case(
        monkeypatch,
        "role_adherence",
        _conversation_sample(chatbot_role="support agent"),
    )

    assert test_case.chatbot_role == "support agent"


def test_mcp_task_completion_receives_servers(monkeypatch):
    test_case = _capture_conversation_case(
        monkeypatch,
        "mcp_task_completion",
        _conversation_sample(
            mcp_metadata={
                "servers": [{"server_name": "files", "transport": "stdio"}]
            }
        ),
    )

    assert test_case.mcp_servers[0].server_name == "files"


def test_mcp_use_builds_llm_test_case_from_turns_and_events(monkeypatch):
    test_case = _capture_conversation_case(
        monkeypatch,
        "mcp_use",
        _conversation_sample(
            mcp_metadata={
                "servers": [{"server_name": "files", "transport": "stdio"}]
            },
            mcp_events=[
                {
                    "type": "tool",
                    "name": "read",
                    "payload": {
                        "args": {"path": "a.txt"},
                        "result": "data",
                    },
                },
                {
                    "type": "resource",
                    "name": None,
                    "payload": {"uri": "file://a.txt", "result": "data"},
                },
                {
                    "type": "prompt",
                    "name": "summarize",
                    "payload": {"result": "short"},
                },
            ],
        ),
    )

    assert test_case.input == "open a.txt"
    assert test_case.actual_output == "done"
    assert test_case.mcp_tools_called[0].name == "read"
    assert test_case.mcp_tools_called[0].args == {"path": "a.txt"}
    assert str(test_case.mcp_resources_called[0].uri).startswith("file://a.txt")
    assert test_case.mcp_prompts_called[0].name == "summarize"


def test_conversation_without_user_or_assistant_turn_fails_row(monkeypatch):
    from app.evals import deepeval
    from app.evals.base import JudgeConfig
    from app.evals.samples import ConversationSample

    monkeypatch.setattr(deepeval, "_make_metric", lambda *args: object())
    only_system = ConversationSample.model_validate(
        {
            "kind": "conversation",
            "turns": [{"role": "system", "content": "be brief"}],
        }
    )
    with pytest.raises(ValueError, match="user and one assistant"):
        deepeval.score_metric(
            "conversation_completeness",
            only_system,
            JudgeConfig("openai", "model", "key"),
            {},
        )


def test_conversation_metrics_require_judge():
    from app.evals import deepeval

    with pytest.raises(ValueError, match="requires a judge"):
        deepeval.score_metric("turn_relevancy", _conversation_sample(), None, {})


def test_role_adherence_requires_a_nonempty_role(monkeypatch):
    from app.evals import deepeval
    from app.evals.base import JudgeConfig

    monkeypatch.setattr(deepeval, "_make_metric", lambda *args: object())
    with pytest.raises(ValueError, match="chatbot role"):
        deepeval.score_metric(
            "role_adherence",
            _conversation_sample(),
            JudgeConfig("openai", "model", "key"),
            {},
        )


@pytest.mark.parametrize(
    ("metric_name", "extra", "message"),
    [
        ("mcp_task_completion", {}, "MCP metadata needs at least one server"),
        (
            "mcp_use",
            {"mcp_metadata": {"servers": [{"server_name": "files"}]}},
            "MCP use needs at least one event",
        ),
    ],
)
def test_empty_mcp_inputs_fail_the_row(monkeypatch, metric_name, extra, message):
    from app.evals import deepeval
    from app.evals.base import JudgeConfig

    monkeypatch.setattr(deepeval, "_make_metric", lambda *args: object())
    with pytest.raises(ValueError, match=message):
        deepeval.score_metric(
            metric_name,
            _conversation_sample(**extra),
            JudgeConfig("openai", "model", "key"),
            {},
        )


def _multimodal_sample():
    from app.evals.samples import MultimodalSample

    return MultimodalSample.model_validate(
        {
            "kind": "multimodal",
            "input": [{"type": "text", "text": "Describe the chart"}],
            "actual_output": [
                {"type": "text", "text": "Revenue"},
                {"type": "image", "asset_id": "a1"},
            ],
        }
    )


def _hydrated(sample):
    for block in sample.actual_output + sample.input:
        if block.type == "image":
            block.data_base64 = "aGVsbG8="
            block.mime_type = "image/png"
    return sample


def _capture_image_metric(monkeypatch, captured):
    class FakeMetric:
        def __init__(self, **kwargs):
            captured["init_kwargs"] = kwargs
            self.reason = "ok"

        def measure(self, test_case, **kwargs):
            captured["measure_args"] = (test_case,)
            return 0.9

        def is_successful(self):
            return True

    import deepeval.metrics

    monkeypatch.setattr(deepeval.metrics, "ImageCoherenceMetric", FakeMetric)
    monkeypatch.setattr(deepeval.metrics, "ImageHelpfulnessMetric", FakeMetric)


def test_image_metric_receives_marker_test_case(monkeypatch):
    from app.evals.deepeval import score_metric
    from app.evals.base import JudgeConfig

    captured: dict = {}
    _capture_image_metric(monkeypatch, captured)
    score_metric(
        "image_coherence",
        _hydrated(_multimodal_sample()),
        JudgeConfig("openai", "model", "key"),
        {"max_context_size": 500},
    )
    test_case = captured["measure_args"][0]
    assert test_case.multimodal is True
    assert "[DEEPEVAL:IMAGE:" in test_case.actual_output
    assert "Describe the chart" not in test_case.actual_output
    assert captured["init_kwargs"]["max_context_size"] == 500
    assert "include_reason" not in captured["init_kwargs"]


def test_image_helpfulness_judges_each_output_image_against_user_request(
    monkeypatch,
):
    from deepeval.models.base_model import DeepEvalBaseLLM
    from deepeval.test_case import MLLMImage
    from deepeval.test_case.llm_test_case import _MLLM_IMAGE_REGISTRY

    from app.evals import deepeval
    from app.evals.base import JudgeConfig
    from app.evals.samples import MultimodalSample

    prompts: list[str] = []
    judged_images: list[list[str | None]] = []

    class CapturingJudge(DeepEvalBaseLLM):
        def load_model(self):
            return self

        def generate(self, prompt, schema=None):
            prompts.append(prompt)
            judged_images.append(
                [
                    part.dataBase64
                    for part in MLLMImage.parse_multimodal_string(prompt)
                    if isinstance(part, MLLMImage)
                ]
            )
            return schema(score=10, reasoning="captured")

        async def a_generate(self, prompt, schema=None):
            return self.generate(prompt, schema)

        def get_model_name(self):
            return "capture"

        def supports_multimodal(self):
            return True

    monkeypatch.setattr(deepeval, "deepeval_llm", lambda judge: CapturingJudge())
    sample = MultimodalSample.model_validate(
        {
            "kind": "multimodal",
            "input": [
                {"type": "text", "text": "  Which product sold best?  "},
                {"type": "image", "asset_id": "input-image"},
            ],
            "actual_output": [
                {"type": "text", "text": "first-prefix-" + "x" * 100},
                {"type": "image", "asset_id": "output-image-1"},
                {"type": "text", "text": "second-prefix-" + "y" * 100},
                {"type": "image", "asset_id": "output-image-2"},
            ],
        }
    )
    image_blocks = [
        block
        for block in sample.input + sample.actual_output
        if block.type == "image"
    ]
    for block, data in zip(
        image_blocks,
        ("aW5wdXQ=", "b3V0cHV0LTE=", "b3V0cHV0LTI="),
        strict=True,
    ):
        block.data_base64 = data
        block.mime_type = "image/png"
    registry_before = set(_MLLM_IMAGE_REGISTRY)

    deepeval.score_metric(
        "image_helpfulness",
        sample,
        JudgeConfig("openai", "model", "key"),
        {"max_context_size": 64},
    )

    assert len(prompts) == 2
    assert all(
        "User request: Which product sold best?" in prompt for prompt in prompts
    )
    assert "first-prefix" not in prompts[0]
    assert "second-prefix" not in prompts[1]
    assert judged_images == [["b3V0cHV0LTE="], ["b3V0cHV0LTI="]]
    assert set(_MLLM_IMAGE_REGISTRY) == registry_before


def test_image_metric_without_actual_output_image_fails_before_measure(monkeypatch):
    from app.evals import deepeval
    from app.evals.base import JudgeConfig
    from app.evals.samples import MultimodalSample

    measured = False

    class Metric:
        def measure(self, test_case, **kwargs):
            nonlocal measured
            measured = True
            return 0.9

    monkeypatch.setattr(deepeval, "_make_metric", lambda *args: Metric())
    input_only_image = MultimodalSample.model_validate(
        {
            "kind": "multimodal",
            "input": [
                {"type": "text", "text": "Describe"},
                {"type": "image", "asset_id": "a1"},
            ],
            "actual_output": [
                {"type": "text", "text": "a plain text answer"}
            ],
        }
    )
    _hydrated(input_only_image)

    with pytest.raises(ValueError, match="image block in actual_output"):
        deepeval.score_metric(
            "image_coherence",
            input_only_image,
            JudgeConfig("openai", "model", "key"),
            {},
        )
    assert measured is False


def test_image_metric_with_unhydrated_block_fails_row(monkeypatch):
    from app.evals import deepeval
    from app.evals.base import JudgeConfig

    monkeypatch.setattr(deepeval, "_make_metric", lambda *args: object())
    with pytest.raises(ValueError, match="hydrated"):
        deepeval.score_metric(
            "image_helpfulness",
            _multimodal_sample(),
            JudgeConfig("openai", "model", "key"),
            {},
        )


def test_image_metrics_require_judge():
    from app.evals.deepeval import score_metric

    with pytest.raises(ValueError, match="requires a judge"):
        score_metric(
            "image_coherence", _hydrated(_multimodal_sample()), None, {}
        )


def test_score_metric_releases_only_current_marker_registry_entries(monkeypatch):
    from deepeval.test_case import MLLMImage
    from deepeval.test_case.llm_test_case import _MLLM_IMAGE_REGISTRY

    from app.evals.base import JudgeConfig
    from app.evals.deepeval import score_metric

    captured: dict = {}
    _capture_image_metric(monkeypatch, captured)
    unrelated = MLLMImage(dataBase64="dW5yZWxhdGVk", mimeType="image/png")
    before = set(_MLLM_IMAGE_REGISTRY)
    try:
        score_metric(
            "image_coherence",
            _hydrated(_multimodal_sample()),
            JudgeConfig("openai", "model", "key"),
            {},
        )
        assert set(_MLLM_IMAGE_REGISTRY) == before
        assert _MLLM_IMAGE_REGISTRY[unrelated._id] is unrelated
    finally:
        _MLLM_IMAGE_REGISTRY.pop(unrelated._id, None)


def test_score_metric_releases_registry_when_test_case_construction_raises(
    monkeypatch,
):
    from deepeval.test_case import MLLMImage
    from deepeval.test_case.llm_test_case import _MLLM_IMAGE_REGISTRY

    from app.evals import deepeval
    from app.evals.base import JudgeConfig
    from app.evals.samples import MultimodalSample

    monkeypatch.setattr(deepeval, "_make_metric", lambda *args: object())
    sample = MultimodalSample.model_validate(
        {
            "kind": "multimodal",
            "input": [{"type": "image", "asset_id": "input-image"}],
            "actual_output": [{"type": "image", "asset_id": "output-image"}],
        }
    )
    sample.input[0].data_base64 = "aGVsbG8="
    sample.input[0].mime_type = "image/png"
    unrelated = MLLMImage(dataBase64="dW5yZWxhdGVk", mimeType="image/png")
    before = set(_MLLM_IMAGE_REGISTRY)
    try:
        with pytest.raises(ValueError, match="hydrated"):
            deepeval.score_metric(
                "image_coherence",
                sample,
                JudgeConfig("openai", "model", "key"),
                {},
            )
        assert set(_MLLM_IMAGE_REGISTRY) == before
        assert _MLLM_IMAGE_REGISTRY[unrelated._id] is unrelated
    finally:
        _MLLM_IMAGE_REGISTRY.pop(unrelated._id, None)


def test_score_metric_releases_registry_even_when_measure_raises(monkeypatch):
    from deepeval.test_case import MLLMImage
    from deepeval.test_case.llm_test_case import _MLLM_IMAGE_REGISTRY

    from app.evals import deepeval
    from app.evals.base import JudgeConfig, MetricScoringError

    class ExplodingMetric:
        def __init__(self, **kwargs):
            pass

        def measure(self, test_case, **kwargs):
            raise RuntimeError("judge failed")

    from deepeval import metrics as deepeval_metrics

    monkeypatch.setattr(
        deepeval_metrics, "ImageCoherenceMetric", ExplodingMetric
    )
    unrelated = MLLMImage(dataBase64="dW5yZWxhdGVk", mimeType="image/png")
    before = set(_MLLM_IMAGE_REGISTRY)
    try:
        with pytest.raises(MetricScoringError, match="judge failed"):
            deepeval.score_metric(
                "image_coherence",
                _hydrated(_multimodal_sample()),
                JudgeConfig("openai", "model", "key"),
                {},
            )
        assert set(_MLLM_IMAGE_REGISTRY) == before
        assert _MLLM_IMAGE_REGISTRY[unrelated._id] is unrelated
    finally:
        _MLLM_IMAGE_REGISTRY.pop(unrelated._id, None)


def test_deepeval_turns_carry_context_and_tools():
    from app.evals.deepeval import _deepeval_turns
    from app.evals.samples import ConversationSample

    sample = ConversationSample.model_validate({"turns": [
        {"role": "user", "content": "Refund policy?"},
        {
            "role": "assistant",
            "content": "30 days.",
            "retrieval_context": ["Refunds within 30 days."],
            "tools_called": [{"name": "search", "arguments": {"q": "refund"}}],
        },
    ]})

    user, assistant = _deepeval_turns(sample, with_tools=True)

    assert user.retrieval_context is None and not user.tools_called
    assert assistant.retrieval_context == ["Refunds within 30 days."]
    assert assistant.tools_called[0].name == "search"
    assert assistant.tools_called[0].input_parameters == {"q": "refund"}


def test_new_deepeval_constructors_map_config(monkeypatch):
    from deepeval import metrics

    from app.evals import deepeval
    from app.evals.base import JudgeConfig

    captured = {}

    def factory(name):
        def build(**kwargs):
            captured[name] = kwargs
            return object()

        return build

    names = (
        "ExactMatchMetric",
        "ArgumentCorrectnessMetric",
        "StepEfficiencyMetric",
        "TurnFaithfulnessMetric",
        "TurnContextualRelevancyMetric",
        "KnowledgeRetentionMetric",
        "GoalAccuracyMetric",
    )
    for name in names:
        monkeypatch.setattr(metrics, name, factory(name))
    monkeypatch.setattr(deepeval, "deepeval_llm", lambda judge: "judge-model")
    judge = JudgeConfig("openai", "model", "key")

    deepeval._make_metric("exact_match", None, {})
    deepeval._make_metric("turn_faithfulness", judge, {})
    deepeval._make_metric("turn_contextual_relevancy", judge, {"window_size": 4})
    for name in ("argument_correctness", "step_efficiency", "knowledge_retention", "goal_accuracy"):
        deepeval._make_metric(name, judge, {"threshold": 0.7, "strict_mode": True})

    assert captured["ExactMatchMetric"] == {"threshold": 1.0}
    assert captured["TurnFaithfulnessMetric"]["window_size"] == 10
    assert captured["TurnContextualRelevancyMetric"]["window_size"] == 4
    for name in (
        "ArgumentCorrectnessMetric",
        "StepEfficiencyMetric",
        "KnowledgeRetentionMetric",
        "GoalAccuracyMetric",
    ):
        assert captured[name] == {
            "threshold": 0.7,
            "model": "judge-model",
            "async_mode": False,
            "eval_mode": "llm",
            "include_reason": True,
            "strict_mode": True,
        }


def test_exact_and_pattern_match_score_without_a_judge():
    from app.evals.deepeval import score_metric
    from app.evals.samples import SingleTurnSample

    row = SingleTurnSample(input="q", actual_output="AB-1234", expected_output="AB-1234")
    miss = SingleTurnSample(input="q", actual_output="AB-1234", expected_output="AB-9999")

    hit = score_metric("exact_match", row, None, {})
    assert (hit.metric, hit.score, hit.passed) == ("deepeval.exact_match", 1.0, True)
    assert hit.usage is None and hit.estimated_cost is None
    assert score_metric("exact_match", miss, None, {}).passed is False
    assert score_metric("pattern_match", row, None, {"pattern": r"^[A-Z]{2}-\d{4}$"}).score == 1.0
    assert score_metric("pattern_match", row, None, {"pattern": r"^\d+$"}).passed is False
    assert score_metric("pattern_match", row, None, {"pattern": "ab-1234", "ignore_case": True}).passed is True


@pytest.mark.parametrize("name", ["turn_faithfulness", "turn_contextual_relevancy"])
@pytest.mark.parametrize("context", [None, []])
def test_turn_rag_metrics_fail_the_row_without_turn_context(monkeypatch, name, context):
    from app.evals import deepeval
    from app.evals.base import JudgeConfig
    from app.evals.samples import ConversationSample

    monkeypatch.setattr(deepeval, "_make_metric", lambda *args: object())
    sample = ConversationSample.model_validate({"turns": [
        {"role": "user", "content": "Refund policy?"},
        {"role": "assistant", "content": "30 days.", "retrieval_context": context},
    ]})

    with pytest.raises(ValueError, match="retrieval_context on every assistant turn"):
        deepeval.score_metric(name, sample, JudgeConfig("openai", "model", "key"), {})


def test_turn_rag_metric_passes_turn_context_to_the_metric(monkeypatch):
    from app.evals import deepeval
    from app.evals.base import JudgeConfig
    from app.evals.samples import ConversationSample

    captured = {}

    class Metric:
        reason = "grounded"

        def measure(self, test_case, **kwargs):
            captured["turns"] = test_case.turns
            return 0.8

        def is_successful(self):
            return True

    monkeypatch.setattr(deepeval, "_make_metric", lambda *args: Metric())
    sample = ConversationSample.model_validate({"turns": [
        {"role": "user", "content": "Refund policy?"},
        {"role": "assistant", "content": "30 days.", "retrieval_context": ["Refunds within 30 days."]},
    ]})

    result = deepeval.score_metric(
        "turn_faithfulness", sample, JudgeConfig("openai", "model", "key"), {}
    )

    assert captured["turns"][1].retrieval_context == ["Refunds within 30 days."]
    assert (result.metric, result.score) == ("deepeval.turn_faithfulness", 0.8)


def test_exact_match_needs_expected_output():
    from app.evals.deepeval import score_metric
    from app.evals.samples import SingleTurnSample

    with pytest.raises(ValueError, match="needs an expected output"):
        score_metric("exact_match", SingleTurnSample(input="q", actual_output="a"), None, {})


def test_argument_correctness_needs_called_tools(monkeypatch):
    from app.evals import deepeval
    from app.evals.base import JudgeConfig
    from app.evals.samples import AgentTraceSample

    monkeypatch.setattr(deepeval, "_make_metric", lambda *args: object())
    sample = AgentTraceSample.model_validate({
        "input": "q", "actual_output": "a", "agent_trace": [{"type": "llm"}],
    })

    with pytest.raises(ValueError, match="at least one called tool"):
        deepeval.score_metric(
            "argument_correctness", sample, JudgeConfig("openai", "model", "key"), {}
        )


@pytest.mark.parametrize(
    "name",
    [
        "argument_correctness",
        "step_efficiency",
        "turn_faithfulness",
        "turn_contextual_relevancy",
        "knowledge_retention",
        "goal_accuracy",
    ],
)
def test_new_judged_metrics_require_judge(name):
    from app.evals import deepeval

    with pytest.raises(ValueError, match="requires a judge"):
        deepeval._make_metric(name, None, {})


def _tool_trace(called, expected=({"name": "get_weather", "arguments": {"city": "Hanoi"}},)):
    from app.evals.samples import AgentTraceSample

    return AgentTraceSample.model_validate({
        "input": "Weather in Hanoi?",
        "actual_output": "Sunny.",
        "agent_trace": [{"type": "tool", "name": "get_weather"}],
        "tools_called": called,
        "expected_tools": list(expected),
    })


def test_tool_call_f1_scores_trace_without_a_judge():
    from app.evals.ragas import score_metric

    exact = score_metric(
        "tool_call_f1",
        _tool_trace([{"name": "get_weather", "arguments": {"city": "Hanoi"}}]),
        None,
        {},
    )
    assert (exact.metric, exact.score, exact.passed) == ("ragas.tool_call_f1", 1.0, None)
    assert exact.usage is None and exact.estimated_cost is None

    wrong_args = score_metric(
        "tool_call_f1",
        _tool_trace([{"name": "get_weather", "arguments": {"city": "Hue"}}]),
        None,
        {},
    )
    assert wrong_args.score == 0.0

    extra = score_metric(
        "tool_call_f1",
        _tool_trace([
            {"name": "get_weather", "arguments": {"city": "Hanoi"}},
            {"name": "search", "arguments": {"q": "weather"}},
        ]),
        None,
        {"threshold": 0.9},
    )
    assert 0.6 < extra.score < 0.7
    assert extra.passed is False

    assert score_metric("tool_call_f1", _tool_trace([]), None, {"threshold": 0.5}).passed is False


def test_tool_call_f1_needs_expected_tools():
    from app.evals.ragas import score_metric

    with pytest.raises(ValueError, match="at least one expected tool"):
        score_metric(
            "tool_call_f1",
            _tool_trace([{"name": "get_weather"}], expected=()),
            None,
            {},
        )


def test_factual_correctness_maps_fields_and_mode(monkeypatch):
    from ragas.metrics import collections

    from app.evals import ragas
    from app.evals.base import JudgeConfig
    from app.evals.samples import SingleTurnSample

    captured = {}

    class Result:
        value = 0.75
        reason = None

    class FakeFactualCorrectness:
        def __init__(self, llm, mode="f1"):
            self.llm = llm
            captured["init"] = (llm, mode)

        def score(self, **kwargs):
            captured["score"] = kwargs
            return Result()

    monkeypatch.setattr(collections, "FactualCorrectness", FakeFactualCorrectness)
    monkeypatch.setattr(ragas, "ragas_llm", lambda judge: "llm")
    monkeypatch.setattr(ragas, "usage_snapshot", lambda llm: (None, None))
    row = SingleTurnSample(
        input="Where is the tower?", actual_output="In Paris.", expected_output="Paris."
    )

    result = ragas.score_metric(
        "factual_correctness",
        row,
        JudgeConfig("openai", "model", "key"),
        {"mode": "recall", "threshold": 0.7},
    )

    assert captured["init"] == ("llm", "recall")
    assert captured["score"] == {"response": "In Paris.", "reference": "Paris."}
    assert (result.metric, result.score, result.passed) == (
        "ragas.factual_correctness",
        0.75,
        True,
    )


def test_factual_correctness_needs_expected_output(monkeypatch):
    from app.evals import ragas
    from app.evals.base import JudgeConfig
    from app.evals.samples import SingleTurnSample

    monkeypatch.setattr(ragas, "ragas_llm", lambda judge: "llm")
    with pytest.raises(ValueError, match="needs an expected output"):
        ragas.score_metric(
            "factual_correctness",
            SingleTurnSample(input="q", actual_output="a"),
            JudgeConfig("openai", "model", "key"),
            {},
        )


def test_judged_ragas_metric_requires_judge():
    from app.evals import ragas
    from app.evals.samples import SingleTurnSample

    with pytest.raises(ValueError, match="requires a judge"):
        ragas.score_metric(
            "faithfulness", SingleTurnSample(input="q", actual_output="a"), None, {}
        )


def _judge():
    from app.evals.base import JudgeConfig

    return JudgeConfig("openai", "model", "key")


@pytest.mark.parametrize("name", ["turn_faithfulness", "turn_contextual_relevancy"])
def test_turn_rag_metrics_need_context_on_every_assistant_turn(monkeypatch, name):
    from app.evals import deepeval
    from app.evals.samples import ConversationSample

    monkeypatch.setattr(deepeval, "_make_metric", lambda *args: object())
    sample = ConversationSample.model_validate({"turns": [
        {"role": "user", "content": "Refund policy?"},
        {"role": "assistant", "content": "30 days."},
        {"role": "user", "content": "How long does it take?"},
        {"role": "assistant", "content": "5 days.", "retrieval_context": ["5 business days."]},
    ]})

    with pytest.raises(ValueError, match="every assistant turn; assistant turn 1 has none"):
        deepeval.score_metric(name, sample, _judge(), {})


@pytest.mark.parametrize(
    "name",
    ["turn_faithfulness", "turn_contextual_relevancy", "knowledge_retention", "goal_accuracy"],
)
def test_new_conversation_metrics_start_at_the_first_user_turn(monkeypatch, name):
    from app.evals import deepeval
    from app.evals.samples import ConversationSample

    captured = {}

    class Metric:
        reason = None

        def measure(self, test_case, **kwargs):
            captured["roles"] = [turn.role for turn in test_case.turns]
            return 1.0

        def is_successful(self):
            return True

    monkeypatch.setattr(deepeval, "_make_metric", lambda *args: Metric())
    greeting_first = ConversationSample.model_validate({"turns": [
        {"role": "assistant", "content": "Hello!", "retrieval_context": ["Greeting."]},
        {"role": "user", "content": "Rebook my flight."},
        {"role": "assistant", "content": "Done.", "retrieval_context": ["Rebooked."]},
    ]})
    deepeval.score_metric(name, greeting_first, _judge(), {})
    assert captured["roles"] == ["user", "assistant"]

    no_exchange = ConversationSample.model_validate({"turns": [
        {"role": "assistant", "content": "Hello!", "retrieval_context": ["Greeting."]},
        {"role": "user", "content": "Rebook my flight."},
    ]})
    with pytest.raises(ValueError, match="assistant turn after a user turn"):
        deepeval.score_metric(name, no_exchange, _judge(), {})


def test_exact_match_treats_a_blank_expected_output_as_missing():
    from app.evals.deepeval import score_metric
    from app.evals.samples import SingleTurnSample

    with pytest.raises(ValueError, match="needs an expected output"):
        score_metric(
            "exact_match",
            SingleTurnSample(input="q", actual_output="a", expected_output=""),
            None,
            {},
        )


def test_pattern_match_default_accepts_any_non_empty_answer():
    from app.evals.base import PatternMatchConfig
    from app.evals.deepeval import score_metric
    from app.evals.samples import SingleTurnSample

    row = SingleTurnSample(input="q", actual_output="line one\nline two")
    assert score_metric("pattern_match", row, None, {}).score == 1.0
    assert score_metric(
        "pattern_match", row, None, PatternMatchConfig().model_dump()
    ).score == 1.0


@pytest.mark.parametrize("pattern", [" ", "a\\ "])
def test_pattern_is_validated_the_way_it_is_run(pattern):
    from pydantic import ValidationError

    from app.evals.base import PatternMatchConfig

    with pytest.raises(ValidationError):
        PatternMatchConfig(pattern=pattern)


def test_turns_template_keeps_its_shape_for_plain_conversations():
    from app.endpoints import render_template
    from app.evals.samples import ConversationSample

    sample = ConversationSample.model_validate({"turns": [
        {"role": "user", "content": "hi"},
        {"role": "assistant", "content": "hello"},
        {"role": "user", "content": "refund?"},
        {"role": "assistant", "content": "30 days", "retrieval_context": ["30 days."]},
    ]})
    turns = render_template("{{turns}}", sample)

    assert "retrieval_context" not in turns[1] and "tools_called" not in turns[1]
    assert turns[3]["retrieval_context"] == ["30 days."]


def test_pattern_match_gives_up_on_a_runaway_pattern(monkeypatch):
    from app.evals import deepeval
    from app.evals.samples import SingleTurnSample

    monkeypatch.setattr(deepeval, "PATTERN_TIMEOUT_SECONDS", 0.05)
    row = SingleTurnSample(input="q", actual_output="a" * 60)

    with pytest.raises(ValueError, match="took too long"):
        deepeval.score_metric("pattern_match", row, None, {"pattern": "(a|aa)+c"})


def test_pattern_match_scores_an_empty_answer_as_a_miss():
    from app.evals.deepeval import score_metric
    from app.evals.samples import SingleTurnSample

    result = score_metric(
        "pattern_match", SingleTurnSample(input="q", actual_output=""), None, {}
    )
    assert (result.score, result.passed) == (0.0, False)


@pytest.mark.parametrize("model", ["ExactMatchConfig", "PatternMatchConfig"])
def test_binary_metrics_reject_a_zero_threshold(model):
    from pydantic import ValidationError

    from app.evals import base

    with pytest.raises(ValidationError):
        getattr(base, model)(threshold=0)


@pytest.mark.parametrize("name", ["turn_faithfulness", "turn_contextual_relevancy"])
def test_turn_rag_metrics_treat_blank_context_as_missing(monkeypatch, name):
    from app.evals import deepeval
    from app.evals.samples import ConversationSample

    monkeypatch.setattr(deepeval, "_make_metric", lambda *args: object())
    sample = ConversationSample.model_validate({"turns": [
        {"role": "user", "content": "Refund policy?"},
        {"role": "assistant", "content": "30 days.", "retrieval_context": ["  "]},
    ]})

    with pytest.raises(ValueError, match="assistant turn 1 has none"):
        deepeval.score_metric(name, sample, _judge(), {})


def test_tool_call_f1_matches_a_name_only_expected_tool_by_name():
    from app.evals.ragas import score_metric

    row = _tool_trace(
        [{"name": "get_weather", "arguments": {"city": "Hanoi"}}],
        expected=({"name": "get_weather"},),
    )
    assert score_metric("tool_call_f1", row, None, {}).score == 1.0

    wrong_tool = _tool_trace(
        [{"name": "send_email", "arguments": {"to": "a"}}],
        expected=({"name": "get_weather"},),
    )
    assert score_metric("tool_call_f1", wrong_tool, None, {}).score == 0.0


def test_only_goal_accuracy_receives_per_turn_tool_calls(monkeypatch):
    """DeepEval's verbose logging json-dumps turns and cannot serialize tool
    calls, so every metric that does not read them must not get them."""
    from app.evals import deepeval
    from app.evals.samples import ConversationSample

    captured = {}

    class Metric:
        reason = None

        def measure(self, test_case, **kwargs):
            captured["tools"] = [turn.tools_called for turn in test_case.turns]
            return 1.0

        def is_successful(self):
            return True

    monkeypatch.setattr(deepeval, "_make_metric", lambda *args: Metric())
    sample = ConversationSample.model_validate({"turns": [
        {"role": "user", "content": "Refund window?"},
        {
            "role": "assistant",
            "content": "30 days.",
            "retrieval_context": ["Refunds within 30 days."],
            "tools_called": [{"name": "search_kb", "arguments": {"q": "refund"}}],
        },
    ]})

    for name in ("knowledge_retention", "turn_faithfulness", "turn_relevancy"):
        deepeval.score_metric(name, sample, _judge(), {})
        assert captured["tools"] == [None, None], name

    deepeval.score_metric("goal_accuracy", sample, _judge(), {})
    assert captured["tools"][1][0].name == "search_kb"


def test_knowledge_retention_scores_turns_that_called_tools(monkeypatch):
    from deepeval.metrics.knowledge_retention.schema import Knowledge, KnowledgeRetentionVerdict
    from deepeval.models.base_model import DeepEvalBaseLLM

    from app.evals import deepeval
    from app.evals.samples import ConversationSample

    class FakeJudge(DeepEvalBaseLLM):
        def load_model(self):
            return self

        def generate(self, prompt, schema=None):
            if schema is Knowledge:
                return Knowledge(data={})
            if schema is KnowledgeRetentionVerdict:
                return KnowledgeRetentionVerdict(verdict="no")
            return schema(reason="kept")

        async def a_generate(self, prompt, schema=None):
            return self.generate(prompt, schema)

        def get_model_name(self):
            return "fake"

    monkeypatch.setattr(deepeval, "deepeval_llm", lambda judge: FakeJudge())
    sample = ConversationSample.model_validate({"turns": [
        {"role": "user", "content": "My order is 20451."},
        {
            "role": "assistant",
            "content": "Order 20451 has shipped.",
            "tools_called": [{"name": "lookup_order", "arguments": {"id": "20451"}}],
        },
    ]})

    result = deepeval.score_metric("knowledge_retention", sample, _judge(), {})
    assert result.score == 1.0
