from math import isnan

from app.evals.base import EvalRow, JudgeConfig, MetricScore, MetricScoringError
from app.evals.judges import ragas_embeddings, ragas_llm, usage_snapshot

# Scored with embeddings only: no judge LLM is built.
_EMBEDDING_ONLY = {"semantic_similarity"}
# A lower score is better, so a row passes at or below the threshold.
_LOWER_IS_BETTER = {"noise_sensitivity"}


def _make_metric(name: str, judge: JudgeConfig | None, config: dict | None = None):
    from ragas.metrics.collections import (
        AnswerRelevancy,
        ContextPrecisionWithReference,
        ContextRelevance,
        ContextRecall,
        FactualCorrectness,
        Faithfulness,
        InstanceSpecificRubrics,
        NoiseSensitivity,
        SemanticSimilarity,
        StringPresence,
        ToolCallF1,
    )

    if name == "tool_call_f1":
        return ToolCallF1()
    if name == "string_presence":
        return StringPresence()
    if judge is None:
        raise ValueError(f"Ragas metric '{name}' requires a judge")
    if name in _EMBEDDING_ONLY:
        return SemanticSimilarity(embeddings=ragas_embeddings(judge))
    llm = ragas_llm(judge)
    metrics = {
        "faithfulness": lambda: Faithfulness(llm),
        "answer_relevancy": lambda: AnswerRelevancy(llm, ragas_embeddings(judge)),
        "context_relevance": lambda: _both_ratings(ContextRelevance(llm, max_retries=1)),
        "context_precision": lambda: ContextPrecisionWithReference(llm),
        "context_recall": lambda: ContextRecall(llm),
        "factual_correctness": lambda: FactualCorrectness(
            llm, mode=(config or {}).get("mode", "f1")
        ),
        "noise_sensitivity": lambda: NoiseSensitivity(
            llm, mode=(config or {}).get("mode", "relevant")
        ),
        "instance_rubrics": lambda: InstanceSpecificRubrics(llm),
    }
    try:
        return metrics[name]()
    except KeyError as exc:
        raise ValueError(f"Unknown Ragas metric: {name}") from exc


def _both_ratings(metric):
    """Context Relevance averages two judge ratings but upstream keeps the
    score when one of them failed; a half-judged row must not pass."""

    def average(first: float, second: float) -> float:
        if isnan(first) or isnan(second):
            raise ValueError("Context relevance judge did not return both ratings")
        return (first + second) / 2.0

    metric._average_scores = average
    return metric


def _tool_call_inputs(row) -> dict:
    from ragas.messages import AIMessage, HumanMessage, ToolCall

    if not row.expected_tools:
        raise ValueError("Tool Call F1 needs at least one expected tool")
    # An expected tool given by name only (arguments None) means "any
    # arguments": borrow them from a call of that name so the exact-match
    # comparison holds. Explicit arguments, {} included, must match exactly.
    called_args = {}
    for tool in row.tools_called:
        called_args.setdefault(tool.name, tool.arguments)
    return {
        "user_input": [
            HumanMessage(content=row.input),
            AIMessage(
                content=row.actual_output,
                tool_calls=[
                    ToolCall(name=tool.name, args=tool.arguments)
                    for tool in row.tools_called
                ],
            ),
        ],
        "reference_tool_calls": [
            ToolCall(
                name=tool.name,
                args=(
                    called_args.get(tool.name, {})
                    if tool.arguments is None
                    else tool.arguments
                ),
            )
            for tool in row.expected_tools
        ],
    }


def _factual_correctness_inputs(row) -> dict:
    if row.expected_output is None:
        raise ValueError("Factual correctness needs an expected output")
    return {"response": row.actual_output, "reference": row.expected_output}


def _reference_inputs(label: str):
    def inputs(row) -> dict:
        if not row.expected_output:
            raise ValueError(f"{label} needs an expected output")
        return {"response": row.actual_output, "reference": row.expected_output}

    return inputs


def _noise_sensitivity_inputs(row) -> dict:
    if not row.expected_output:
        raise ValueError("Noise sensitivity needs an expected output")
    if not row.retrieval_contexts:
        raise ValueError("Noise sensitivity needs retrieval contexts")
    return {
        "user_input": row.input,
        "response": row.actual_output,
        "reference": row.expected_output,
        "retrieved_contexts": row.retrieval_contexts,
    }


def _instance_rubrics_inputs(row) -> dict:
    if not row.rubrics:
        raise ValueError("Instance rubrics needs a rubrics value on the row")
    inputs = {
        "rubrics": row.rubrics,
        "user_input": row.input,
        "response": row.actual_output,
    }
    if row.expected_output:
        inputs["reference"] = row.expected_output
    if row.retrieval_contexts:
        inputs["retrieved_contexts"] = row.retrieval_contexts
    return inputs


def _rubric_score(value: float) -> float:
    # The judge answers on the rubric's 1-5 scale; the hub stores 0-1.
    if not 1 <= value <= 5:
        raise ValueError(f"Rubric score {value} is outside the 1-5 scale")
    return (value - 1) / 4


# Built per metric: each reads only the fields its own sample kind has.
_INPUTS = {
    "faithfulness": lambda row: {
        "user_input": row.input,
        "response": row.actual_output,
        "retrieved_contexts": row.retrieval_contexts,
    },
    "answer_relevancy": lambda row: {
        "user_input": row.input,
        "response": row.actual_output,
    },
    "context_relevance": lambda row: {
        "user_input": row.input,
        "retrieved_contexts": row.retrieval_contexts,
    },
    "context_precision": lambda row: {
        "user_input": row.input,
        "reference": row.expected_output,
        "retrieved_contexts": row.retrieval_contexts,
    },
    "context_recall": lambda row: {
        "user_input": row.input,
        "reference": row.expected_output,
        "retrieved_contexts": row.retrieval_contexts,
    },
    "factual_correctness": _factual_correctness_inputs,
    "tool_call_f1": _tool_call_inputs,
    "noise_sensitivity": _noise_sensitivity_inputs,
    "semantic_similarity": _reference_inputs("Semantic similarity"),
    "string_presence": _reference_inputs("String presence"),
    "instance_rubrics": _instance_rubrics_inputs,
}


def score_metric(
    name: str,
    row: EvalRow,
    judge: JudgeConfig | None,
    config: dict | None = None,
) -> MetricScore:
    if name not in _INPUTS:
        raise ValueError(f"Unknown Ragas metric: {name}")
    # Inputs first: a sample missing its data fails before a judge client is built.
    inputs = _INPUTS[name](row)
    metric = _make_metric(name, judge, config)
    try:
        result = metric.score(**inputs)
    except Exception as exc:
        raise MetricScoringError(
            str(exc), *usage_snapshot(getattr(metric, "llm", None))
        ) from exc
    threshold = (config or {}).get("threshold")
    # Float roundoff (1.0000000000000002, 0.9999999999) must not fail a
    # perfect result; real out-of-range values still fail the range check.
    value = round(float(result.value), 9)
    if name == "instance_rubrics":
        value = _rubric_score(value)
    usage, estimated_cost = usage_snapshot(getattr(metric, "llm", None))
    if threshold is None:
        passed = None
    elif name in _LOWER_IS_BETTER:
        passed = value <= threshold
    else:
        passed = value >= threshold
    return MetricScore(
        metric=f"ragas.{name}",
        score=value,
        reason=result.reason,
        passed=passed,
        usage=usage,
        estimated_cost=estimated_cost,
    )
