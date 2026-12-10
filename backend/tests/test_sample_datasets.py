import csv
import json
from pathlib import Path

import pytest

SAMPLES = Path(__file__).parents[2] / "sample_datasets"

# file -> (sample kind, mapped fields)
NEW_DATASETS = {
    "rag/generation/ragas_factual_correctness.csv": (
        "single_turn",
        ["input", "actual_output", "expected_output"],
    ),
    "general/structured/deepeval_exact_match.csv": (
        "single_turn",
        ["input", "actual_output", "expected_output"],
    ),
    "general/structured/deepeval_pattern_match.csv": (
        "single_turn",
        ["input", "actual_output"],
    ),
    "general/structured/deepeval_json_correctness.csv": (
        "single_turn",
        ["input", "actual_output"],
    ),
    "agentic/tools/deepeval_argument_correctness.json": (
        "agent_trace",
        ["input", "actual_output", "agent_trace", "tools_called"],
    ),
    "agentic/tools/ragas_tool_call_f1.json": (
        "agent_trace",
        ["input", "actual_output", "agent_trace", "tools_called", "expected_tools"],
    ),
    "agentic/trace/deepeval_step_efficiency.json": (
        "agent_trace",
        ["input", "actual_output", "agent_trace"],
    ),
    "rag/conversational/deepeval_turn_faithfulness.json": ("conversation", ["turns"]),
    "rag/conversational/deepeval_turn_contextual_relevancy.json": (
        "conversation",
        ["turns"],
    ),
    "general/conversational/deepeval_knowledge_retention.json": (
        "conversation",
        ["turns"],
    ),
    "agentic/conversational/deepeval_goal_accuracy.json": ("conversation", ["turns"]),
}


def _rows(path: Path) -> list[dict]:
    if path.suffix == ".json":
        return json.loads(path.read_text(encoding="utf-8"))
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


@pytest.mark.parametrize("relative", sorted(NEW_DATASETS))
def test_sample_dataset_rows_normalize_into_their_sample_kind(relative):
    from app.evals.normalizers import normalize_sample

    kind, fields = NEW_DATASETS[relative]
    rows = _rows(SAMPLES / relative)

    assert [row["case"] for row in rows] == [
        "case_1_all_correct",
        "case_2_all_wrong",
        "case_3_half",
    ]
    for row in rows:
        assert row["note"].strip()
        sample = normalize_sample(kind, row, {field: field for field in fields})
        assert sample.kind == kind


def test_turn_rag_samples_carry_context_on_every_assistant_turn():
    for name in ("deepeval_turn_faithfulness", "deepeval_turn_contextual_relevancy"):
        for row in _rows(SAMPLES / "rag/conversational" / f"{name}.json"):
            assistant = [turn for turn in row["turns"] if turn["role"] == "assistant"]
            assert assistant and all(turn["retrieval_context"] for turn in assistant)


def test_tool_call_f1_sample_scores_one_zero_and_half():
    from app.evals.normalizers import normalize_sample
    from app.evals.ragas import score_metric

    kind, fields = NEW_DATASETS["agentic/tools/ragas_tool_call_f1.json"]
    scores = [
        score_metric(
            "tool_call_f1",
            normalize_sample(kind, row, {field: field for field in fields}),
            None,
            {},
        ).score
        for row in _rows(SAMPLES / "agentic/tools/ragas_tool_call_f1.json")
    ]
    assert scores == [1.0, 0.0, 0.5]


def test_deterministic_structured_samples_score_as_documented():
    from app.evals.deepeval import score_metric
    from app.evals.normalizers import normalize_sample

    def scores(name, relative, config):
        kind, fields = NEW_DATASETS[relative]
        return [
            score_metric(
                name, normalize_sample(kind, row, {f: f for f in fields}), None, config
            ).score
            for row in _rows(SAMPLES / relative)
        ]

    assert scores("exact_match", "general/structured/deepeval_exact_match.csv", {}) == [
        1.0,
        0.0,
        0.0,
    ]
    assert scores(
        "pattern_match",
        "general/structured/deepeval_pattern_match.csv",
        {"pattern": "^ORD-[0-9]{6}$"},
    ) == [1.0, 0.0, 0.0]
