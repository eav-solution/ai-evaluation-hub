from importlib.metadata import version
from importlib.util import find_spec
from pathlib import Path


def test_metric_dependencies_are_pinned_to_supported_versions():
    requirements = (
        Path(__file__).parents[1] / "requirements.txt"
    ).read_text(encoding="utf-8")
    assert "ragas==0.4.4" in requirements
    assert "deepeval==4.3.7" in requirements
    assert version("ragas") == "0.4.4"
    assert version("deepeval") == "4.3.7"


def test_curated_upstream_metric_classes_are_importable():
    from deepeval import metrics as deepeval_metrics
    from ragas.metrics import collections as ragas_metrics

    ragas_names = {
        "Faithfulness",
        "AnswerRelevancy",
        "ContextRelevance",
        "ContextPrecisionWithReference",
        "ContextRecall",
        "FactualCorrectness",
        "ToolCallF1",
    }
    deepeval_names = {
        "AnswerRelevancyMetric",
        "FaithfulnessMetric",
        "ContextualRelevancyMetric",
        "TaskCompletionMetric",
        "AgentLoopDetectionMetric",
        "ToolCorrectnessMetric",
        "MCPTaskCompletionMetric",
        "MCPUseMetric",
        "GEval",
        "HallucinationMetric",
        "PromptAlignmentMetric",
        "JsonCorrectnessMetric",
        "ToxicityMetric",
        "PIILeakageMetric",
        "BiasMetric",
        "ConversationCompletenessMetric",
        "TurnRelevancyMetric",
        "RoleAdherenceMetric",
        "ImageCoherenceMetric",
        "ImageHelpfulnessMetric",
        "ExactMatchMetric",
        "ArgumentCorrectnessMetric",
        "StepEfficiencyMetric",
        "TurnFaithfulnessMetric",
        "TurnContextualRelevancyMetric",
        "KnowledgeRetentionMetric",
        "GoalAccuracyMetric",
    }
    assert all(getattr(ragas_metrics, name, None) for name in ragas_names)
    assert all(getattr(deepeval_metrics, name, None) for name in deepeval_names)


def test_deepeval_agent_trace_private_contract_is_available():
    from deepeval.test_case import LLMTestCase

    test_case = LLMTestCase(input="task", actual_output="done")

    assert hasattr(test_case, "_trace_dict")


def test_deepeval_conversational_contract_is_available():
    import inspect

    from deepeval.metrics import (
        ConversationCompletenessMetric,
        MCPTaskCompletionMetric,
        MCPUseMetric,
        RoleAdherenceMetric,
        TurnRelevancyMetric,
    )
    from deepeval.test_case import ConversationalTestCase, Turn
    from deepeval.test_case.mcp import (
        MCPPromptCall,
        MCPResourceCall,
        MCPServer,
        MCPToolCall,
    )

    for metric_class in (ConversationCompletenessMetric, TurnRelevancyMetric):
        assert "window_size" in inspect.signature(
            metric_class.__init__
        ).parameters
    case_fields = set(ConversationalTestCase.model_fields)
    assert {"turns", "chatbot_role", "context", "mcp_servers"} <= case_fields
    assert set(Turn.model_fields) >= {"role", "content"}
    assert set(MCPToolCall.__annotations__) == {"name", "args", "result"}
    assert all(
        (
            MCPTaskCompletionMetric,
            MCPUseMetric,
            RoleAdherenceMetric,
            MCPServer,
            MCPResourceCall,
            MCPPromptCall,
        )
    )
    assert find_spec("mcp") is None


def test_deepeval_multimodal_contract_is_available():
    import inspect

    from deepeval.metrics import ImageCoherenceMetric, ImageHelpfulnessMetric
    from deepeval.test_case import LLMTestCase, MLLMImage
    from deepeval.test_case.llm_test_case import _MLLM_IMAGE_REGISTRY

    for metric_class in (ImageCoherenceMetric, ImageHelpfulnessMetric):
        params = inspect.signature(metric_class.__init__).parameters
        assert "max_context_size" in params
        assert "include_reason" not in params
    image = MLLMImage(dataBase64="aGVsbG8=", mimeType="image/png")
    try:
        assert str(image).startswith("[DEEPEVAL:IMAGE:")
        assert _MLLM_IMAGE_REGISTRY[image._id] is image
        case = LLMTestCase(input="i", actual_output=f"look {image}")
        assert case.multimodal is True
        segments = MLLMImage.parse_multimodal_string(f"before {image} after")
        assert [type(segment).__name__ for segment in segments] == [
            "str",
            "MLLMImage",
            "str",
        ]
        assert segments[1] is image
    finally:
        _MLLM_IMAGE_REGISTRY.pop(image._id, None)


def test_metric_package_refuses_other_library_versions(monkeypatch):
    import pytest

    import app.evals as evals

    monkeypatch.setattr(evals, "version", lambda name: "0.0.1")
    with pytest.raises(RuntimeError, match="ragas 0.0.1 is installed but the metric adapters need 0.4.4"):
        evals.check_metric_library_versions()
