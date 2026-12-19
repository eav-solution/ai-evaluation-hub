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
    """Context Relevancy averages two judge ratings but upstream keeps the
    score when one of them failed, and swallows the judge's error; a
    half-judged row must not pass, and its error must say why."""
    errors: list[Exception] = []
    agenerate = metric.llm.agenerate

    async def recording(*args, **kwargs):
        try:
            return await agenerate(*args, **kwargs)
        except Exception as exc:
            errors.append(exc)
            raise

    def average(first: float, second: float) -> float:
        if isnan(first) or isnan(second):
            cause = (
                f"the judge call failed: {errors[-1]}"
                if errors
                else "the judge gave a rating outside 0-2"
            )
            raise ValueError(
                f"Context relevancy judge did not return both ratings; {cause}"
            )
        return (first + second) / 2.0

    metric.llm.agenerate = recording
    metric._average_scores = average
    return metric


def _tool_call_inputs(row) -> dict:
    from collections import Counter

    from ragas.messages import AIMessage, HumanMessage, ToolCall
    from ragas.metrics.collections.tool_call_f1.util import make_hashable

    if not row.expected_tools:
        raise ValueError("Tool Call F1 needs at least one expected tool")
    # Match as multisets: each expected call takes at most one call. Exact
    # expectations go first; a name-only one then takes any call left with
    # that name (greedy is optimal: exact matches only shrink what is left).
    left = Counter((t.name, make_hashable(t.arguments)) for t in row.tools_called)
    matched = 0
    wildcards = Counter()
    for tool in row.expected_tools:
        key = (tool.name, make_hashable(tool.arguments))
        if tool.arguments is None:
            wildcards[tool.name] += 1
        elif left[key]:
            left[key] -= 1
            matched += 1
    left_by_name = Counter()
    for (name, _), count in left.items():
        left_by_name[name] += count
    matched += sum(min(count, left_by_name[name]) for name, count in wildcards.items())

    # Ragas compares sets, which would collapse repeated calls: give each
    # matched pair one shared id and every other call its own, so its set
    # counts are these multiset counts.
    def calls(unmatched: str, total: int):
        return [
            ToolCall(name="matched" if i < matched else unmatched, args={"id": i})
            for i in range(total)
        ]

    return {
        "user_input": [
            HumanMessage(content=row.input),
            AIMessage(
                content=row.actual_output,
                tool_calls=calls("unexpected", len(row.tools_called)),
            ),
        ],
        "reference_tool_calls": calls("missed", len(row.expected_tools)),
    }


def _reference(row, label: str) -> str:
    # A blank cell is no reference; a judge must not grade against "".
    if not (row.expected_output or "").strip():
        raise ValueError(f"{label} needs an expected output")
    return row.expected_output


def _reference_inputs(label: str):
    def inputs(row) -> dict:
        return {"response": row.actual_output, "reference": _reference(row, label)}

    return inputs


def _noise_sensitivity_inputs(row) -> dict:
    _reference(row, "Noise sensitivity")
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
        "reference": _reference(row, "Context precision"),
        "retrieved_contexts": row.retrieval_contexts,
    },
    "context_recall": lambda row: {
        "user_input": row.input,
        "reference": _reference(row, "Context recall"),
        "retrieved_contexts": row.retrieval_contexts,
    },
    "factual_correctness": _reference_inputs("Factual correctness"),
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
        # Float roundoff (1.0000000000000002, 0.9999999999) must not fail a
        # perfect result; real out-of-range values still fail the range check.
        value = round(float(result.value), 9)
        if name == "instance_rubrics":
            value = _rubric_score(value)
        elif name == "semantic_similarity":
            # Raw cosine can dip below 0 for opposed meanings; the metric's
            # documented range is 0-1, so that is simply no similarity.
            value = max(value, 0.0)
    except Exception as exc:
        # The judge was already paid for: a bad answer keeps its usage.
        raise MetricScoringError(
            str(exc), *usage_snapshot(getattr(metric, "llm", None))
        ) from exc
    threshold = (config or {}).get("threshold")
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
